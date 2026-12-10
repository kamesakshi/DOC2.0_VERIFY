---
title: "DocVerify: A QR-Based Document Authenticity and Integrity Verification System"
subtitle: "Micro-Project Report"
author: "Name: ______________    Roll No: ______________    Guide: ______________"
---

# 1. Abstract

Digital certificates, mark sheets and official records can be altered with ordinary editing tools,
and manual checking is slow and unreliable. DocVerify is a web application that records the
SHA-256 hash of a document at the time of registration, assigns it a unique identifier and issues a
QR code containing a verification link. A verifier opens the link, uploads the file in hand, and the
system recalculates the hash and compares it with the registered value, reporting AUTHENTIC,
TAMPERED or NOT REGISTERED. The system is written in Python with a Streamlit interface and an SQLite
database. It demonstrates file integrity verification; it does not establish the legal identity of
an issuer or the truth of a document before it was registered.

# 2. Problem Statement

Digital documents such as certificates, academic records, identity documents and official records
can be modified without authorization. Verifying them manually is time-consuming and unreliable,
because a well-edited file looks identical to the original. A simple mechanism is needed to detect
whether a file has changed since it was issued.

# 3. Objectives

1. Register documents and calculate their SHA-256 hashes automatically.
2. Generate a unique document ID and a QR code with a working verification URL.
3. Detect any modification of a registered document.
4. Keep a history of all verification attempts.
5. Provide a dashboard and a live tampering demonstration.

# 4. Scope

**In scope:** PDF, PNG and JPG files up to 10 MB; one administrator; use on a single computer or a
trusted local network; integrity checking of exact digital files.

**Out of scope:** proving issuer identity (digital signatures), checking printed or photographed
copies, detecting which words changed in an unknown file, internet-scale deployment.

# 5. Existing System and Proposed System

| Aspect | Existing (manual) system | Proposed system (DocVerify) |
|---|---|---|
| Method | Visual inspection, phone calls, emails to the issuer | Hash comparison |
| Time | Often days | Seconds |
| Small edits | Easily missed | Any changed byte changes the hash |
| Access to record | Contact the office | Scan a QR code |
| Audit trail | Usually none | Verification history in a database |
| Limitation | Subjective and slow | Needs the exact original digital file |

# 6. Functional Requirements

| ID | Requirement |
|---|---|
| FR1 | The administrator shall sign in with a password. |
| FR2 | The system shall accept PDF, PNG and JPG files with name, category and issuer. |
| FR3 | The system shall compute SHA-256 and store it with metadata and a unique ID. |
| FR4 | The system shall reject duplicate and invalid files. |
| FR5 | The system shall generate a downloadable QR code and registration receipt. |
| FR6 | The QR link shall open the verification page for that document. |
| FR7 | The system shall report AUTHENTIC, TAMPERED or NOT REGISTERED. |
| FR8 | The system shall store every verification in a history. |
| FR9 | The administrator shall search, view and download registered documents. |
| FR10 | The system shall offer a tampering simulation and resettable sample data. |
| FR11 | The dashboard shall show counts, recent activity and statistics. |

# 7. Non-Functional Requirements

| Quality | Requirement |
|---|---|
| Security | Validated uploads, parameterized SQL, hashed password, no public file links |
| Integrity | Registered records cannot be updated through the application |
| Usability | Sidebar navigation, colour and text status indicators |
| Performance | Verification of a file up to 10 MB completes within a few seconds on a normal laptop |
| Portability | Windows with Python 3.11 to 3.13 |
| Maintainability | One module per responsibility |
| Availability | Works offline after installation |

# 8. System Architecture

![System architecture](img/architecture.png)

The application has three layers. The **presentation layer** is the Streamlit pages. The **logic
layer** is plain Python modules (validation, hashing, QR, verification) that can be tested without
the interface. The **data layer** is an SQLite database plus a private folder of original files.

# 9. Data Flow Diagrams

## 9.1 Level 0 (context)

![Level 0 data flow diagram](img/dfd0.png)

## 9.2 Level 1

![Level 1 data flow diagram](img/dfd1.png)

# 10. Database Schema

![Entity relationship diagram](img/er.png)

**documents**

| Column | Type | Notes |
|---|---|---|
| document_id | TEXT | Primary key, e.g. DV-3F9A1C07B2D4 |
| document_name | TEXT | Required |
| category | TEXT | Certificate, Academic Record, Identity Document, Other |
| issuer | TEXT | Required |
| original_filename | TEXT | Cleaned, display only |
| stored_filename | TEXT | Unique, generated from the ID |
| sha256_hash | TEXT | Unique, 64 characters |
| file_size | INTEGER | Bytes |
| is_demo | INTEGER | 1 for demonstration data |
| registration_timestamp | TEXT | Local time |

**verification_history**

| Column | Type | Notes |
|---|---|---|
| verification_id | INTEGER | Primary key, auto increment |
| document_id | TEXT | Foreign key to documents; empty if not registered |
| requested_id | TEXT | The ID the user typed, kept even when unknown |
| uploaded_filename | TEXT | Empty for an ID-only check |
| uploaded_hash | TEXT | Empty for an ID-only check |
| verification_status | TEXT | AUTHENTIC, TAMPERED, NOT REGISTERED |
| verification_timestamp | TEXT | Local time |

A third table, **settings** (key, value), holds the password hash and the QR address.

# 11. Methodology

An incremental approach was used: (1) requirements, (2) database design, (3) core logic modules,
(4) user interface, (5) unit testing, (6) browser testing of the full workflow, (7) documentation.

# 12. Algorithms Used

## 12.1 SHA-256

SHA-256 belongs to the SHA-2 family (FIPS 180-4). The message is padded so its length is a multiple
of 512 bits, split into 512-bit blocks, and each block updates eight 32-bit working values through
64 rounds of rotations, shifts, XOR and modular addition. The final eight values form the 256-bit
digest. It is deterministic, one-way, and a one-bit change in the input changes about half of the
output bits (the avalanche effect). No practical collision is publicly known.

## 12.2 Registration

```
validate(file)                      # size, extension, signature, parser
h = SHA256(file bytes)
if h already exists: reject as duplicate
id = "DV-" + 12 random hex characters
save file as id.ext in uploads/
insert (id, metadata, h, time) into documents
qr = QR(base_url + "/verify?doc_id=" + id)
```

## 12.3 Verification

```
h2 = SHA256(uploaded bytes)
if an ID was given:
    record = find by ID
    if no record:                 NOT REGISTERED
    else if h2 == record.hash:    AUTHENTIC
    else:                         TAMPERED
else:
    record = find by hash h2
    AUTHENTIC if found else NOT REGISTERED
save result in verification_history
```

## 12.4 Password storage

PBKDF2 with HMAC-SHA256, a random 16-byte salt and 600,000 iterations.

# 13. Testing Results

32 automated tests and 20 browser checks passed. Details are in `TEST_RESULTS.md`.

| Area | Result |
|---|---|
| Registration, QR content, receipt | Pass |
| Original file reports AUTHENTIC | Pass |
| Three kinds of modification and a single flipped bit report TAMPERED | Pass |
| Unknown ID and unregistered file report NOT REGISTERED | Pass |
| Invalid, mislabelled, damaged and oversized files rejected | Pass |
| Duplicate registration blocked | Pass |
| History stored and statistics correct | Pass |
| QR link opens the correct page without sign-in | Pass |

# 14. Limitations

1. Only the exact file matches. Scans, photos, screenshots and re-saved copies report TAMPERED.
2. A forged document that is registered will verify as AUTHENTIC.
3. Issuer names are typed text; there is no digital signature.
4. Anyone with access to the computer can edit the database or files directly. The trigger protects
   only against changes made through normal updates.
5. Local network and plain HTTP only; the QR link depends on the computer's address.
6. A fake QR code could point to a look-alike site, so verifiers must check the address.
7. Single administrator account; PDFs are not scanned for malware.
8. Anyone who has a document ID can view its registration details.

# 15. Future Enhancements

- Digital signatures (RSA or ECDSA) to prove who issued a document.
- HTTPS deployment with a permanent domain so QR codes never break.
- Multiple users with roles, and revocation or expiry of documents.
- An append-only, hash-chained audit log, or anchoring hashes in an external ledger.
- Bulk registration and an API for other systems.
- Content-level comparison to highlight changed text.

# 16. Conclusion

DocVerify meets its objective: it registers documents, issues QR verification links and detects
modifications with SHA-256. It shows that a strong integrity check can be built with a small amount
of Python, and it makes clear the difference between integrity (the file is unchanged) and
authenticity of origin (who created it), which would require digital signatures.

# 17. References

1. NIST, *FIPS PUB 180-4: Secure Hash Standard*, 2015. <https://csrc.nist.gov/pubs/fips/180-4/upd1/final>
2. ISO/IEC 18004:2024, *QR code bar code symbology specification*. <https://www.iso.org/standard/83389.html>
3. NIST, *SP 800-132: Recommendation for Password-Based Key Derivation*, 2010. <https://csrc.nist.gov/pubs/sp/800/132/final>
4. Python documentation, *hashlib*. <https://docs.python.org/3/library/hashlib.html>
5. Python documentation, *sqlite3*. <https://docs.python.org/3/library/sqlite3.html>
6. Streamlit documentation. <https://docs.streamlit.io/>
7. OWASP, *File Upload Cheat Sheet*. <https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html>
8. pypdf documentation. <https://pypdf.readthedocs.io/>
9. qrcode library. <https://pypi.org/project/qrcode/>
