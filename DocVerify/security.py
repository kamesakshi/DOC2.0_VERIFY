"""Validation of uploaded files. The file CONTENT is checked, not only the name."""
import io
import re
from pathlib import PurePath

from PIL import Image
from pypdf import PdfReader

import config


class ValidationError(ValueError):
    """Raised when an upload must be rejected. The message is shown to the user."""


def detect_type(data: bytes) -> str | None:
    """Identify the real file type from its first bytes (the "magic number")."""
    if data.startswith(b"%PDF-"):
        return "pdf"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if data.startswith(b"\xff\xd8\xff"):
        return "jpg"
    return None


def safe_filename(name: str) -> str:
    """Clean a user supplied filename. It is only ever used as a display label."""
    name = PurePath(str(name).replace("\\", "/")).name
    name = re.sub(r"[^\w .()-]", "_", name).strip(" .")
    name = name.lstrip("-")  # avoids spreadsheet formula tricks in CSV exports
    return name[-120:] or "document"


def check_basic(data: bytes, filename: str) -> str:
    """Size, extension and magic-number checks. Returns the real file type."""
    if not data:
        raise ValidationError("The file is empty.")
    if len(data) > config.MAX_FILE_BYTES:
        raise ValidationError(f"The file is larger than {config.MAX_FILE_MB} MB.")
    extension = PurePath(filename).suffix.lower().lstrip(".")
    if extension not in config.ALLOWED_EXTENSIONS:
        raise ValidationError("Only PDF, PNG and JPG files are allowed.")
    real_type = detect_type(data)
    if real_type is None:
        raise ValidationError("The content is not a real PDF, PNG or JPG file.")
    if real_type != ("jpg" if extension == "jpeg" else extension):
        raise ValidationError(
            f"The file is named .{extension} but its content is {real_type.upper()}."
        )
    return real_type


def check_structure(data: bytes, file_type: str) -> None:
    """Open the file with a real parser. Used before a document is registered."""
    try:
        if file_type == "pdf":
            reader = PdfReader(io.BytesIO(data))
            if reader.is_encrypted:
                raise ValidationError("Password-protected PDFs are not supported.")
            if len(reader.pages) == 0:
                raise ValidationError("The PDF has no pages.")
        else:
            with Image.open(io.BytesIO(data)) as image:
                if image.width * image.height > config.MAX_IMAGE_PIXELS:
                    raise ValidationError("The image dimensions are too large.")
                image.verify()
    except ValidationError:
        raise
    except Exception as error:  # parsers raise many different error types
        raise ValidationError("The file is damaged and cannot be opened.") from error
