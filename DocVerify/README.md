# DocVerify

**A QR-Based Document Authenticity and Integrity Verification System**

Register a document, get a QR code that opens its verification page, and detect any change to
the file using SHA-256.

> DocVerify checks **integrity**: is this file identical to the registered one? It does not prove
> the issuer's legal identity, or that the document was genuine before registration.

---

## 1. Setup on Windows (VS Code), step by step

### Install once
1. Install **Python 3.11, 3.12 or 3.13** from <https://www.python.org/downloads/windows/>.
   On the first installer screen tick **Add python.exe to PATH**.
2. Install **VS Code** from <https://code.visualstudio.com/> and add the **Python** extension.

### Open the project
3. Right-click `DocVerify.zip` and choose **Extract All**. Do not run it from inside the ZIP.
4. In VS Code: **File > Open Folder** and choose the `DocVerify` folder (the one containing `app.py`).
5. **Terminal > New Terminal**.

### Create the environment and install (first time only)
6. Type these one at a time, pressing Enter after each:

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

A *virtual environment* (`.venv`) is a private folder of libraries for this project only.
These commands call it directly, so you do not need to "activate" it.

### Run
7. Start the app:

```powershell
.venv\Scripts\python.exe -m streamlit run app.py
```

8. Your browser opens <http://localhost:8501>. On the first run, **create the administrator
   password** (8 characters or more).
9. To stop: click the terminal and press **Ctrl + C**.

**Shortcut:** double-click `run_windows.bat`. It does steps 6 and 7 for you.

Installing needs internet once. After that the app runs offline.

---

## 2. Scanning the QR code with a phone

The QR code holds a link such as `http://192.168.1.5:8501/verify?doc_id=DV-3F9A1C07B2D4`.
The phone can open it only if:

1. The app is running on your laptop.
2. Phone and laptop are on the **same network**. College Wi-Fi often blocks devices from seeing
   each other, so the reliable choice is your **phone's hotspot** with the laptop connected to it.
3. When Windows Firewall asks about Python, click **Allow** and tick the type of network you are
   using (Windows often treats a hotspot as *Public*).
4. If the address is wrong (for example, with a VPN on), run `ipconfig`, find the **IPv4 Address**
   of your Wi-Fi adapter, and save `http://THAT-ADDRESS:8501` on the Dashboard under
   *QR link address*.

The address can change when you change networks, so generate or display QR codes **after**
connecting to the network you will demonstrate on. A printed QR code keeps the old address.

---

## 3. Pages

| Page | Who | What it does |
|---|---|---|
| Dashboard | Admin | Totals, charts, recent activity, QR address, demo data reset |
| Register Document | Admin | Upload, hash, store, QR code, receipt |
| Verify Document | Anyone | The page a QR code opens: AUTHENTIC / TAMPERED / NOT REGISTERED |
| Live Tampering Simulation | Admin | Five-step classroom demonstration |
| Document Management | Admin | Search, details, hash, download original, QR |
| Verification History | Admin | Every check, filters, CSV export |
| About Project | Anyone | Explanation and limitations |

---

## 4. Project structure

```
DocVerify/
├── app.py               start here: navigation and first-run setup
├── config.py            folders, size limit, categories
├── database.py          SQLite tables and parameterized queries
├── hashing.py           SHA-256
├── security.py          file validation and filename cleaning
├── auth.py              administrator password (PBKDF2)
├── qr_generator.py      verification URL and QR image
├── document_manager.py  registration, stored files, receipt PDF
├── verification.py      AUTHENTIC / TAMPERED / NOT REGISTERED logic
├── demo_generator.py    sample documents and tampered copies
├── ui.py                shared screen components
├── reset_password.py    use if you forget the password
├── views/               one file per page (7 files)
├── assets/              style.css, logo, sample PDFs (created on first run)
├── data/                docverify.db (created on first run)
├── uploads/             stored originals (never served by a public link)
├── generated_qr/        QR images
├── tests/               automated tests
├── docs/                report, demo guide, viva questions, test results
└── .streamlit/          theme and upload limit
```

The page folder is called `views/`, not `pages/`. Streamlit gives a folder named `pages` its own
automatic navigation, which made a verification link show "Page not found" just after start-up.

---

## 5. Running the tests

```powershell
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe -m pytest -v
```

Expected: `32 passed`. The tests use a temporary folder and do not touch your data.

---

## 6. Troubleshooting

| Problem | Fix |
|---|---|
| `py` or `python` is not recognised | Reinstall Python and tick *Add python.exe to PATH*, then restart VS Code |
| `No module named streamlit` | Use the full command `.venv\Scripts\python.exe -m streamlit run app.py` |
| Port 8501 is busy | Streamlit uses the next free port; close old terminals to avoid confusion |
| Phone cannot open the link | See section 2. Test by typing the link into the phone's browser |
| Correct file shows TAMPERED | It was changed on the way (re-saved, "printed to PDF", sent as a compressed photo). Use the downloaded original |
| Forgot admin password | `.venv\Scripts\python.exe reset_password.py` |
| Start completely fresh | Stop the app, delete `data\docverify.db` and the files in `uploads` and `generated_qr` |

---

## 7. Security notes

- SHA-256 through Python's `hashlib`.
- Random 48-bit document IDs; duplicate files are rejected.
- Uploads checked by size (10 MB), extension, file signature and, at registration, a real parser.
- Stored files are renamed to the document ID; user filenames are never used as paths.
- All SQL values are parameterized. A database trigger blocks updates to registered records.
- Admin pages need a password (salted PBKDF2-SHA256) with a short lock after 5 wrong tries.
- User text is HTML-escaped; CSV export neutralises spreadsheet formulas.

This is a college project for a trusted local network. It uses plain HTTP, so do not publish it
on the internet or register real identity documents.
