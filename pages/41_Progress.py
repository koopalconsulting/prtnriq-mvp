# pages/25_Progress.py
import streamlit as st
from store import read, export
from datetime import datetime

st.set_page_config(page_title="Progress", layout="wide")

st.markdown("""
<div style="padding:16px 18px;border:1px solid #DBEAFE;background:#EFF6FF;border-radius:12px;">
  <div style="display:flex;align-items:center;gap:10px;">
    <h1 style="margin:0;">Progress</h1>
  </div>
  <div style="color:#667085;margin-top:6px;"><i>Partner Status • Module Completions • Key Insights & Recommendations</i></div>
</div>
""", unsafe_allow_html=True)

# --- partner header ---
partner_name = read("partner.name", "Dataflow Solutions")
readiness_score = read("readiness.score", None)  # if your Readiness Agent saved one
readiness_band = ("Ready to Engage" if (readiness_score and readiness_score >= 80)
                  else "Incubation Required" if (readiness_score and readiness_score < 66)
                  else "Emerging")
col1, col2, col3 = st.columns([2,1,1])
with col1:
    st.subheader(partner_name)
with col2:
    st.metric("Readiness Score", f"{readiness_score or '—'}")
with col3:
    st.metric("Band", readiness_band)

st.divider()

# --- module status ---
MODULES = [
  "Use Case (Lesson + Guide)",
  "Accelerator Packaging",
  "Sales Play Builder",
]
st.subheader("Grow Path Status")

rows = []
for m in MODULES:
    done = read(f"done::{m}", False)
    ts = read(f"ts::{m}", "")
    rows.append({
        "Module": m,
        "Status": "✅ Completed" if done else "• In progress",
        "Completed at (UTC)": ts
    })

st.table(rows)

# --- key insights pulled from stored answers (lightweight, skimmable) ---
st.subheader("Key Insights")

uc_val = export(("usecase.","accel.","play."))
# Use Case nuggets
uc_market   = uc_val.get("usecase.market_context", "")
uc_value    = uc_val.get("usecase.value_msg", "")
uc_motion   = uc_val.get("usecase.motion", "")
# Accelerator nuggets
acc_name    = uc_val.get("accel.name","")
acc_outcome = uc_val.get("accel.outcome","")
acc_format  = uc_val.get("accel.format","")
# Sales Play nuggets
play_name   = uc_val.get("play.name","")
play_kpis   = uc_val.get("play.kpis","")

with st.expander("Use Case summary", expanded=True):
    st.markdown(f"**Market context:** {uc_market or '—'}")
    st.markdown(f"**Value messaging:** {uc_value or '—'}")
    st.markdown(f"**Motion:** {uc_motion or '—'}")

with st.expander("Accelerator packaging", expanded=True):
    st.markdown(f"**Offer:** {acc_name or '—'}")
    st.markdown(f"**Format & duration:** {acc_format or '—'}")
    st.markdown(f"**Expected outcome:** {acc_outcome or '—'}")

with st.expander("Sales play essentials", expanded=True):
    st.markdown(f"**Play name:** {play_name or '—'}")
    st.markdown(f"**KPIs & targets:** {play_kpis or '—'}")

# --- smart recommendations (simple heuristics) ---
st.subheader("Recommendations")
recs = []
if not readiness_score:
    recs.append("Run or re-run Readiness Check to anchor gaps and strengths.")
if uc_value and "%" not in uc_value and "$" not in uc_value and "day" not in uc_value.lower():
    recs.append("Add quantification to Value Messaging (%, $, days).")
if acc_outcome and not any(x in acc_outcome for x in ["%","$","day","days"]):
    recs.append("Make Accelerator outcome measurable (include %, $, or days).")
if play_kpis and not any(ch.isdigit() for ch in play_kpis):
    recs.append("KPI block should include numeric targets (e.g., 30%, 45 days, $500K).")

if recs:
    for r in recs:
        st.write(f"• {r}")
else:
    st.success("All core sections include measurable targets and look demo-ready.")
st.divider()
st.subheader("Check Your Assets")

from components import analyze_asset

up = st.file_uploader("Upload a sales play, one-pager, or deck to score", type=["pdf","docx","pptx","txt"], key="progress_asset")
if up:
    score, strengths, recs = analyze_asset(up)
    c1, c2 = st.columns([1,2])
    with c1:
        st.metric("Asset Score", f"{score}/100")
        st.caption("Heuristics: measurable outcomes, sales-play structure, sufficient detail.")
    with c2:
        if strengths: st.write("**Strengths**"); [st.write(f"• {s}") for s in strengths]
        if recs: st.write("**Recommendations**"); [st.write(f"• {r}") for r in recs]
