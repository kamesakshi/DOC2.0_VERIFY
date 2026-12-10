"""Builds verification URLs and turns them into QR code images."""
import io
import os
import socket
from urllib.parse import quote, urlsplit

import qrcode

import config
import database


def get_lan_ip() -> str:
    """The address of this computer on the local network (nothing is sent)."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("10.255.255.255", 1))
            return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def default_base_url(port: int = 8501) -> str:
    return f"http://{get_lan_ip()}:{port}"


def is_valid_base_url(url: str) -> bool:
    parts = urlsplit(url.strip())
    return parts.scheme in ("http", "https") and bool(parts.netloc)


def get_base_url(port: int = 8501) -> str:
    """Priority: environment variable, then saved setting, then auto-detection."""
    custom = os.environ.get("DOCVERIFY_BASE_URL") or database.get_setting("base_url")
    return (custom or default_base_url(port)).rstrip("/")


def verification_url(document_id: str, base_url: str) -> str:
    return f"{base_url.rstrip('/')}/verify?doc_id={quote(document_id)}"


def make_qr_png(text: str) -> bytes:
    code = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,
                         box_size=10, border=4)
    code.add_data(text)
    code.make(fit=True)
    buffer = io.BytesIO()
    code.make_image(fill_color="#0b1f3a", back_color="white").save(buffer, format="PNG")
    return buffer.getvalue()


def create_qr(document_id: str, base_url: str) -> tuple[bytes, str]:
    """Generate the QR image, keep a copy in generated_qr/ and return (png, url)."""
    url = verification_url(document_id, base_url)
    png = make_qr_png(url)
    config.ensure_folders()
    (config.QR_DIR / f"{document_id}.png").write_bytes(png)
    return png, url
