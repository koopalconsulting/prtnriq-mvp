# pages/01_Readiness.py — prtnrIQ Readiness Agent (enterprise outcomes UI + 69% parity)
import os, sys, re
from datetime import datetime
import streamlit as st

# ---- Import scoring.py from repo root ----
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import scoring  # uses scoring.py you placed at repo root

st.set_page_config(page_title="prtnrIQ Readiness Agent", page_icon="🧭", layout="wide")

# ---------- Styles ----------
st.markdown("""
<style>
:root{
  --ink:#0B1220; --muted:#667085; --line:#E5E7EB; --card:#e8f6fa;
  --brand:#0B5FFF; --brand-dark:#0A3ECC; --success:#16A34A; --warn:#EAB308; --danger:#DC2626;
}
.block-container{max-width:1200px; padding-top:3rem; padding-bottom:3rem;}
h1,h2,h3{color:var(--ink)}
.card{border:1px solid var(--line); border-radius:14px; background:var(--card); padding:18px 20px;}
.metric{border:1px solid var(--line); border-radius:12px; background:#fff; padding:10px 12px;}
.badge{display:inline-block; padding:2px 10px; border-radius:12px; border:1px solid var(--line); background:#fff; font-size:12px;}
.pill{display:inline-block; padding:4px 10px; border-radius:999px; font-weight:600; font-size:12px;}
.pill.warn{background:#FEF3C7; color:#92400E; border:1px solid #F59E0B;}
.pill.ok{background:#ECFDF5; color:#065F46; border:1px solid #10B981;}
.pill.danger{background:#FEE2E2; color:#991B1B; border:1px solid #EF4444;}
.alert{border:1px solid #BFE8F6; background:#EAF6FB; color:#0B1220; border-radius:10px; padding:10px 12px;}
.list{margin:0; padding-left:1rem}
.list li{margin:.35rem 0}
.kv{display:flex; gap:8px; align-items:center;}
.kv .k{min-width:180px; color:var(--muted)}
.kv .v{font-weight:600}
</style>
""", unsafe_allow_html=True)

ss = st.session_state
ss.setdefault("uploaded_assets", [])
ss.setdefault("readiness", {})
ss.setdefault("last_run", None)

# ---------- Header ----------
st.markdown("""
<div class="card">
  <div style="margin-bottom:8px; display:inline-block; background:#EEF2FF; padding:4px 12px;
              border:1px solid #E5E7EB; border-radius:999px; font-weight:600; font-size:13px; color:var(--ink);">
    prtnrIQ Readiness
  </div>
  <h1 style="margin:0;">Assess Readiness</h1>
  <p style="margin:4px 0 0 0; color:var(--muted);"><i>Upload GTM assets and (optionally) add short answers. We’ll score pillars, detect use cases, and recommend your route.</i></p>
</div>
""", unsafe_allow_html=True)

st.write("")

# ---------- Uploads ----------
up = st.file_uploader(
    "Drag & drop or Browse",
    type=["pdf","doc","docx","ppt","pptx","txt","md","csv","xls","xlsx","png","jpg","jpeg"],
    accept_multiple_files=True
)
if up:
    ss.uploaded_assets = up

def _to_assets(uploaded_files):
    """Convert Streamlit UploadedFile objects to scoring.py's expected asset dicts."""
    assets = []
    for f in uploaded_files or []:
        assets.append({"name": f.name, "type": getattr(f, "type", "") or ""})
    return assets

# ---------- Optional short answers ----------
with st.expander("Optional: add short answers (improves accuracy)", expanded=False):
    c1, c2 = st.columns(2)
    with c1:
        messaging_text  = st.text_area("Messaging (ICP, specialization, value prop)",  key="messaging_text",  height=80)
        offering_text   = st.text_area("Offering (repeatable use cases, packaging)",    key="offering_text",   height=80)
        delivery_text   = st.text_area("Delivery (certs, capacity, references)",       key="delivery_text",   height=80)
    with c2:
        success_text    = st.text_area("Success (outcomes, wins, proof points)",       key="success_text",    height=80)
        csat_text       = st.text_area("CSAT / Testimonials (NPS, quantified CSAT)",   key="csat_text",       height=80)
        enablement_text = st.text_area("Enablement (AE-facing assets, mapping, QBR)",  key="enablement_text", height=80)

def _answers_from_state():
    return {
        "messaging_text":  ss.get("messaging_text",  "") or "",
        "offering_text":   ss.get("offering_text",   "") or "",
        "delivery_text":   ss.get("delivery_text",   "") or "",
        "success_text":    ss.get("success_text",    "") or "",
        "csat_text":       ss.get("csat_text",       "") or "",
        "enablement_text": ss.get("enablement_text", "") or "",
    }

# ---------- Helpers for UI logic ----------
def _weighted_overall_from_categories(cats, weights):
    # Use the adjusted pillar scores only (parity with your screenshot: pure weighted sum)
    return round(sum(weights[k] * (getattr(cats, k)/100.0) for k in weights) * 100.0)

def _tiers_public_internal(score:int):
    # Public label + css class, Internal label
    if score < 70:
        return ("Incubation Required", "warn"), "Not Viable"
    elif score < 85:
        return ("Growth Fit", "ok"), "Viable"
    else:
        return ("Launch Ready", "ok"), "Viable"

def _derive_module_status(assets, answers, cats, use_cases_found):
    names = " ".join((a.get("name","").lower() for a in assets))
    def has_any(*tokens): return any(t in names for t in tokens)
    status = {}
    status["use_cases"]   = "complete" if (use_cases_found or has_any("use case","usecase")) else "pending"
    status["accelerator"] = "complete" if has_any("accelerator","package","offering") else ("complete" if (use_cases_found and cats.offering >= 80) else "pending")
    status["sales_play"]  = "complete" if (has_any("playbook","sales play"," play.") or " play" in names) else ("complete" if (cats.enablement >= 75 and re.search(r"play", (answers.get("enablement_text","")+answers.get("offering_text","")).lower())) else "pending")
    status["collateral"]  = "complete" if has_any(".pdf",".ppt",".pptx",".doc",".docx","one-pager","one pager","deck") else ("complete" if cats.enablement >= 75 else "pending")
    status["enablement"]  = "complete" if cats.enablement >= 75 else "pending"
    status["validation"]  = "complete" if (cats.success >= 75 or cats.csat >= 70 or has_any("case","story","testimonial","reference")) else "pending"
    return status

def _next_steps(cats, use_cases_found):
    items = []
    if use_cases_found and cats.success < 80:
        items.append("Harden detected use cases with quantified outcomes.")
    if cats.enablement < 75:
        items.append("Ensure seller-facing guidance (discovery, objections, talk tracks) is present.")
    if cats.messaging < 40:
        items.append("Clarify ICP and value prop; avoid generic 'we do everything' language.")
    if not items:
        items.append("Tighten outcomes and ensure AE-forward collateral is included.")
    items.append("Re-submit to reflect improvements.")
    return items

# ---------- Run scoring ----------
run = st.button("Run Assessment", disabled=not bool(ss.get("uploaded_assets")))
if run:
    assets = _to_assets(ss.uploaded_assets)
    answers = _answers_from_state()

    # Core scoring from your module
    final, adjusted, rb, use_cases_found = scoring.compute_universal_score_with_use_cases(
        answers=answers, assets=assets, weights=scoring.DEFAULT_WEIGHTS
    )

    # Display score parity with hosted agent (weighted pillars only)
    overall = _weighted_overall_from_categories(adjusted, scoring.DEFAULT_WEIGHTS)  # <- 69% for the sample pillars

    asset_quality = scoring.score_use_case_quality_from_assets(assets)  # 0..100
    rank_asset_first = asset_quality  # exposed explicitly per your screenshot

    # Persist session
    ss.readiness = {
        "score": int(overall),                          # show pillar-weighted overall
        "bucket": rb,
        "category_scores": adjusted.as_dict(),
        "use_cases_found": bool(use_cases_found),
        "assets_count": len(assets),
        "asset_quality": int(round(asset_quality)),
        "rank_asset_first": int(round(rank_asset_first)),
    }
    ss.readiness["module_status"] = _derive_module_status(assets, answers, adjusted, use_cases_found)
    ss.readiness["timestamps"] = {k: datetime.now().strftime("%Y-%m-%d %H:%M") for k in ss.readiness["module_status"]}
    ss.last_run = datetime.now().strftime("%Y-%m-%d %H:%M")

# ---------- Results (enterprise layout) ----------
st.write("")
if ss.get("readiness"):
    r = ss.readiness
    cats = r["category_scores"]
    (tier_label, tier_class), internal_tier = _tiers_public_internal(r["score"])

    # Banner if use cases detected
    if r["use_cases_found"]:
        st.markdown(f"""<div class="alert">
        Use cases detected in uploaded assets — scoring cap bypassed based on asset evidence.
        </div>""", unsafe_allow_html=True)
        st.write("")

    st.subheader("Readiness Result")

    left, right = st.columns([1,1])
    with left:
        st.markdown('<div class="metric">', unsafe_allow_html=True)
        st.metric("Overall Score", f"{r['score']}%")
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown(f"""
        <div class="kv"><div class="k">Tier</div>
        <div class="v"><span class="pill {tier_class}">{tier_label}</span></div></div>
        """, unsafe_allow_html=True)


        st.markdown(f"""
        <div class="kv"><div class="k">Asset Quality (dominant)</div>
        <div class="v">{r['asset_quality']}%</div></div>
        """, unsafe_allow_html=True)

    with right:
        st.write("**Pillar Scores (0–100):**")
        st.markdown(f"""
        <ul class="list">
          <li>Messaging: {cats.get('messaging',0)}</li>
          <li>Offering: {cats.get('offering',0)}</li>
          <li>Delivery: {cats.get('delivery',0)}</li>
          <li>Success: {cats.get('success',0)}</li>
          <li>Csat: {cats.get('csat',0)}</li>
          <li>Enablement: {cats.get('enablement',0)}</li>
        </ul>
        """, unsafe_allow_html=True)
        st.markdown(f"<div><b>Rank Score (asset-first):</b> {r['rank_asset_first']}%</div>", unsafe_allow_html=True)

    st.write("")
    st.subheader("Next Steps")
    ns = _next_steps(
        scoring.CategoryScores(**{k:int(v) for k,v in cats.items()}),
        r["use_cases_found"]
    )
    st.markdown("<ol class='list'>" + "".join([f"<li>{x}</li>" for x in ns]) + "</ol>", unsafe_allow_html=True)

        # ---------- Next step CTA (replaces the Modules grid) ----------
    st.write("")
    st.subheader("Next: Build it in Grow")

    st.markdown(
        "<div class='alert'>Your readiness results are saved. Continue into Grow to identify use cases, package accelerators, and build sales plays.</div>",
        unsafe_allow_html=True
    )

    # One clear call-to-action
    st.page_link("pages/21_Grow.py", label="Begin your journey →")

    # Keep this list so the Export summary below can still reference it
    modules = [
        ("use_cases",   "Use Case"),
        ("accelerator", "Accelerator"),
        ("sales_play",  "Sales Play"),
        ("collateral",  "Collateral"),
        ("enablement",  "Enablement"),
        ("validation",  "Validation"),
    ]

    # Export summary
    lines = [
        "prtnrIQ Readiness Report",
        f"Overall Score: {r['score']}%",
        f"Tier: {tier_label} (Internal: {internal_tier})",
        f"Asset Quality: {r['asset_quality']}%",
        f"Rank Score (asset-first): {r['rank_asset_first']}%",
        "",
        "Pillar Scores:"
    ]
    for k, v in cats.items():
        lines.append(f"- {k.title()}: {v}")
    lines.append("")
    lines.append("Module Status:")
    for key, label in modules:
        stt = r["module_status"].get(key, "pending")
        t   = r["timestamps"].get(key, "")
        lines.append(f"- {label}: {stt} {('(' + t + ')') if t else ''}")
    report_txt = "\n".join(lines)
    st.download_button("Download Summary (.txt)", report_txt, file_name="readiness_report.txt")
    st.caption(f"Last run: {ss.last_run or '—'}")

else:
    st.info("Upload assets (and optionally fill the short answers) then click **Run Assessment**.")
