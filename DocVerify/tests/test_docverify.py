"""Automated tests.  Run:  python -m pytest -v
They use a temporary folder, so your real data is never touched."""
import io
import os
import sqlite3
import sys
import tempfile
from pathlib import Path

import pytest
from PIL import Image
from pypdf import PdfReader

os.environ["DOCVERIFY_HOME"] = tempfile.mkdtemp()
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import auth  # noqa: E402
import config  # noqa: E402
import database  # noqa: E402
import demo_generator  # noqa: E402
import document_manager  # noqa: E402
import hashing  # noqa: E402
import qr_generator  # noqa: E402
import security  # noqa: E402
import verification  # noqa: E402


@pytest.fixture(autouse=True)
def clean_database():
    config.DB_PATH.unlink(missing_ok=True)
    database.init_db()


def register(serial="T-1", **extra):
    data = demo_generator.build_sample_pdf("certificate", serial)
    doc = document_manager.register_document(
        "Test Certificate", "Certificate", "Test College", "cert.pdf", data, **extra)
    return doc, data


def image_bytes(fmt):
    buffer = io.BytesIO()
    Image.new("RGB", (40, 40), "navy").save(buffer, format=fmt)
    return buffer.getvalue()


def test_sha256_known_value():
    assert hashing.sha256_bytes(b"abc") == (
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")


def test_register_stores_record_and_file():
    doc, data = register()
    assert doc["document_id"].startswith("DV-")
    assert database.get_document(doc["document_id"])["sha256_hash"] == hashing.sha256_bytes(data)
    assert document_manager.read_stored_file(doc) == (data, True)


@pytest.mark.parametrize("fmt,name", [("PNG", "a.png"), ("JPEG", "a.jpg"), ("JPEG", "a.jpeg")])
def test_images_can_be_registered(fmt, name):
    document_manager.register_document("Img", "Other", "Org", name, image_bytes(fmt))


def test_qr_contains_verification_url():
    doc, _ = register()
    png, url = qr_generator.create_qr(doc["document_id"], "http://192.168.1.5:8501/")
    assert url == f"http://192.168.1.5:8501/verify?doc_id={doc['document_id']}"
    assert png.startswith(b"\x89PNG")
    assert (config.QR_DIR / f"{doc['document_id']}.png").exists()


def test_original_is_authentic():
    doc, data = register()
    assert verification.verify(doc["document_id"], data, "cert.pdf").status == "AUTHENTIC"


def test_full_url_and_lowercase_id_accepted():
    doc, data = register()
    link = f"http://x:8501/verify?doc_id={doc['document_id'].lower()}"
    assert verification.verify(link, data, "cert.pdf").status == "AUTHENTIC"


@pytest.mark.parametrize("mode", ["forge", "text", "byte"])
def test_modified_copy_is_tampered(mode):
    doc, data = register()
    changed = demo_generator.modify_pdf(data, mode, "certificate")
    assert changed != data
    assert len(PdfReader(io.BytesIO(changed)).pages) == 1  # still a readable PDF
    assert verification.verify(doc["document_id"], changed, "x.pdf").status == "TAMPERED"


def test_single_flipped_byte_is_tampered():
    doc, data = register()
    changed = bytearray(data)
    changed[len(changed) // 2] ^= 1
    result = verification.verify(doc["document_id"], bytes(changed), "x.pdf")
    assert result.status == "TAMPERED"


def test_unknown_id_is_not_registered():
    result = verification.verify("DV-000000000000")
    assert result.status == "NOT REGISTERED" and result.document is None


def test_unregistered_file_without_id():
    result = verification.verify("", image_bytes("PNG"), "x.png")
    assert result.status == "NOT REGISTERED"


def test_registered_file_without_id_is_found():
    doc, data = register()
    result = verification.verify("", data, "cert.pdf")
    assert result.document["document_id"] == doc["document_id"]


@pytest.mark.parametrize("name,data", [
    ("notes.txt", b"hello"),
    ("fake.pdf", b"this is plain text"),
    ("program.pdf", b"MZ\x90\x00"),
    ("empty.pdf", b""),
    ("broken.pdf", b"%PDF-1.7 broken"),
    ("broken.png", b"\x89PNG\r\n\x1a\nbroken"),
    ("huge.pdf", b"%PDF-" + b"0" * (config.MAX_FILE_BYTES + 1)),
])
def test_invalid_uploads_rejected(name, data):
    with pytest.raises(security.ValidationError):
        document_manager.register_document("A", "Other", "B", name, data)
    assert database.list_documents() == []


def test_wrong_extension_rejected():
    with pytest.raises(security.ValidationError):
        document_manager.register_document("A", "Other", "B", "x.pdf", image_bytes("PNG"))


def test_duplicate_registration_blocked():
    doc, data = register()
    with pytest.raises(document_manager.DuplicateDocumentError) as error:
        document_manager.register_document("Again", "Other", "B", "copy.pdf", data)
    assert error.value.existing["document_id"] == doc["document_id"]
    assert len(database.list_documents()) == 1


def test_history_is_stored():
    doc, data = register()
    verification.verify(doc["document_id"], data, "good.pdf")
    verification.verify(doc["document_id"], data + b" ", "bad.pdf")
    verification.verify("DV-NOPE")
    history = database.list_history()
    assert [h["verification_status"] for h in history] == ["NOT REGISTERED", "TAMPERED", "AUTHENTIC"]
    assert history[1]["uploaded_filename"] == "bad.pdf"
    stats = database.get_statistics()
    assert (stats["verified_documents"], stats["tampered"], stats["not_registered"]) == (1, 1, 1)


def test_registered_hash_cannot_be_changed():
    register()
    with pytest.raises(sqlite3.IntegrityError):
        with database.connect() as db:
            db.execute("UPDATE documents SET sha256_hash = ?", ("0" * 64,))


def test_changed_stored_file_is_noticed():
    doc, _ = register()
    path = config.UPLOAD_DIR / doc["stored_filename"]
    path.write_bytes(path.read_bytes() + b"x")
    assert document_manager.read_stored_file(doc)[1] is False


def test_filenames_are_sanitised():
    data = demo_generator.build_sample_pdf("marksheet", "T-9")
    doc = document_manager.register_document("A", "Other", "B", "..\\..\\evil<1>.pdf", data)
    assert doc["original_filename"] == "evil_1_.pdf"
    assert doc["stored_filename"] == f"{doc['document_id']}.pdf"


def test_search_is_safe_and_literal():
    doc, _ = register()
    assert database.list_documents("' OR 1=1 --") == []
    assert database.list_documents("%") == []
    assert len(database.list_documents(doc["document_id"][3:8])) == 1
    assert len(database.list_documents("test cert")) == 1


def test_demo_data_reset_keeps_own_documents():
    own, _ = register("MINE")
    assert demo_generator.load_demo_data() == 3
    assert demo_generator.load_demo_data() == 0
    assert demo_generator.reset_demo_data() == 3
    assert len(database.list_documents()) == 4
    assert database.get_document(own["document_id"])


def test_receipt_contains_details():
    doc, _ = register()
    png, url = qr_generator.create_qr(doc["document_id"], "http://localhost:8501")
    receipt = document_manager.build_receipt(doc, url, png)
    text = PdfReader(io.BytesIO(receipt)).pages[0].extract_text()
    assert doc["document_id"] in text and doc["sha256_hash"] in text


def test_admin_password():
    auth.set_password("correct-horse")
    assert auth.check_password("correct-horse")
    assert not auth.check_password("wrong-guess")
    assert "correct-horse" not in database.get_setting("admin_password")
