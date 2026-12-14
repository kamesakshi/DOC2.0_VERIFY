#  DocVerify – QR-Based Document Authenticity & Integrity Verification System

<p align="center">
  <strong>Verify Documents. Protect Authenticity. Ensure Integrity.</strong>
</p>

<p align="center">
  A Python-based document verification system that uses QR codes and SHA-256 cryptographic hashing to help verify document authenticity and detect unauthorized modifications.
</p>

---

##  About the Project

**DocVerify** is a QR-based document authenticity and integrity verification system designed to improve trust in digital documents.

The system uses **SHA-256 cryptographic hashing** to generate unique digital fingerprints for documents and QR codes to simplify the verification process.

When a document is uploaded for verification, its hash can be compared with the previously stored hash to identify whether the document has been modified.

This project demonstrates the practical application of cryptography, document security, QR code technology, and database management.

##  Objectives

- Develop a secure document authenticity verification system.
- Generate unique SHA-256 hashes for uploaded documents.
- Generate QR codes to support document verification.
- Detect unauthorized document modifications through hash comparison.
- Maintain document-related verification records.
- Provide a simple interface for document management and verification.

##  Key Features

- **SHA-256 Hashing:** Generates cryptographic document fingerprints.
- **QR Code Generation:** Creates QR codes for document verification.
- **Document Verification:** Compares document hashes to identify changes.
- **Integrity Checking:** Helps identify modified or tampered documents.
- **Database Integration:** Stores relevant document and verification information.
- **Document Management:** Supports document-related operations through the application.
- **Security Mechanisms:** Incorporates security-focused functionality for document handling.

##  Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| SHA-256 | Cryptographic hashing |
| QR Code | Document verification |
| HTML / CSS | User interface components, where applicable |
| Database | Document and verification record management |
| Git & GitHub | Version control and project hosting |

##  How It Works

1. **Document Upload:** The user uploads a document to the system.
2. **Hash Generation:** The application generates a unique SHA-256 hash.
3. **QR Code Generation:** A QR code is generated to support document verification.
4. **Hash Storage:** The relevant hash and document information are stored.
5. **Verification:** The document can be submitted again for verification.
6. **Integrity Comparison:** The newly generated hash is compared against the stored hash.
7. **Verification Result:** The system indicates whether the document matches the previously stored integrity record.

##  Project Structure

```text
DocVerify/
│
├── app.py
├── auth.py
├── config.py
├── database.py
├── document_manager.py
├── hashing.py
├── qr_generator.py
├── security.py
├── ui.py
│
├── assets/
├── data/
├── docs/
├── generated_qr/
├── tests/
├── uploads/
├── views/
│
├── requirements.txt
├── requirements-dev.txt
├── README.md
├── .gitignore
└── run_windows.bat
```

##  Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/kamesakshi/DocVerify.git
```

### 2. Navigate to the Project Directory

```bash
cd DocVerify
cd DocVerify
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Virtual Environment

**Windows:**

```bash
.venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
python app.py
```

Follow the application's startup instructions to access the interface.

##  Security Considerations

- SHA-256 is used for document integrity checking.
- Sensitive configuration values should not be committed to GitHub.
- Uploaded documents should be handled securely.
- Verification should rely on trusted stored hash records.
- QR codes support verification workflows but do not independently guarantee document authenticity.

##  Project Information

| Detail | Information |
|---|---|
| Project Name | DocVerify |
| Project Type | Academic Group Project |
| Domain | Cybersecurity |
| Focus Area | Document Security and Integrity Verification |
| Primary Algorithm | SHA-256 |
| Repository Owner | [@kamesakshi](https://github.com/kamesakshi) |

##  Contributors

This project was developed as a collaborative academic group project.

Individual contributions and responsibilities should be acknowledged appropriately.

##  Future Enhancements

- Integration with cloud-based document storage.
- Digital signature verification.
- Enhanced access control and authentication.
- Audit logs for document verification activities.
- Improved verification dashboard.
- Additional document security mechanisms.
  ## 🧪 Sample Data & Testing

DocVerify can be demonstrated using fictional sample documents to showcase its document integrity verification workflow.

| Sample Document | Test Scenario | Expected Result |
|---|---|---|
| Sample_Certificate.pdf | Original document verification | Verified |
| Internship_Letter.pdf | Original document verification | Verified |
| Academic_Record.pdf | Modified document verification | Integrity Mismatch |
| Training_Certificate.pdf | Original document verification | Verified |

### Test Scenarios

1. **Valid Document:** Upload a registered document and verify its integrity.
2. **Modified Document:** Change the contents of a registered document and check whether its SHA-256 hash differs.
3. **QR Code Verification:** Generate and use a QR code to access the document verification workflow.
4. **Invalid Document:** Attempt to verify an unregistered document.

*Note: These are illustrative test scenarios. Actual results should be confirmed through the running application.*

##  Learning Outcomes

Through this project, we explored:

- Practical implementation of cryptographic hashing.
- Document integrity verification.
- QR code generation and processing.
- Database integration.
- Secure application development.
- Collaborative software development using Git and GitHub.

##  License

This project is intended for academic and educational purposes. Please contact the project contributors before reusing or redistributing the project.

---

<p align="center">
  <strong>DocVerify – Building Trust Through Document Integrity.</strong>
</p>
