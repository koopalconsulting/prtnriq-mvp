import streamlit as st

st.set_page_config(page_title="Sales Play Builder – Lesson")
st.title("Sales Play Builder — Lesson")

st.write("**Goal**: Package problem → solution → messaging → proof → CTA into a repeatable play, then enable and measure it.")

st.markdown("**You’ll need:** Prior Use Case/Accelerator details, ICP, triggers, discovery questions, proof points, and partner fit.")
st.divider()

# Step 1
st.header("Step 1 — Align and confirm ICP")
st.markdown("""
- GTM fit: how this play supports priorities  
- ICP details: industry, profile, tech stack, buyer/influencers  
- Buying triggers (3+)  
- Ecosystem fit (partners that strengthen the play)
""")

# Step 2
st.header("Step 2 — Prioritize target use case")
st.markdown("""
- Score candidates by persona fit, revenue potential, ease of execution  
- Select one to focus this play
""")

# Step 3
st.header("Step 3 — Architect the play")
st.markdown("""
- Play name  
- Business problem (1–2 sentences)  
- Proposed solution (mention accelerators)  
- Key messaging (1–2 line elevator pitch)  
- Value props (customer + partner)  
- Proof points (≥3 win stories/metrics)  
- CTA (what seller/partner does next)  
- Recommended partners
""")

# Step 4
st.header("Step 4 — Build discovery & objections kit")
st.markdown("""
- Triggers (≥3)  
- Discovery questions (≥5)  
- Objection counters (≥3), one-liner, outcome-oriented
""")

# Step 5
st.header("Step 5 — Enable and launch")
st.markdown("""
- Assets: internal deck, partner one-pager, email copy, FAQs  
- Internal enablement session scheduled  
- Partner enablement briefing scheduled  
- Launch timeline with owners/dates
""")

# Step 6
st.header("Step 6 — Measure & iterate")
st.markdown("""
- KPIs: pipeline created, win rate, partner influence, velocity, enablement completion  
- Review cadence: monthly/quarterly
""")

with st.expander("⚠️ Common Pitfalls"):
    st.write("""
- ICP too broad; triggers unclear  
- Messaging focused on tech, not outcomes  
- Objection counters too long/marketing-y  
- No owner/dates on milestones
""")

with st.expander("✅ What Good Looks Like"):
    st.write("""
- ≥3 triggers, ≥5 discovery questions, ≥3 proof points, ≥3 objection counters  
- Clear partner fit and CTA  
- Launch milestones owned and dated  
- KPIs defined and reviewed
""")

st.divider()
st.subheader("Optional Tools")

st.markdown("**Ad-hoc One-Pager Validator**")
st.write("""
- Headline = ICP + problem + outcome  
- 1–2 line value prop  
- 3 bullets (solution, proof, CTA)  
- Partner angle if co-sell relevant
""")

st.markdown("**Internal Enablement Mini-Check**")
st.write("""
- Sales deck, partner one-pager, email copy, FAQs ready  
- Internal & partner enablement scheduled  
- Launch timeline with owners  
- KPI fields defined and tracked
""")

st.divider()
st.page_link("pages/22_SalesPlay_Template.py", label="Go to Template →", icon="➡️")
