import streamlit as st

st.set_page_config(page_title="Sales Play Builder – Validate")
st.title("Sales Play Builder — Validate")

draft = st.session_state.get("sales_play_draft")
if not draft:
    st.warning("No draft found. Please complete the Template first.")
    st.page_link("pages/22_SalesPlay_Template.py", label="← Back to Template")
    st.stop()

st.subheader("Your Draft")
st.json(draft)

# --- Validation checks ---
issues = []

# triggers
if len(draft.get("triggers", [])) < 3:
    issues.append("Add at least 3 triggers.")
# discovery
if len(draft.get("discovery", [])) < 5:
    issues.append("Add at least 5 discovery questions.")
# objections
if len(draft.get("objections", [])) < 3:
    issues.append("Add at least 3 objection counters.")
# proof points
if len((draft.get("proof_points") or "").splitlines()) < 3:
    issues.append("List at least 3 proof points (logos, metrics, or stories).")
# CTA
if not draft.get("cta"):
    issues.append("Add a clear call-to-action (e.g., workshop, POV, assessment).")

if issues:
    st.error("⚠️ Issues found:")
    for i in issues:
        st.write(f"- {i}")
    st.info("Fix your draft in the Template page, then re-validate.")
else:
    st.success("✅ This sales play is validated and ready!")
    st.write("You’ve completed the Grow path modules. Next steps could include:")
    st.write("- Validate your one-pagers with the ad-hoc validator")
    st.write("- Run an internal enablement checklist")
    st.write("- Move into Scale path once we unlock it")
    st.page_link("app.py", label="← Back to Hub", icon="🏠")
