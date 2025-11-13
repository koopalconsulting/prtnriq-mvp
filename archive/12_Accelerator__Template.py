import streamlit as st

st.set_page_config(page_title="Accelerator Packaging – Template")
st.title("Accelerator Packaging — Template")

st.write("Capture your accelerator details in a structured format. You’ll validate it in the next step.")

with st.form("accelerator_form"):
    name = st.text_input("Accelerator Name (outcome-oriented)")
    format_ = st.selectbox("Format", ["Workshop", "POV", "Quickstart", "Implementation", "Hybrid"])
    timeline = st.number_input("Timeline (weeks)", min_value=1, max_value=52, value=8)
    deliverables = st.text_area("Core Deliverables (3–6 bullets)")
    outcome = st.text_area("Expected Outcome (with measurable number)")
    differentiators = st.text_area("Differentiators (why us vs others)")
    assumptions = st.text_area("Dependencies / Assumptions / Exclusions")
    pricing = st.text_input("Pricing Range (e.g., $95K–$140K, Base vs Premium tiers)")
    submitted = st.form_submit_button("Save")

if submitted:
    st.session_state["accelerator_draft"] = {
        "name": name,
        "format": format_,
        "timeline": timeline,
        "deliverables": deliverables,
        "outcome": outcome,
        "differentiators": differentiators,
        "assumptions": assumptions,
        "pricing": pricing,
    }
    st.success("Saved.")
    st.page_link("pages/13_Accelerator_Validate.py", label="Validate & Submit →", icon="✅")
