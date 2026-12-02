from django.conf import settings
from django.db import models, transaction
from django.urls import reverse

from users.validators import validate_github_url

from .constants import PROJECT_NAME_MAX_LENGTH, PROJECT_STATUS_MAX_LENGTH


class Project(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Открыт"
        CLOSED = "closed", "Закрыт"

    name = models.CharField("Название", max_length=PROJECT_NAME_MAX_LENGTH)
    description = models.TextField("Описание", blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="owned_projects",
        verbose_name="Автор",
    )
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)
    github_url = models.URLField("Ссылка на GitHub", blank=True, validators=[validate_github_url])
    status = models.CharField(
        "Статус", max_length=PROJECT_STATUS_MAX_LENGTH, choices=Status.choices, default=Status.OPEN
    )
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="participated_projects",
        blank=True,
        verbose_name="Участники",
    )

    class Meta:
        ordering = ["-created_at", "-pk"]
        verbose_name = "проект"
        verbose_name_plural = "проекты"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(status__in=["open", "closed"]), name="projects_valid_status"
            ),
        ]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        creating = self._state.adding
        with transaction.atomic():
            super().save(*args, **kwargs)
            if creating:
                self.participants.add(self.owner)

    def get_absolute_url(self):
        return reverse("projects:detail", kwargs={"pk": self.pk})
