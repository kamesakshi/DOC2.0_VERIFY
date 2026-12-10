"""The verification logic: compare an uploaded file with the registered hash."""
from dataclasses import dataclass
from urllib.parse import parse_qs, urlsplit

import config
import database
import hashing
import security


@dataclass
class VerificationResult:
    status: str                  # AUTHENTIC, TAMPERED or NOT REGISTERED
    requested_id: str            # what the user typed ("" if nothing)
    document: dict | None        # registration record, if found
    uploaded_filename: str | None
    uploaded_hash: str | None
    timestamp: str


def normalise_id(text: str) -> str:
    """Accept an ID in any letter case, or a whole verification link."""
    text = (text or "").strip()
    if "doc_id=" in text:
        text = parse_qs(urlsplit(text).query).get("doc_id", [text])[0]
    return text.strip().upper()[:40]


def verify(document_id: str, data: bytes | None = None,
           filename: str | None = None) -> VerificationResult:
    """Run one verification and save it in the history."""
    requested = normalise_id(document_id)
    if data is None and not requested:
        raise security.ValidationError("Enter a Document ID or upload a file.")

    uploaded_hash = None
    if data is not None:
        # Only the type and size are checked here. A modified file may be damaged,
        # and it must still be reported as TAMPERED, so it is not parsed.
        security.check_basic(data, filename or "")
        uploaded_hash = hashing.sha256_bytes(data)
        filename = security.safe_filename(filename)
    else:
        filename = None

    if requested:
        document = database.get_document(requested)
        if document is None:
            status = config.NOT_REGISTERED
        elif data is None:
            raise security.ValidationError("Upload the file you want to check.")
        elif hashing.hashes_match(uploaded_hash, document["sha256_hash"]):
            status = config.AUTHENTIC
        else:
            status = config.TAMPERED
    else:
        # No ID: the only thing we can do is look for an identical registered file.
        document = database.get_document_by_hash(uploaded_hash)
        status = config.AUTHENTIC if document else config.NOT_REGISTERED

    timestamp = database.now()
    database.add_history(
        document["document_id"] if document else None,
        requested or None, filename, uploaded_hash, status, timestamp,
    )
    return VerificationResult(status, requested, document, filename,
                              uploaded_hash, timestamp)
