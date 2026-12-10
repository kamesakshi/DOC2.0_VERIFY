# Test Cases and Results

**Environment used:** Linux, Python 3.13, Streamlit 1.68.0, headless Chromium. The phone was
*emulated* in the browser. Not yet tested: Windows itself and a physical phone camera. Run TC-01 to
TC-12 once on your own laptop and phone before the demonstration.

| ID | Test case | Steps | Expected output | Result |
|---|---|---|---|---|
| TC-01 | Register a document | Register Document, upload PDF, fill fields | Document ID and 64-character hash | Pass |
| TC-02 | QR generation | Download the QR PNG and decode it | `.../verify?doc_id=<same ID>` | Pass |
| TC-03 | QR link, signed out | Open the decoded URL in a new phone-sized browser | Verify page with ID filled in | Pass |
| TC-04 | Verify original | Upload the original | AUTHENTIC | Pass |
| TC-05 | Verify modified | Upload the forged copy | TAMPERED, hashes differ | Pass |
| TC-06 | Unknown ID | Enter DV-000000000000 | NOT REGISTERED | Pass |
| TC-07 | Invalid file | Register a text file renamed `.pdf` | "not a real PDF, PNG or JPG" | Pass |
| TC-08 | Duplicate | Register the same file twice | "Duplicate registration blocked" | Pass |
| TC-09 | History | Verification History after checks | One row per check | Pass |
| TC-10 | Download original | Document Management > download | Byte-identical file | Pass |
| TC-11 | Reset demo data | Dashboard > Reset | Demo data reloaded, own documents kept | Pass |
| TC-12 | Access control | Open admin pages signed out | Sign-in form | Pass |
| TC-13 | Direct file access | Request `/uploads/<file>` in the browser | File is not served | Pass |
| TC-14 | HTML in a name | Register `<b>Test</b>` | Shown as text, not formatted | Pass |

## Automated tests (`python -m pytest -v`): 32 passed

They cover the SHA-256 reference value, registration of PDF, PNG and JPG, QR URL, authentic and
three tampering methods, a single flipped bit, both NOT REGISTERED paths, seven invalid uploads,
wrong extension, duplicates, history and statistics, record immutability, altered stored files,
filename cleaning, search safety, demo reset, receipt content and the admin password.
