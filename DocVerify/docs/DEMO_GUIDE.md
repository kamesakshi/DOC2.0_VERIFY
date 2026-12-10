# Demonstration Guide

## A. Checklist, 10 minutes before

1. Turn on the phone hotspot and connect the laptop to it (or use Wi-Fi that you have tested).
2. Start the app and sign in.
3. Dashboard > *Demonstration data* > tick the box > **Reset demonstration data**.
4. Dashboard > *QR link address*: check it is the laptop's current address.
5. Scan any QR code with the phone to confirm the page opens.
6. Close unrelated windows and set browser zoom to 100% or 110%.

## B. Demonstration script (about 5 minutes)

| Step | Do | Say | Expected on screen |
|---|---|---|---|
| 1 | Open **Dashboard** | "This shows registered documents and every check made on them." | 3 demo documents |
| 2 | **Live Tampering Simulation** > choose College Certificate > **Create and register sample** | "A new certificate is created and registered now. The data is a demonstration, not a real certificate." | Document ID |
| 3 | Point at the hash | "This 64-character SHA-256 value is the file's fingerprint." | Hash |
| 4 | Scan the QR code with the phone | "The QR code is only a link to the verification page." | Phone shows registration details |
| 5 | **Download ORIGINAL document**, upload it in step 3, **Verify uploaded file** | "Same bytes, same hash." | Green **AUTHENTIC** |
| 6 | Step 4: keep *Forge a value* > **Generate modified copy** | "Someone changes grade B to A+. It looks perfectly genuine." | Two certificates side by side |
| 7 | **Download MODIFIED document**, upload it in step 5, **Verify uploaded file** | "The eye is fooled, the hash is not." | Red **TAMPERED**, differing characters in red |
| 8 | Choose *Add one invisible byte* > Generate > **Quick check** | "This looks identical, only one byte was added, and it still fails." | **TAMPERED** |
| 9 | **Verify Document**: type `DV-000000000000` > **Verify document** | "An ID we never issued." | **NOT REGISTERED** |
| 10 | **Verification History**, then **Dashboard** | "Every attempt is recorded." | Updated table and charts |

**If the phone cannot connect:** click **Open verification page** on the laptop and say that the QR
code contains exactly this link. Do not spend demonstration time on the network.

## C. Optional: edit the PDF yourself

1. Download the original from the simulation.
2. Open it in any PDF editor (or Microsoft Edge, add text, then Save a copy).
3. Upload your edited copy in step 5. It shows **TAMPERED**.

## D. Showing it on the phone

To verify a file on the phone itself, the file must be on the phone. Send it as a **document**
(email, Drive, or WhatsApp "Document"), never as a photo or screenshot.

## E. Five-minute presentation

**0:00 to 0:40, Problem.** "Certificates and mark sheets are now shared as files, and files are easy to
edit. Checking them by eye does not work, and calling the issuer takes days."

**0:40 to 1:20, Solution.** "DocVerify records a fingerprint of the document when it is registered.
Later, anyone can scan a QR code, upload the file they received, and see within seconds whether it is
the same file."

**1:20 to 2:20, How it works.** "The fingerprint is SHA-256. The same file always gives the same value,
and changing even one byte gives a completely different one. We store that value with a unique ID in
SQLite. The QR code carries a link with the ID. At verification we hash the uploaded file again and
compare. There are three answers: authentic, tampered, or not registered."

**2:20 to 3:00, Design and security.** "It is built with Python, Streamlit and SQLite. Uploads are
checked by their content and not only their name, queries are parameterized, stored files are not
publicly linked, registered records cannot be updated, and admin pages need a password."

**3:00 to 4:20, Short demo.** Do steps 2, 5, 6 and 7 above.

**4:20 to 5:00, Limits and future.** "DocVerify proves that a file has not changed since registration.
It does not prove who issued it, or that it was true to begin with. The next step would be digital
signatures and HTTPS hosting. Thank you."
