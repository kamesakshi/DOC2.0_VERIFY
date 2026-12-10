import streamlit as st

import ui

ui.header("About DocVerify", "A QR-Based Document Authenticity and Integrity Verification System")

st.markdown("""
**Objective.** Register sample documents, generate QR-based verification links and detect
document modifications using SHA-256 hashing.

### How it works
1. **Register:** the SHA-256 hash of the file is calculated and stored with a unique Document ID.
2. **QR code:** it holds the link to the verification page for that ID.
3. **Verify:** the uploaded file is hashed again and compared with the stored hash.
4. **Result:** AUTHENTIC, TAMPERED or NOT REGISTERED, saved to the history.

### What SHA-256 does
SHA-256 turns any file into a 256-bit fingerprint (64 hexadecimal characters). The same bytes
always give the same fingerprint. If even one byte changes, the fingerprint changes completely.
The **QR code only provides access** to the verification page; **SHA-256 does the integrity check**.
""")

st.warning(
    "**Scope of trust.** This project demonstrates integrity verification. It does not "
    "independently prove the legal identity of the issuer, and it cannot guarantee that a "
    "document was genuine before it was registered.")

st.markdown("""
### Technology
Python, Streamlit, SQLite, hashlib (SHA-256), qrcode, pypdf, Pillow, ReportLab, pypdfium2.

### Limitations
- Only the exact digital file can match. A scan, photo, screenshot or re-saved copy will not.
- The QR link works only while this app is running and reachable on the network.
- Traffic uses plain HTTP on the local network; a real deployment needs HTTPS.
""")
