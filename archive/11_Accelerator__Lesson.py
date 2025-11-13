import streamlit as st

st.set_page_config(page_title="Accelerator Packaging – Lesson")
st.title("Accelerator Packaging — Lesson")

st.write("**Goal**: Turn a strong use case into a fixed-scope, fixed-timeline offer that sellers and AEs can confidently pitch.")

st.markdown("**You’ll need:** Your chosen use case, delivery steps/roles, and pricing guardrails.")
st.divider()

# Step 1
st.header("Step 1 — Define the offer")
st.markdown("""
- **Name** (clear + outcome-oriented)  
- **Format**: Workshop, POV, Quickstart, Implementation, Hybrid  
- **Timeline**: 6–12 weeks typical  
- **Core deliverables** (3–6 bullets)  
- **Expected outcome** (with a number)  
- **Differentiators** (why us vs alternatives)
""")
st.info("Tip: Anchor the outcome to your strongest use case.")

# Step 2
st.header("Step 2 — Engineer the value & pricing")
st.markdown("""
- Estimate effort (roles, hours, tools)  
- Define assumptions/exclusions (what’s in/out)  
- Set a pricing range and target margin  
- Consider Base vs Premium tiers
""")

# Step 3
st.header("Step 3 — Map the delivery path")
st.markdown("""
- Week-by-week milestones (checkpoints, handoffs)  
- Risks/dependencies and how to mitigate them  
- Success criteria per milestone
""")

# Step 4
st.header("Step 4 — Prepare field assets")
st.markdown("""
- Sales one-pager (offer at a glance)  
- Internal deck (problem → approach → deliverables → outcome → differentiators)  
- Partner slide/template if co-sell  
- Talk track + objection counters  
- FAQ and pricing summary
""")

# Step 5
st.header("Step 5 — Plan the launch")
st.markdown("""
- Internal enablement session: date, owner  
- Partner briefing: date, owner  
- Campaign kickoff: date, owner  
- First win target and 30/60/90 reviews
""")

with st.expander("⚠️ Common Pitfalls"):
    st.write("""
- Scope creep disguised as flexibility  
- No outcome number or vague deliverables  
- Pricing not tied to value/effort  
- No internal enablement before launch
""")

with st.expander("✅ What Good Looks Like"):
    st.write("""
- 6–12 week timeline; 3–6 clear deliverables  
- Outcome ties to the use case’s business metric  
- Assumptions/exclusions stated; roles clear  
- Pricing/margin realistic; tiers defined if needed  
- Field assets complete and launch scheduled
""")

st.divider()
st.subheader("Optional Tools")

st.markdown("**Ad-hoc One-Pager Validator**")
st.write("""
- Headline = ICP + outcome  
- Format/timeline visible (“8-week POV”)  
- 3–5 deliverables listed  
- Differentiators included  
- CTA + price range (if appropriate)
""")

st.markdown("**Internal Enablement Mini-Check**")
st.write("""
- Sales one-pager, internal deck, partner slide, talk track, FAQ, pricing summary  
- AE training and partner briefing scheduled/completed  
- Launch milestones owned + dated
""")

st.divider()
st.page_link("pages/12_Accelerator__Template.py", label="Go to Template →", icon="➡️")
