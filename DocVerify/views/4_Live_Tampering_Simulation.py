"""Guided classroom demonstration using real files, hashes and database records."""
import secrets

import streamlit as st

import config
import database
import demo_generator
import document_manager
import hashing
import security
import ui
import verification

ui.require_admin()
ui.header("Live Tampering Simulation", "Register, verify, tamper, and watch the check fail")

sim = st.session_state.get("sim")
document = database.get_document(sim["doc_id"]) if sim else None

# ---- Step 1: create and register ----
ui.step(1, "Create and register an original sample PDF")
kind = st.selectbox("Sample document", list(demo_generator.TEMPLATES),
                    format_func=lambda k: demo_generator.TEMPLATES[k]["name"])
label = "Start again with a new sample" if document else "Create and register sample"
if st.button(label, type="primary"):
    serial = "LIVE-" + secrets.token_hex(3).upper()  # makes every run a new file
    data = demo_generator.build_sample_pdf(kind, serial)
    template = demo_generator.TEMPLATES[kind]
    new_doc = document_manager.register_document(
        f"{template['name']} {serial} (DEMO)", template["category"], demo_generator.ISSUER,
        f"{kind}_{serial}.pdf", data, is_demo=True)
    st.session_state["sim"] = {"doc_id": new_doc["document_id"], "kind": kind}
    st.rerun()

if not document:
    st.info("Press the button to begin.")
    st.stop()

original, intact = document_manager.read_stored_file(document)
if not intact:
    st.error("The stored sample is missing or changed. Start again with a new sample.")
    st.stop()

# ---- Step 2: hash, QR, download ----
ui.step(2, "Fingerprint, QR code and original file")
st.success(f"Registered as {document['document_id']}")
st.markdown("**SHA-256 hash of the original**")
st.code(document["sha256_hash"], language=None)
ui.qr_panel(document, "sim")
st.download_button("Download ORIGINAL document", original, document["original_filename"],
                   "application/pdf", icon=":material/download:")


def run_check(slot: str, data: bytes, filename: str) -> None:
    try:
        sim[slot] = verification.verify(document["document_id"], data, filename)
    except security.ValidationError as error:
        sim.pop(slot, None)
        st.error(str(error))


def check_controls(slot: str, shortcut: str, data: bytes | None, filename: str) -> None:
    upload = st.file_uploader("Upload the file", type=config.ALLOWED_EXTENSIONS, key=f"{slot}_{document['document_id']}")
    left, right = st.columns(2)
    if left.button("Verify uploaded file", key=f"{slot}_up", disabled=upload is None, type="primary"):
        run_check(slot, upload.getvalue(), upload.name)
    if right.button(shortcut, key=f"{slot}_quick", disabled=data is None):
        run_check(slot, data, filename)
    if slot in sim:
        ui.status_banner(sim[slot].status)
        ui.hash_compare(document["sha256_hash"], sim[slot].uploaded_hash)


# ---- Step 3: verify the original ----
ui.step(3, "Verify the original (expected: AUTHENTIC)")
check_controls("original_check", "Quick check with the stored original",
               original, document["original_filename"])

# ---- Step 4: tamper ----
ui.step(4, "Create a modified copy")
mode = st.radio("Type of tampering", list(demo_generator.MODIFICATIONS),
                format_func=demo_generator.MODIFICATIONS.get)
extra = st.text_input("Text to add", "Awarded with Distinction", max_chars=80) if mode == "text" else ""
if st.button("Generate modified copy", icon=":material/edit_document:"):
    sim["forged"] = demo_generator.modify_pdf(original, mode, sim["kind"], extra)
    sim["forged_name"] = f"MODIFIED_{document['original_filename']}"
    sim.pop("tampered_check", None)

forged = sim.get("forged")
if forged:
    left, right = st.columns(2)
    with left:
        ui.pdf_preview(original, "Original")
    with right:
        ui.pdf_preview(forged, "Modified copy")
    st.download_button("Download MODIFIED document", forged, sim["forged_name"],
                       "application/pdf", icon=":material/download:")
else:
    st.caption("You can also edit the downloaded original in any PDF editor and upload it in step 5.")

# ---- Step 5: verify the modified copy ----
ui.step(5, "Verify the modified file (expected: TAMPERED)")
check_controls("tampered_check", "Quick check with the modified copy",
               forged, sim.get("forged_name", ""))

result = sim.get("tampered_check")
if result and result.status == config.TAMPERED:
    different = hashing.count_different_characters(document["sha256_hash"], result.uploaded_hash)
    st.markdown("#### Why verification failed")
    st.write(f"The registered fingerprint and the new fingerprint differ in **{different} of 64** "
             "characters. DocVerify recalculates SHA-256 from every byte of the uploaded file. "
             "Any change, however small, produces an unrelated hash, so the two no longer match.")
    # Explain using the file that was really checked, if we have it.
    if forged and hashing.sha256_bytes(forged) == result.uploaded_hash:
        facts = demo_generator.describe_changes(original, forged)
        ui.details([
            ("Original size", f"{facts['original_size']:,} bytes"),
            ("Modified size", f"{facts['modified_size']:,} bytes"),
            ("First differing byte", f"position {facts['first_difference']:,}"),
            ("Text added", ", ".join(facts["added_text"]) or "None (visible text is unchanged)"),
            ("Text removed", ", ".join(facts["removed_text"]) or "None"),
        ])

if "original_check" in sim and result:
    st.markdown("#### Side-by-side result")
    left, right = st.columns(2)
    with left:
        st.markdown("**Original file**")
        ui.status_banner(sim["original_check"].status)
    with right:
        st.markdown("**Modified file**")
        ui.status_banner(result.status)
