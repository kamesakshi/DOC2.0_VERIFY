"""Shared user interface pieces. All user supplied text is HTML-escaped here."""
import html
import io

import pandas as pd
import pypdfium2 as pdfium
import streamlit as st

import auth
import config
import document_manager
import qr_generator

STATUS_STYLE = {
    config.AUTHENTIC: ("ok", "✔", "The uploaded file is byte-for-byte identical to the registered file."),
    config.TAMPERED: ("bad", "✖", "The uploaded file does NOT match the file registered under this ID."),
    config.NOT_REGISTERED: ("warn", "?", "No matching registration was found in DocVerify."),
}


def esc(value) -> str:
    return html.escape(str(value))


def apply_style() -> None:
    css = config.STYLE_PATH.read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def header(title: str, subtitle: str) -> None:
    st.markdown(f'<div class="dv-header"><h1>{esc(title)}</h1><p>{esc(subtitle)}</p></div>',
                unsafe_allow_html=True)


def step(number: int, title: str) -> None:
    st.markdown(f'<div class="dv-step"><span>{number}</span>{esc(title)}</div>',
                unsafe_allow_html=True)


def stat_card(label: str, value, note: str, tone: str = "info") -> None:
    st.markdown(f'<div class="dv-card {tone}"><div class="label">{esc(label)}</div>'
                f'<div class="value">{esc(value)}</div><div class="note">{esc(note)}</div></div>',
                unsafe_allow_html=True)


def status_banner(status: str, message: str = "") -> None:
    tone, icon, default = STATUS_STYLE[status]
    st.markdown(f'<div class="dv-banner {tone}"><div class="icon">{icon}</div><div>'
                f'<div class="status">{esc(status)}</div><div>{esc(message or default)}</div>'
                f'</div></div>', unsafe_allow_html=True)


def details(rows: list[tuple[str, object]]) -> None:
    body = "".join(f"<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>" for k, v in rows)
    st.markdown(f'<table class="dv-details">{body}</table>', unsafe_allow_html=True)


def document_details(doc: dict) -> None:
    details([
        ("Document ID", doc["document_id"]),
        ("Document name", doc["document_name"]),
        ("Category", doc["category"]),
        ("Issuer / organisation", doc["issuer"]),
        ("Original file name", doc["original_filename"]),
        ("File size", f"{doc['file_size']:,} bytes"),
        ("Registered on", doc["registration_timestamp"]),
    ])


def hash_compare(original: str | None, uploaded: str | None) -> None:
    """Side-by-side hashes. Characters that differ are highlighted in red."""
    left, right = st.columns(2)

    def render(column, label, value, other):
        if not value:
            text = '<span class="muted">Not available</span>'
        elif other:
            text = "".join(
                f'<span class="{"same" if a == b else "diff"}">{a}</span>'
                for a, b in zip(value, other))
        else:
            text = esc(value)
        column.markdown(f'<div class="dv-hash"><div class="label">{esc(label)}</div>'
                        f'<code>{text}</code></div>', unsafe_allow_html=True)

    render(left, "Original SHA-256 (registered)", original, uploaded)
    render(right, "Uploaded file SHA-256", uploaded, original)


def base_url() -> str:
    return qr_generator.get_base_url(st.get_option("server.port"))


def qr_panel(doc: dict, key: str) -> None:
    """QR code, verification link and the two download buttons."""
    png, url = qr_generator.create_qr(doc["document_id"], base_url())
    left, right = st.columns([1, 2])
    left.image(png, width=220)
    with right:
        st.markdown("**Verification link inside this QR code**")
        st.code(url, language=None)
        st.link_button("Open verification page", url, icon=":material/open_in_new:")
        st.download_button("Download QR code (PNG)", png, f"{doc['document_id']}_qr.png",
                           "image/png", key=f"qr_{key}", icon=":material/qr_code_2:")
        st.download_button("Download registration receipt (PDF)",
                           document_manager.build_receipt(doc, url, png),
                           f"{doc['document_id']}_receipt.pdf", "application/pdf",
                           key=f"receipt_{key}", icon=":material/receipt_long:")
    if "//127." in url or "//localhost" in url:
        st.warning("This link points to this computer only, so a phone cannot open it. "
                   "Connect to Wi-Fi, or set the address on the Dashboard.")


def pdf_preview(data: bytes, caption: str) -> None:
    """Show the first page of a PDF as a picture."""
    pdf = pdfium.PdfDocument(data)
    try:
        image = pdf[0].render(scale=1.4).to_pil()
    finally:
        pdf.close()
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    st.image(buffer.getvalue(), caption=caption, width="stretch")


def table(rows: list[dict], columns: dict[str, str], empty: str) -> None:
    """Interactive table with chosen columns. Status cells are coloured."""
    if not rows:
        st.info(empty)
        return
    frame = pd.DataFrame(rows)[list(columns)].rename(columns=columns).fillna("-")
    if "Result" in frame:
        colours = {config.AUTHENTIC: "background-color:#e3f6ea;color:#12662f;font-weight:600",
                   config.TAMPERED: "background-color:#fde8e8;color:#a11515;font-weight:600",
                   config.NOT_REGISTERED: "background-color:#fff3d6;color:#7a5200;font-weight:600"}
        frame = frame.style.map(lambda v: colours.get(v, ""), subset=["Result"])
    st.dataframe(frame, hide_index=True, width="stretch")


def require_admin() -> None:
    """Stop the page unless the administrator has signed in."""
    if st.session_state.get("is_admin"):
        return

    header("Administrator sign in", "This area manages registered documents.")
    column, _ = st.columns([1, 1])
    with column:
        if not auth.is_password_set():
            # The first password can only be created on the computer running the app.
            visitor = st.context.ip_address
            if visitor not in (None, qr_generator.get_lan_ip()):
                st.error("Create the administrator password on the computer running DocVerify.")
                st.stop()
            with st.form("create_password"):
                st.write("First run: create the administrator password.")
                first = st.text_input("New password (8+ characters)", type="password")
                second = st.text_input("Repeat password", type="password")
                if st.form_submit_button("Create password", type="primary"):
                    if first != second:
                        st.error("The passwords do not match.")
                    else:
                        try:
                            auth.set_password(first)
                            st.session_state["is_admin"] = True
                            st.rerun()
                        except ValueError as error:
                            st.error(str(error))
        else:
            with st.form("sign_in"):
                password = st.text_input("Password", type="password")
                if st.form_submit_button("Sign in", type="primary"):
                    try:
                        if auth.check_password(password):
                            st.session_state["is_admin"] = True
                            st.rerun()
                        st.error("Wrong password.")
                    except ValueError as error:
                        st.error(str(error))
        st.caption("Anyone can use Verify Document without signing in.")
    st.stop()
