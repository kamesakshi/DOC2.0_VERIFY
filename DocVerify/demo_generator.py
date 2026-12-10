"""Creates DEMONSTRATION documents and modified (tampered) copies of them."""
import difflib
import io

from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas

import config
import database
import document_manager

PAGE = landscape(A4)
ISSUER = "Demo Institute of Technology (Fictional)"
WARNING = "DEMONSTRATION DOCUMENT - NOT A GENUINE CERTIFICATE"

# "field" is the line that the forgery option rewrites: (text, forged text, y position)
TEMPLATES = {
    "certificate": {
        "name": "College Certificate",
        "category": "Certificate",
        "title": "CERTIFICATE OF ACHIEVEMENT",
        "lines": ["This is to certify that", "SAMPLE STUDENT",
                  "has completed the course Fundamentals of Cyber Security"],
        "field": ("Grade awarded: B", "Grade awarded: A+", 232),
    },
    "internship": {
        "name": "Internship Completion Certificate",
        "category": "Certificate",
        "title": "INTERNSHIP COMPLETION CERTIFICATE",
        "lines": ["This is to certify that", "SAMPLE STUDENT",
                  "has completed an internship in the Information Security team"],
        "field": ("Duration of internship: 4 weeks", "Duration of internship: 6 months", 232),
    },
    "marksheet": {
        "name": "Academic Marksheet",
        "category": "Academic Record",
        "title": "STATEMENT OF MARKS - SEMESTER V",
        "lines": ["Student: SAMPLE STUDENT     Roll number: DEMO-001",
                  "Python Programming: 78 / 100     Database Systems: 71 / 100",
                  "Computer Networks: 66 / 100"],
        "field": ("Cyber Security: 48 / 100", "Cyber Security: 95 / 100", 232),
    },
}

MODIFICATIONS = {
    "forge": "Forge a value (change the grade, duration or marks)",
    "text": "Add extra text to the page",
    "byte": "Add one invisible byte (looks identical)",
}


def build_sample_pdf(kind: str, serial: str = "DEMO-0001") -> bytes:
    """Draw a sample document. The same inputs always give the same bytes."""
    template = TEMPLATES[kind]
    width, height = PAGE
    buffer = io.BytesIO()
    page = canvas.Canvas(buffer, pagesize=PAGE, invariant=1)
    page.setTitle(f"{template['name']} (Demonstration)")

    page.setStrokeColorRGB(0.043, 0.122, 0.227)
    page.setLineWidth(4)
    page.rect(25, 25, width - 50, height - 50)
    page.setLineWidth(1)
    page.rect(33, 33, width - 66, height - 66)

    page.setFillColorRGB(0.75, 0.1, 0.1)
    page.setFont("Helvetica-Bold", 12)
    page.drawCentredString(width / 2, height - 62, WARNING)

    page.setFillColorRGB(0.043, 0.122, 0.227)
    page.setFont("Helvetica-Bold", 18)
    page.drawCentredString(width / 2, height - 105, ISSUER)
    page.setFont("Times-Bold", 28)
    page.drawCentredString(width / 2, height - 155, template["title"])

    y = height - 215
    for line in template["lines"]:
        page.setFont("Times-Roman", 17)
        page.drawCentredString(width / 2, y, line)
        y -= 38

    original, _, field_y = template["field"]
    page.setFont("Times-Bold", 19)
    page.drawCentredString(width / 2, field_y, original)

    page.setFont("Helvetica", 11)
    page.drawString(70, 110, f"Serial number: {serial}")
    page.drawString(70, 92, "Date of issue: 01 June 2026")
    page.line(width - 250, 112, width - 70, 112)
    page.drawCentredString(width - 160, 96, "Sample signature (not real)")
    page.drawCentredString(width / 2, 50, WARNING)
    page.save()
    return buffer.getvalue()


def _overlay(data: bytes, draw) -> bytes:
    """Draw on top of the first page of any PDF and return the new file."""
    writer = PdfWriter(clone_from=io.BytesIO(data))
    page = writer.pages[0]
    width, height = float(page.mediabox.width), float(page.mediabox.height)
    layer = io.BytesIO()
    pen = canvas.Canvas(layer, pagesize=(width, height))
    draw(pen, width, height)
    pen.save()
    page.merge_page(PdfReader(layer).pages[0])
    output = io.BytesIO()
    writer.write(output)
    return output.getvalue()


def modify_pdf(data: bytes, mode: str, kind: str = "certificate", text: str = "") -> bytes:
    """Return a tampered copy. The original bytes are not changed."""
    if mode == "byte":
        return data + b" "

    if mode == "forge":
        _, forged, field_y = TEMPLATES[kind]["field"]

        def draw(pen, width, height):
            pen.setFillColorRGB(1, 1, 1)
            pen.rect(width / 2 - 190, field_y - 8, 380, 30, fill=1, stroke=0)
            pen.setFillColorRGB(0.043, 0.122, 0.227)
            pen.setFont("Times-Bold", 19)
            pen.drawCentredString(width / 2, field_y, forged)
    else:
        message = text.strip() or "Awarded with Distinction"

        def draw(pen, width, height):
            pen.setFillColorRGB(0.043, 0.122, 0.227)
            pen.setFont("Times-Italic", 16)
            pen.drawCentredString(width / 2, 160, message[:80])

    return _overlay(data, draw)


def describe_changes(original: bytes, modified: bytes) -> dict:
    """Facts that explain to an audience why the two files differ."""
    first_difference = next(
        (i for i, (a, b) in enumerate(zip(original, modified)) if a != b),
        min(len(original), len(modified)),
    )

    def text_of(data):
        try:
            pages = PdfReader(io.BytesIO(data)).pages
            return "\n".join(p.extract_text() or "" for p in pages).splitlines()
        except Exception:
            return []

    added, removed = [], []
    for line in difflib.ndiff(text_of(original), text_of(modified)):
        if line.startswith("+ ") and line[2:].strip():
            added.append(line[2:].strip())
        elif line.startswith("- ") and line[2:].strip():
            removed.append(line[2:].strip())
    return {
        "original_size": len(original),
        "modified_size": len(modified),
        "first_difference": first_difference,
        "added_text": added,
        "removed_text": removed,
    }


def write_sample_files() -> None:
    """Put original and tampered copies in assets/samples/ for manual uploads."""
    config.ensure_folders()
    for kind in TEMPLATES:
        original = build_sample_pdf(kind)
        (config.SAMPLE_DIR / f"{kind}_ORIGINAL.pdf").write_bytes(original)
        (config.SAMPLE_DIR / f"{kind}_TAMPERED.pdf").write_bytes(
            modify_pdf(original, "forge", kind))


def load_demo_data() -> int:
    """Register the three sample documents (skips ones already present)."""
    write_sample_files()
    added = 0
    for kind, template in TEMPLATES.items():
        data = (config.SAMPLE_DIR / f"{kind}_ORIGINAL.pdf").read_bytes()
        try:
            document_manager.register_document(
                f"{template['name']} (DEMO)", template["category"], ISSUER,
                f"{kind}_ORIGINAL.pdf", data, is_demo=True)
            added += 1
        except document_manager.DuplicateDocumentError:
            pass
    return added


def reset_demo_data() -> int:
    """Delete demonstration records and their history, then load them again.
    Documents that you registered yourself are not touched."""
    for doc in database.delete_demo_documents():
        (config.UPLOAD_DIR / doc["stored_filename"]).unlink(missing_ok=True)
        (config.QR_DIR / f"{doc['document_id']}.png").unlink(missing_ok=True)
    return load_demo_data()
