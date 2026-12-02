from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_http_methods, require_POST

from team_finder.pagination import paginate

from .constants import (INTERESTED_IN_MY_PROJECTS, OWNERS_OF_FAVORITE_PROJECTS,
                        OWNERS_OF_PARTICIPATING_PROJECTS, PARTICIPANTS_OF_MY_PROJECTS)
from .forms import LoginForm, ProfileForm, RegistrationForm
from .models import User


@require_http_methods(["GET", "POST"])
def register(request):
    form = RegistrationForm(request.POST if request.method == "POST" else None)
    if request.method != "POST" or not form.is_valid():
        return render(request, "users/register.html", {"form": form})
    form.save()
    return redirect("users:login")


@require_http_methods(["GET", "POST"])
def sign_in(request):
    form = LoginForm(request.POST if request.method == "POST" else None, request=request)
    next_url = request.POST.get("next", request.GET.get("next", ""))
    if request.method != "POST" or not form.is_valid():
        return render(request, "users/login.html", {"form": form, "next": next_url})
    login(request, form.user)
    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(next_url)
    return redirect("projects:list")


@require_POST
def sign_out(request):
    logout(request)
    return redirect("projects:list")


@login_required
@require_http_methods(["GET", "POST"])
def edit_profile(request):
    form = ProfileForm(
        request.POST if request.method == "POST" else None,
        request.FILES or None,
        instance=request.user,
    )
    if request.method != "POST" or not form.is_valid():
        return render(request, "users/edit_profile.html", {"form": form})
    form.save()
    return redirect("users:detail", pk=request.user.pk)


@login_required
@require_http_methods(["GET", "POST"])
def change_password(request):
    form = PasswordChangeForm(request.user, request.POST if request.method == "POST" else None)
    if request.method != "POST" or not form.is_valid():
        return render(request, "users/change_password.html", {"form": form})
    user = form.save()
    update_session_auth_hash(request, user)
    return redirect("users:detail", pk=user.pk)


@ensure_csrf_cookie
@require_http_methods(["GET"])
def detail(request, pk):
    user = get_object_or_404(User.objects.prefetch_related("owned_projects__participants"), pk=pk)
    return render(request, "users/user-details.html", {"user": user})


@ensure_csrf_cookie
@require_http_methods(["GET"])
def participants(request):
    users = User.objects.all()
    filters = {
        OWNERS_OF_FAVORITE_PROJECTS: {"owned_projects__interested_users": request.user.pk},
        OWNERS_OF_PARTICIPATING_PROJECTS: {"owned_projects__participants": request.user.pk},
        INTERESTED_IN_MY_PROJECTS: {"favorites__owner": request.user.pk},
        PARTICIPANTS_OF_MY_PROJECTS: {"participated_projects__owner": request.user.pk},
    }
    active_filter = request.GET.get("filter", "") if request.user.is_authenticated else ""
    if active_filter in filters:
        users = users.filter(**filters[active_filter]).distinct()
    else:
        active_filter = ""
    page = paginate(users, request.GET.get("page", 1))
    return render(
        request,
        "users/participants.html",
        {
            "participants": page,
            "page_obj": page,
            "active_filter": active_filter,
        },
    )
