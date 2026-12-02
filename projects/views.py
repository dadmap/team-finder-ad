from http import HTTPStatus

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import BooleanField, Exists, OuterRef, Value
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from team_finder.pagination import paginate
from users.models import User

from .forms import ProjectForm
from .models import Project


def project_queryset(user):
    projects = Project.objects.select_related("owner").prefetch_related("participants")
    if user.is_authenticated:
        favorites = User.favorites.through.objects.filter(
            user_id=user.pk, project_id=OuterRef("pk")
        )
        return projects.annotate(is_favorited=Exists(favorites))
    return projects.annotate(is_favorited=Value(False, output_field=BooleanField()))


@ensure_csrf_cookie
@require_GET
def project_list(request):
    page = paginate(project_queryset(request.user), request.GET.get("page", 1))
    return render(request, "projects/project_list.html", {"projects": page, "page_obj": page})


@login_required
@ensure_csrf_cookie
@require_GET
def favorites(request):
    projects = project_queryset(request.user).filter(interested_users=request.user)
    page = paginate(projects, request.GET.get("page", 1))
    return render(
        request, "projects/favorite_projects.html", {"projects": page, "page_obj": page}
    )


@ensure_csrf_cookie
@require_GET
def detail(request, pk):
    project = get_object_or_404(project_queryset(request.user), pk=pk)
    return render(request, "projects/project-details.html", {"project": project})


@login_required
@require_http_methods(["GET", "POST"])
def create(request):
    form = ProjectForm(request.POST if request.method == "POST" else None)
    if request.method != "POST" or not form.is_valid():
        return render(request, "projects/create-project.html", {"form": form, "is_edit": False})
    project = form.save(commit=False)
    project.owner = request.user
    project.save()
    return redirect(project)


@login_required
@require_http_methods(["GET", "POST"])
def edit(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner_id != request.user.pk:
        raise PermissionDenied
    form = ProjectForm(request.POST if request.method == "POST" else None, instance=project)
    if request.method != "POST" or not form.is_valid():
        return render(request, "projects/create-project.html", {"form": form, "is_edit": True})
    return redirect(form.save())


@login_required
@require_POST
def toggle_favorite(request, pk):
    with transaction.atomic():
        user = User.objects.select_for_update().get(pk=request.user.pk)
        project = get_object_or_404(Project, pk=pk)
        favorited = not user.favorites.filter(pk=pk).exists()
        if favorited:
            user.favorites.add(project)
        else:
            user.favorites.remove(project)
    return JsonResponse({"status": "ok", "favorited": favorited})


@login_required
@require_POST
def toggle_participate(request, pk):
    with transaction.atomic():
        project = get_object_or_404(Project.objects.select_for_update(), pk=pk)
        if project.owner_id == request.user.pk:
            return JsonResponse(
                {"status": "error", "message": "Автор уже участвует в проекте."},
                status=HTTPStatus.FORBIDDEN,
            )
        participant = not project.participants.filter(pk=request.user.pk).exists()
        if participant and project.status == Project.Status.CLOSED:
            return JsonResponse(
                {"status": "error", "message": "Проект завершён."}, status=HTTPStatus.CONFLICT
            )
        if participant:
            project.participants.add(request.user)
        else:
            project.participants.remove(request.user)
        count = project.participants.count()
    return JsonResponse({"status": "ok", "participant": participant, "participants_count": count})


@login_required
@require_POST
def complete(request, pk):
    with transaction.atomic():
        project = get_object_or_404(Project.objects.select_for_update(), pk=pk)
        if project.owner_id != request.user.pk:
            return JsonResponse(
                {"status": "error", "message": "Только автор может завершить проект."},
                status=HTTPStatus.FORBIDDEN,
            )
        if project.status != Project.Status.OPEN:
            return JsonResponse(
                {"status": "error", "message": "Проект уже завершён."}, status=HTTPStatus.CONFLICT
            )
        project.status = Project.Status.CLOSED
        project.save(update_fields=["status"])
    return JsonResponse({"status": "ok", "project_status": "closed"})
