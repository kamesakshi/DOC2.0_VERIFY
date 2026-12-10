import streamlit as st

import database
import document_manager
import ui

ui.require_admin()
ui.header("Document Management", "Search and inspect registered documents (records are read-only)")

search = st.text_input("Search by document ID or name")
documents = database.list_documents(search)
ui.table(documents,
         {"document_id": "Document ID", "document_name": "Name", "category": "Category",
          "issuer": "Issuer", "registration_timestamp": "Registered"},
         "No documents match your search.")
if not documents:
    st.stop()

by_id = {d["document_id"]: d for d in documents}
chosen = st.selectbox("Open a document", list(by_id),
                      format_func=lambda i: f"{i}  |  {by_id[i]['document_name']}")
doc = by_id[chosen]

st.subheader("Registration information")
ui.document_details(doc)
st.markdown("**Registered SHA-256 hash**")
st.code(doc["sha256_hash"], language=None)

data, intact = document_manager.read_stored_file(doc)
if data is None:
    st.error("The stored file is missing from the uploads folder.")
elif not intact:
    st.error("Warning: the stored copy no longer matches its registered hash. "
             "It was changed outside the application, so download is disabled.")
else:
    st.success("Stored copy checked: it matches the registered hash.")
    mime = {"pdf": "application/pdf", "png": "image/png", "jpg": "image/jpeg"}
    st.download_button("Download original registered file", data, doc["original_filename"],
                       mime[doc["stored_filename"].rsplit(".", 1)[1]],
                       icon=":material/download:")

st.subheader("QR code")
ui.qr_panel(doc, "manage")
