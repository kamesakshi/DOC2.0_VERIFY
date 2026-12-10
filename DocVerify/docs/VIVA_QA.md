# Explanations and Viva Questions

## SHA-256 in simple words
SHA-256 reads every byte of a file and produces a fixed 256-bit result, written as 64 hexadecimal
characters. Think of it as a fingerprint. It is **deterministic** (same input, same output),
**one-way** (you cannot rebuild the file from it), **collision resistant** (nobody knows a practical
way to make two different files with the same value), and it has an **avalanche effect** (a tiny
change alters the whole result).

## How the QR code works
A QR code is a two-dimensional barcode that stores text, with error correction so it still scans if
slightly damaged. Ours stores a URL: `http://<computer-address>:8501/verify?doc_id=<ID>`. The phone
opens the URL, Streamlit shows the verification page and reads `doc_id`. The QR code contains no
hash and does not verify anything by itself.

## How tampering is detected
1. At registration: `H1 = SHA256(original file)` is stored.
2. At verification: `H2 = SHA256(uploaded file)` is calculated.
3. `H1 == H2` means AUTHENTIC; otherwise TAMPERED.
The system does not read or "understand" the document. It compares fingerprints.

## Viva questions

**1. What is the aim of your project?**
To register documents, give each a QR verification link, and detect modifications using SHA-256.

**2. What is hashing?**
Converting data of any size into a fixed-size value that represents it.

**3. Difference between hashing and encryption?**
Encryption is reversible with a key and hides data. Hashing is one-way and checks integrity.

**4. Why SHA-256 and not MD5 or SHA-1?**
Practical collisions have been demonstrated for MD5 and SHA-1. None is publicly known for SHA-256.

**5. Can two files have the same SHA-256 hash?**
In theory yes, because inputs are unlimited and outputs are finite. In practice finding such a pair
is considered computationally infeasible.

**6. Can you get the document back from the hash?**
No.

**7. If I rename the file, does the result change?**
No. The name is not part of the file's bytes. (The upload must still have a PDF, PNG or JPG extension
matching its content.)

**8. If I open a PDF and save it again without editing?**
It may show TAMPERED, because the program can rewrite internal bytes or metadata.

**9. Will a photo or scan of the printed certificate verify?**
No. It is a different file.

**10. Does AUTHENTIC mean the certificate is real?**
It means the file is identical to the registered one. If a fake was registered, it also matches.

**11. What does the QR code contain?**
A verification URL with the document ID.

**12. What if someone copies the QR code onto a fake certificate?**
The page shows the real record's details, and uploading the fake file gives TAMPERED. That is why
scanning alone is never treated as verification.

**13. What is the difference between TAMPERED and NOT REGISTERED?**
TAMPERED: the ID exists but the hash differs. NOT REGISTERED: there is no such record.

**14. Why can't you say TAMPERED when no ID is given?**
Without an ID there is no original to compare with.

**15. Why SQLite?**
It is built into Python, needs no server, and suits a small single-computer application.

**16. What is SQL injection and how do you prevent it?**
Attacker text being executed as SQL. We pass all values as `?` parameters.

**17. How do you validate uploads?**
Size limit, allowed extension, file signature (magic number), and opening it with pypdf or Pillow.

**18. Can the stored hash be changed?**
Not through the application, and a database trigger rejects updates. A person with full access to the
computer could still alter the database file; that is a limitation.

**19. How is the admin password stored?**
As a salted PBKDF2-SHA256 hash with 600,000 iterations, never as plain text.

**20. Why use PBKDF2 for passwords but plain SHA-256 for files?**
Passwords are short and guessable, so hashing them must be slow and salted. Files need a fast,
repeatable fingerprint.

**21. What is Streamlit?**
A Python library that builds web interfaces without writing HTML or JavaScript for each screen.

**22. Is your project blockchain based?**
No. Hashes are stored in SQLite. Anchoring them in a ledger is a possible enhancement.

**23. How would you prove who issued the document?**
With a digital signature: the issuer signs the hash with a private key and others check it with the
public key.

**24. What happens if the app is not running when someone scans?**
The link cannot load. A real system would be hosted on a server with HTTPS.
