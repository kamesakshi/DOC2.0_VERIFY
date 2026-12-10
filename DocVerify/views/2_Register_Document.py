import streamlit as st

import config
import database
import document_manager
import security
import ui

ui.require_admin()
ui.header("Register Document", "Record a file's SHA-256 fingerprint and issue its QR code")

with st.form("register"):
    upload = st.file_uploader(f"Document (PDF, PNG or JPG, up to {config.MAX_FILE_MB} MB)",
                              type=config.ALLOWED_EXTENSIONS)
    left, right = st.columns(2)
    name = left.text_input("Document name", max_chars=120)
    category = right.selectbox("Category", config.CATEGORIES)
    issuer = st.text_input("Issuer or organisation", max_chars=120)
    submitted = st.form_submit_button("Register document", type="primary")

if submitted:
    st.session_state.pop("registered_id", None)
    if upload is None:
        st.error("Choose a file to register.")
    else:
        try:
            doc = document_manager.register_document(
                name, category, issuer, upload.name, upload.getvalue())
            st.session_state["registered_id"] = doc["document_id"]
        except document_manager.DuplicateDocumentError as error:
            st.warning(f"Duplicate registration blocked. {error}")
            ui.document_details(error.existing)
        except security.ValidationError as error:
            st.error(str(error))

doc = database.get_document(st.session_state.get("registered_id", ""))
if doc:
    st.success(f"Registered successfully. Document ID: {doc['document_id']}")
    ui.document_details(doc)
    st.markdown("**SHA-256 hash of the original file**")
    st.code(doc["sha256_hash"], language=None)
    ui.qr_panel(doc, "register")
