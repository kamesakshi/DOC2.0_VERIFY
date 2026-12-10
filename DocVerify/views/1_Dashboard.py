import altair as alt
import pandas as pd
import streamlit as st

import config
import database
import demo_generator
import qr_generator
import ui

ui.require_admin()
ui.header("Security Dashboard", "Registrations and integrity checks at a glance")

stats = database.get_statistics()
cards = st.columns(4)
with cards[0]:
    ui.stat_card("Registered documents", stats["total_documents"], "Fingerprints on record")
with cards[1]:
    ui.stat_card("Verified documents", stats["verified_documents"], "Passed at least one check", "ok")
with cards[2]:
    ui.stat_card("Tampering detected", stats["tampered"], "Failed integrity checks", "bad")
with cards[3]:
    ui.stat_card("Not registered", stats["not_registered"], "Unknown ID or file", "warn")


def bar_chart(labels, values, colours):
    frame = pd.DataFrame({"label": labels, "count": values})
    colour = alt.Color("label:N", legend=None, scale=alt.Scale(domain=labels, range=colours))
    chart = alt.Chart(frame).mark_bar(cornerRadiusEnd=3, size=24).encode(
        y=alt.Y("label:N", sort=labels, title=None, axis=alt.Axis(labelLimit=200)),
        x=alt.X("count:Q", title="Count", axis=alt.Axis(tickMinStep=1, format="d")),
        color=colour, tooltip=["label", "count"],
    ).properties(height=200)
    st.altair_chart(chart, width="stretch")


left, right = st.columns(2)
with left:
    st.subheader("Verification statistics")
    if stats["authentic"] + stats["tampered"] + stats["not_registered"]:
        bar_chart([config.AUTHENTIC, config.TAMPERED, config.NOT_REGISTERED],
                  [stats["authentic"], stats["tampered"], stats["not_registered"]],
                  ["#1a8f47", "#c62828", "#c98a00"])
    else:
        st.info("No verifications yet. Try the Live Tampering Simulation.")
with right:
    st.subheader("Documents by category")
    if stats["total_documents"]:
        bar_chart(config.CATEGORIES, [stats["categories"].get(c, 0) for c in config.CATEGORIES],
                  ["#16437e"] * len(config.CATEGORIES))
    else:
        st.info("No documents registered.")

st.subheader("Recent registrations")
ui.table(database.list_documents(limit=5),
         {"document_id": "Document ID", "document_name": "Name", "category": "Category",
          "issuer": "Issuer", "registration_timestamp": "Registered"},
         "No documents registered yet.")

st.subheader("Recent verification activity")
ui.table(database.list_history(limit=8),
         {"verification_timestamp": "Time", "shown_id": "Document ID",
          "document_name": "Name", "uploaded_filename": "Uploaded file",
          "verification_status": "Result"},
         "No verification activity yet.")

with st.expander("QR link address (needed for phone scanning)"):
    st.write(f"QR codes currently point to **{ui.base_url()}**")
    st.caption("The phone and this computer must be on the same network. Leave the box empty "
               "to detect the address automatically.")
    new_url = st.text_input("Custom address", value=database.get_setting("base_url"),
                            placeholder=qr_generator.default_base_url(st.get_option("server.port")))
    if st.button("Save address"):
        if not new_url.strip():
            database.delete_setting("base_url")
            st.rerun()
        elif qr_generator.is_valid_base_url(new_url):
            database.set_setting("base_url", new_url.strip().rstrip("/"))
            st.rerun()
        else:
            st.error("The address must start with http:// or https://")

with st.expander("Demonstration data"):
    st.write("**Reset** removes the demonstration documents and their history, then loads three "
             "fresh samples. Documents you registered yourself are kept.")
    sure = st.checkbox("I understand that demonstration history will be deleted")
    if st.button("Reset demonstration data", disabled=not sure):
        demo_generator.reset_demo_data()
        st.session_state.pop("sim", None)
        st.session_state.pop("registered_id", None)
        st.rerun()
    st.caption(f"Sample originals and tampered copies are saved in: {config.SAMPLE_DIR}")
