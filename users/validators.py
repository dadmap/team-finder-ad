from urllib.parse import urlsplit

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator, URLValidator

from .constants import PHONE_LOCAL_LENGTH

validate_phone = RegexValidator(
    regex=rf"\A(?:8|\+7)[0-9]{{{PHONE_LOCAL_LENGTH}}}\Z",
    message="Введите телефон в формате 8XXXXXXXXXX или +7XXXXXXXXXX.",
)


def normalize_phone(value):
    validate_phone(value)
    return "+7" + value[-PHONE_LOCAL_LENGTH:]


def validate_github_url(value):
    URLValidator(schemes=["https", "http"])(value)
    url = urlsplit(value)
    if url.hostname != "github.com" or url.username or url.password:
        raise ValidationError("Ссылка должна вести на github.com.")
