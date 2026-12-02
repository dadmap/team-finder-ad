from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from projects.models import Project
from users.models import User

DEMO_PASSWORD_MIN_LENGTH = 8


class Command(BaseCommand):
    help = "Создать демонстрационные аккаунты и проекты без изменения существующих данных."

    def add_arguments(self, parser):
        parser.add_argument("--password", required=True, help="Пароль новых демоаккаунтов")

    @transaction.atomic
    def handle(self, *args, **options):
        password = options["password"]
        if len(password) < DEMO_PASSWORD_MIN_LENGTH:
            raise CommandError(
                f"Пароль должен содержать не менее {DEMO_PASSWORD_MIN_LENGTH} символов."
            )
        names = [("Анна", "Иванова"), ("Борис", "Смирнов"), ("Вера", "Петрова")]
        users = []
        projects = []
        created_users = 0
        created_projects = 0
        for index, (name, surname) in enumerate(names, start=1):
            email = f"demo{index}@example.test"
            user = User.objects.filter(email=email).first()
            if user is None:
                user = User.objects.create_user(
                    email=email,
                    password=password,
                    name=name,
                    surname=surname,
                    about="Демонстрационный профиль Team Finder",
                )
                created_users += 1
            users.append(user)
            project, created = Project.objects.get_or_create(
                owner=user,
                name=f"Демо: проект {index}",
                defaults={
                    "description": f"Ищем команду для учебного проекта № {index}.",
                    "status": Project.Status.CLOSED if index == len(names) else Project.Status.OPEN,
                    "github_url": "https://github.com/django/django",
                },
            )
            projects.append(project)
            created_projects += created
        for index, user in enumerate(users):
            projects[(index + 1) % len(projects)].participants.add(user)
            user.favorites.add(
                projects[(index + 1) % len(projects)], projects[(index + 2) % len(projects)]
            )
        self.stdout.write(
            self.style.SUCCESS(
                f"Создано пользователей: {created_users}; проектов: {created_projects}. "
                "Аккаунты: demo1@example.test, demo2@example.test, demo3@example.test. "
                "Пароли существующих пользователей не изменены."
            )
        )
