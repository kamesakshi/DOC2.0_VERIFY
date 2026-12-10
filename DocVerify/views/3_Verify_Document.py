"""Public page: this is what a QR code opens. No sign in is needed."""
import streamlit as st

import config
import database
import hashing
import security
import ui
import verification

ui.header("Verify Document", "Check whether a file is identical to the one that was registered")

linked_id = verification.normalise_id(st.query_params.get("doc_id", ""))
if linked_id and st.session_state.get("linked_id") != linked_id:
    st.session_state["linked_id"] = linked_id
    st.session_state["verify_id"] = linked_id

typed = st.text_input("Document ID", key="verify_id", placeholder="DV-XXXXXXXXXXXX")
document_id = verification.normalise_id(typed)

if document_id:
    record = database.get_document(document_id)
    if record:
        st.info("Registration found. Opening this page does not verify a file yet: "
                "upload the file below to compare it.")
        ui.document_details(record)
    else:
        ui.status_banner(config.NOT_REGISTERED, f"Document ID {document_id} does not exist.")

upload = st.file_uploader("File to check (PDF, PNG or JPG)", type=config.ALLOWED_EXTENSIONS)
st.caption("No Document ID? Upload the file alone to search for an identical registration.")

data = upload.getvalue() if upload else None
# A result is shown only while the inputs that produced it are still on screen.
signature = (document_id, upload.name if upload else None,
             hashing.sha256_bytes(data) if data else None)

if st.button("Verify document", type="primary", icon=":material/verified_user:"):
    try:
        result = verification.verify(document_id, data, upload.name if upload else None)
        st.session_state["verify_result"] = (signature, result)
    except security.ValidationError as error:
        st.session_state.pop("verify_result", None)
        st.error(str(error))

saved = st.session_state.get("verify_result")
if saved and saved[0] == signature:
    result = saved[1]
    st.divider()
    message = ""
    if result.status == config.NOT_REGISTERED:
        message = (f"Document ID {result.requested_id} does not exist." if result.requested_id
                   else "No registered file is identical to this one. Without a Document ID, "
                        "a modified file and a never-registered file cannot be told apart.")
    ui.status_banner(result.status, message)

    if result.document or result.uploaded_hash:
        ui.hash_compare(result.document["sha256_hash"] if result.document else None,
                        result.uploaded_hash)

    if result.status == config.TAMPERED:
        different = hashing.count_different_characters(
            result.document["sha256_hash"], result.uploaded_hash)
        st.error(f"Why it failed: {different} of the 64 hash characters differ. SHA-256 changes "
                 "completely when even one byte changes, so this file is not the registered one. "
                 "It may have been edited, re-saved or compressed, or it is a different document.")

    ui.details([("Verified on", result.timestamp),
                ("Uploaded file", result.uploaded_filename or "No file uploaded")])
    if result.document:
        st.markdown("**Registration details**")
        ui.document_details(result.document)

st.caption("DocVerify checks file integrity. It does not prove the issuer's legal identity or "
           "that the document was genuine before registration.")
