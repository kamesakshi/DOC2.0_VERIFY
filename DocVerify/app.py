"""DocVerify - start the application with:  streamlit run app.py"""
import streamlit as st

import config
import database
import demo_generator
import ui

st.set_page_config(
    page_title="DocVerify | Document Security",
    page_icon="🔏",
    layout="wide",
    initial_sidebar_state="expanded")

st.markdown("""
<style>

/* Main application background */
.stApp {
    background-color: #f5f7fb;
}

/* Remove narrow centered container */
.block-container {
    max-width: 100% !important;
    width: 100% !important;
    padding: 1.5rem 2.5rem 2rem 2.5rem !important;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background-color: #0b1f3a;
    min-width: 260px;
}

[data-testid="stSidebar"] * {
    color: #ffffff;
}

/* Main headings */
h1, h2, h3 {
    color: #102a43;
    font-weight: 700;
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: #ffffff;
    padding: 22px;
    border-radius: 12px;
    border: 1px solid #e5eaf2;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

/* Buttons */
.stButton > button {
    border-radius: 8px;
    font-weight: 600;
    min-height: 40px;
}

/* Input fields */
.stTextInput input,
.stSelectbox div[data-baseweb="select"],
.stTextArea textarea {
    border-radius: 8px;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background-color: #ffffff;
    border-radius: 10px;
}

/* Dataframes and tables */
[data-testid="stDataFrame"] {
    border-radius: 10px;
}

/* Horizontal separators */
hr {
    border-color: #e5eaf2;
}

/* Responsive padding */
@media (max-width: 768px) {
    .block-container {
        padding: 1rem !important;
    }
}

</style>
""", unsafe_allow_html=True)


@st.cache_resource
def start_up() -> bool:
    """Runs once when the server starts: create tables and first-run sample data."""
    database.init_db()
    if not database.get_setting("demo_loaded"):
        demo_generator.load_demo_data()
        database.set_setting("demo_loaded", "yes")
    return True


start_up()
ui.apply_style()
st.logo(str(config.APP_DIR / "assets" / "logo.svg"), size="large")

navigation = st.navigation([
    st.Page("views/1_Dashboard.py", title="Dashboard", icon=":material/dashboard:", default=True),
    st.Page("views/2_Register_Document.py", title="Register Document", icon=":material/note_add:", url_path="register"),
    st.Page("views/3_Verify_Document.py", title="Verify Document", icon=":material/verified_user:", url_path="verify"),
    st.Page("views/4_Live_Tampering_Simulation.py", title="Live Tampering Simulation", icon=":material/science:", url_path="simulation"),
    st.Page("views/5_Document_Management.py", title="Document Management", icon=":material/folder_managed:", url_path="documents"),
    st.Page("views/6_Verification_History.py", title="Verification History", icon=":material/history:", url_path="history"),
    st.Page("views/7_About_Project.py", title="About Project", icon=":material/info:", url_path="about"),
])

if st.session_state.get("is_admin"):
    with st.sidebar:
        st.caption("Signed in as administrator")
        if st.button("Sign out", icon=":material/logout:"):
            st.session_state.clear()
            st.rerun()

navigation.run()
