import django.core.validators
from django.db import migrations, models


def replace_null_phones(apps, schema_editor):
    user = apps.get_model("users", "User")
    user.objects.using(schema_editor.connection.alias).filter(phone__isnull=True).update(phone="")


def restore_null_phones(apps, schema_editor):
    user = apps.get_model("users", "User")
    user.objects.using(schema_editor.connection.alias).filter(phone="").update(phone=None)


class Migration(migrations.Migration):
    dependencies = [("users", "0001_initial")]

    operations = [
        migrations.AlterField(
            model_name="user",
            name="phone",
            field=models.CharField(blank=True, max_length=12, null=True, verbose_name="Телефон"),
        ),
        migrations.RunPython(replace_null_phones, restore_null_phones),
        migrations.AlterField(
            model_name="user",
            name="phone",
            field=models.CharField(
                blank=True,
                default="",
                max_length=12,
                validators=[
                    django.core.validators.RegexValidator(
                        regex=r"\A(?:8|\+7)[0-9]{10}\Z",
                        message="Введите телефон в формате 8XXXXXXXXXX или +7XXXXXXXXXX.",
                    ),
                ],
                verbose_name="Телефон",
            ),
        ),
        migrations.AddConstraint(
            model_name="user",
            constraint=models.UniqueConstraint(
                fields=("phone",), condition=~models.Q(phone=""), name="users_phone_unique"
            ),
        ),
    ]
