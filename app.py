import streamlit as st
import json
from pathlib import Path

st.set_page_config(page_title="prtnrIQ MVP", page_icon="🧭", layout="wide")

DATA_DIR = Path(".data")
DATA_DIR.mkdir(exist_ok=True)
DB_FILE = DATA_DIR / "db.json"

DEFAULT_DB = {
    "users": {
        "ava@dataflowsolutions.com": {
            "password": "123",
            "name": "Ava",
            "path": "Grow",
            "modules": {
                "Use Case Definition": {"status": "not started"},
                "Accelerator Basics": {"status": "not started"},
                "Sales Play Draft": {"status": "not started"},
            },
            "submissions": [],
            "score_history": []
        }
    }
}

def load_db():
    if DB_FILE.exists():
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    else:
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_DB, f, indent=2)
        return DEFAULT_DB

def save_db(db):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2)

db = load_db()

if "user" not in st.session_state:
    st.session_state.user = None

st.title("prtnrIQ – Partner Readiness MVP")

if st.session_state.user is None:
    st.subheader("Sign in")
    with st.form("login_form"):
        email = st.text_input("Email", value="ava@dataflowsolutions.com")
        password = st.text_input("Password", type="password", value="123")
        submitted = st.form_submit_button("Sign in")
    if submitted:
        email_key = email.strip().lower()
        user = db["users"].get(email_key)
        if user and user["password"] == password:
            st.session_state.user = email_key
            st.success(f"Welcome back, {user.get('name','Partner')}!")
            st.rerun()
        else:
            st.error("Invalid credentials.")
else:
    user = db["users"][st.session_state.user]
    st.sidebar.success(f"Logged in as {user.get('name','Partner')}")
    st.sidebar.page_link("app.py", label="🏠 Home")
    st.sidebar.page_link("pages/1_Grow_Path.py", label="📈 Grow Path")
    st.sidebar.page_link("pages/2_Use_Case_Agent.py", label="🧩 Use Case Agent")
    st.sidebar.page_link("pages/3_Upload_Assets.py", label="📤 Upload Assets")
    st.sidebar.page_link("pages/4_Validation.py", label="✅ Validation")
    st.sidebar.page_link("pages/5_Progress.py", label="🗺️ Progress & Gaps")
    if st.sidebar.button("Sign out"):
        st.session_state.user = None
        st.rerun()

    st.markdown("**Welcome to the Grow Path.** This MVP demonstrates the flow.")
