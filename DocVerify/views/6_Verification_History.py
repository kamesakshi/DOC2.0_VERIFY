import pandas as pd
import streamlit as st

import config
import database
import ui

ui.require_admin()
ui.header("Verification History", "Every check is recorded, newest first")

left, right = st.columns([2, 1])
search = left.text_input("Search by document ID, name or file name").strip().lower()
status = right.selectbox("Result", ["All", config.AUTHENTIC, config.TAMPERED, config.NOT_REGISTERED])

rows = database.list_history()
if status != "All":
    rows = [r for r in rows if r["verification_status"] == status]
if search:
    rows = [r for r in rows if any(
        search in str(r[k] or "").lower()
        for k in ("shown_id", "document_name", "uploaded_filename"))]

columns = {"shown_id": "Document ID", "document_name": "Document name",
           "verification_timestamp": "Date and time", "verification_status": "Result",
           "uploaded_filename": "Uploaded file", "uploaded_hash": "Uploaded SHA-256"}
st.caption(f"{len(rows)} record(s)")
ui.table(rows, columns, "No verification records found.")

if rows:
    csv = pd.DataFrame(rows)[list(columns)].rename(columns=columns)
    # Stop spreadsheet programs from treating user text as a formula.
    csv = csv.map(lambda v: f"'{v}" if isinstance(v, str) and v[:1] in "=+-@" else v)
    st.download_button("Export as CSV", csv.to_csv(index=False), "verification_history.csv",
                       "text/csv", icon=":material/download:")
