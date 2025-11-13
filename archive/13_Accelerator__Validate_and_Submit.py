import streamlit as st

st.set_page_config(page_title="Accelerator Packaging – Validate")
st.title("Accelerator Packaging — Validate")

draft = st.session_state.get("accelerator_draft")
if not draft:
    st.warning("No draft found. Please complete the Template first.")
    st.page_link("pages/12_Accelerator__Template.py", label="← Back to Template")
    st.stop()

st.subheader("Your Draft")
st.json(draft)

# --- Validation checks ---
issues = []

# timeline check
if not (6 <= int(draft.get("timeline", 0)) <= 12):
    issues.append("Timeline should be between 6–12 weeks.")

# deliverables check
deliverable_count = len([line for line in (draft.get("deliverables") or "").splitlines() if line.strip()])
if deliverable_count < 3:
    issues.append("List at least 3 deliverables.")

# outcome check
outcome = draft.get("outcome","")
if "%" not in outcome and not any(ch.isdigit() for ch in outcome):
    issues.append("Expected outcome should include a measurable result (% or number).")

# pricing check
if not draft.get("pricing"):
    issues.append("Add a pricing range (and tiers if applicable).")

# differentiators check
if not draft.get("differentiators"):
    issues.append("Include differentiators (why us vs others).")

if issues:
    st.error("⚠️ Issues found:")
    for i in issues:
        st.write(f"- {i}")
    st.info("Fix your draft in the Template page, then re-validate.")
else:
    st.success("✅ This accelerator is validated and ready!")
    st.page_link("pages/21_SalesPlay_Lesson.py", label="Next: Sales Play Builder →", icon="➡️")
