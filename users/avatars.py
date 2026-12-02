from io import BytesIO
from uuid import uuid4

from PIL import Image, ImageDraw, ImageFont

from django.conf import settings
from django.core.files.base import ContentFile

AVATAR_SIZE = (200, 200)
AVATAR_BACKGROUND_COLOR = "#dce6ef"
AVATAR_TEXT_COLOR = "#334155"
AVATAR_FONT_SIZE = 110


def make_avatar(name):
    image = Image.new("RGB", AVATAR_SIZE, AVATAR_BACKGROUND_COLOR)
    font_path = settings.BASE_DIR / "static/fonts/Neue_Haas_Grotesk_Display_Pro_75_Bold.otf"
    font = ImageFont.truetype(str(font_path), AVATAR_FONT_SIZE)
    draw = ImageDraw.Draw(image)
    initial = (name.strip()[:1] or "?").upper()
    left, top, right, bottom = draw.textbbox((0, 0), initial, font=font)
    draw.text(
        ((AVATAR_SIZE[0] - right - left) / 2, (AVATAR_SIZE[1] - bottom - top) / 2),
        initial,
        fill=AVATAR_TEXT_COLOR,
        font=font,
    )
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return ContentFile(buffer.getvalue(), name=f"avatar_{uuid4()}.png")
