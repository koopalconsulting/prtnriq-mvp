# Home.py — Slack-style onboarding (no emojis), faint blue cards, CTA as styled link
import streamlit as st

st.set_page_config(page_title="Home • prtnrIQ", page_icon="🏠", layout="wide")

# ---------------- GLOBAL STYLES ----------------
st.markdown("""
<style>
:root{
  --ink:#0B1220;
  --muted:#667085;
  --line:#D4D6DB;
  --card:#e8f6fa;         /* faint blue cards */
  --brand:#0B5FFF;
  --brand-dark:#0A3ECC;
}
.block-container {max-width: 1200px; padding-top: 3rem; padding-bottom: 4rem;}
h1,h2,h3,h4,h5{ color:var(--ink); letter-spacing:-0.01em }
p{ color:var(--muted); }

/* Cards */
.card{
  border:1px solid var(--line); border-radius:14px;
  background:var(--card); padding:20px 22px;
}
.step-card{
  border:1px solid var(--line); border-radius:14px;
  background:var(--card); padding:22px 24px; min-height:180px;
}
.quick-card{
  border:1px solid var(--line); border-radius:12px;
  background:var(--card); padding:14px 16px; height:86px;
}

/* Number circle */
.circle{
  display:inline-flex; align-items:center; justify-content:center;
  width:30px; height:30px; border-radius:50%;
  border:1px solid var(--line); background:#fff; font-weight:600; color:var(--ink);
  margin-right:10px;
}

/* Make the Readiness page link look like a primary button */
a[href="pages/01_Readiness.py"]{
  display:inline-block;
  background: var(--brand);
  color:#FFFFFF !important;
  border:1px solid var(--brand-dark);
  border-radius:12px;
  padding:12px 18px;
  font-weight:600;
  text-decoration:none !important;
}
a[href="pages/01_Readiness.py"]:hover{ background: var(--brand-dark); }

/* Regular links */
a, .stMarkdown a{ color: var(--brand-dark); text-decoration:none; font-weight:500; }
</style>
""", unsafe_allow_html=True)

# ---------------- HERO ----------------
st.markdown(f"""
<div class="card">
  <div style="margin-bottom:8px; display:inline-block; background:#EEF2FF;
              padding:4px 12px; border:1px solid #E5E7EB;
              border-radius:999px; font-weight:600; font-size:13px; color:var(--ink);">
    prtnrIQ
  </div>
  <h1 style="margin:0;">Welcome to prtnrIQ</h1>
  <p style="margin:4px 0 18px 0;"><i>Your guided workspace to assess readiness and become the partner that platform providers prioritize.</i></p>
</div>
""", unsafe_allow_html=True)

# Primary CTA (styled link → reliable in-app navigation)
st.page_link("pages/01_Readiness.py", label="Start Readiness Assessment →")

st.markdown("### Get started in 3 steps")

# ---------------- STEPS ----------------
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="step-card">
      <div style="display:flex; align-items:center; margin-bottom:10px;">
        <div class="circle">1</div>
        <div style="font-weight:700; font-size:15px;">Upload assets → Get your Readiness Score</div>
      </div>
      <div style="font-size:13px; color:var(--muted); margin-bottom:12px;">
        Upload a one-pager, slide deck, or sales play to kick off your journey.
      </div>
    </div>
    """, unsafe_allow_html=True)
    st.page_link("pages/01_Readiness.py", label="Start now →")

with col2:
    st.markdown("""
    <div class="step-card">
      <div style="display:flex; align-items:center; margin-bottom:10px;">
        <div class="circle">2</div>
        <div style="font-weight:700; font-size:15px;">Route to Launch / Grow / Scale</div>
      </div>
      <div style="font-size:13px; color:var(--muted); margin-bottom:12px;">
        We’ll recommend the right path based on your GTM maturity.
      </div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="step-card">
      <div style="display:flex; align-items:center; margin-bottom:10px;">
        <div class="circle">3</div>
        <div style="font-weight:700; font-size:15px;">Track progress & dashboards</div>
      </div>
      <div style="font-size:13px; color:var(--muted); margin-bottom:12px;">
        Monitor completion, validate with built-in checks, and export reports.
      </div>
    </div>
    """, unsafe_allow_html=True)

st.write("")
st.caption("Tip: Start with Readiness. Everything else aligns from there.")
