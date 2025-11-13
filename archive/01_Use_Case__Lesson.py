import streamlit as st

st.set_page_config(page_title="Use Case Development – Lesson")
st.title("Use Case Development — Lesson")

st.write("**Goal**: Define a repeatable, AE-recognizable business use case with a measurable outcome and clear ICP fit.")

# Step 1
st.header("Step 1 — Pin down the ICP")
st.markdown("""
- Industry/segment  
- Typical company profile (size, stage, geo)  
- Buyer and influencer personas  
- Current tech stack realities  
- Buying triggers (events that create urgency)  

**Tip:** Name 3–5 lookalike accounts you could target tomorrow.
""")

# Step 2
st.header("Step 2 — State the problem in business terms")
st.markdown("""
A strong use case **names a business problem** in the buyer’s words.  

**Weak:** "We integrate System X with Y."  
**Strong:** "Claims teams are losing millions to undetected fraud because data is siloed and reviews are manual."
""")

# Step 3
st.header("Step 3 — Specify the measurable outcome")
st.markdown("""
Every use case needs a **measurable result** (% lift, hours saved, revenue protected).  

Examples:  
- "Reduce claim cycle time by 30–40%"  
- "Cut manual ticket triage by 50%"  
- "Protect $5–10M in revenue at risk"
""")

# Step 4
st.header("Step 4 — Draft the AE one-liner")
st.info("“When [trigger/pain] shows up for [ICP], run [use case name] to drive [measurable outcome].”")

# Step 5
st.header("Step 5 — Add proof and triggers")
st.markdown("""
- **Triggers:** migrations, new regulations, backlog spikes, platform changes.  
- **Proof:** win stories, logos, before/after metrics, references.
""")

# Pitfalls
with st.expander("⚠️ Common Pitfalls"):
    st.write("""
    - Too technical, no business pain  
    - One-off anecdote (not repeatable)  
    - No number in the outcome  
    - Vague ICP ("any enterprise")  
    """)

# Good looks
with st.expander("✅ What Good Looks Like"):
    st.write("""
    - Clear ICP and repeatability  
    - Outcome has a number and ties to revenue/risk/time  
    - AE one-liner that’s repeatable  
    - At least one proof element  
    """)

# Optional tools
st.divider()
st.subheader("Optional Tools")
st.markdown("**Ad-hoc One-Pager Validator**")
st.write("""
- Headline = one-liner + ICP  
- Problem → Solution → Outcome (with a number)  
- 3 bullets on solution, 1 win story, clear CTA  
""")

st.markdown("**Internal Enablement Mini-Check**")
st.write("""
- One-liner saved  
- 3–5 lookalike accounts listed  
- At least one proof point captured  
- Draft one-pager started  
""")

st.divider()
st.page_link("pages/02_UseCase_Template.py", label="Go to Template →", icon="➡️")
