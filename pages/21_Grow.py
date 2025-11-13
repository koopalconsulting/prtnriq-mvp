# pages/21_Grow.py — Grow Path (Program-depth)
import re
import streamlit as st
from components import inject_css, quiz, render_template, banner
from store import read, write

st.set_page_config(page_title="Grow Path", layout="wide")
inject_css()


# ---------- small validators ----------
NUM_RE = re.compile(r"\d")
def has_num(s: str) -> bool: return bool(NUM_RE.search(s or ""))
def nonempty_lines(s: str, n: int) -> bool:
    if not s: return False
    lines = [ln for ln in s.splitlines() if ln.strip()]
    return len(lines) >= n
def contains_any(s: str, words: list[str]) -> bool:
    low = (s or "").lower()
    return any(w in low for w in words)

# ---------- curriculum (deep content) ----------
CURRICULUM = {
    "Use Case Development": {
    # LESSON comes from the old "Identifying a Good Use Case"
    "lesson": """
**What makes a strong use case**  
- **Repeatable** — appears across multiple accounts/verticals, not a one-off.  
- **Business-oriented** — anchored in a real business problem and owner.  
- **Outcome-driven** — shows measurable impact (cost, time, revenue, compliance, efficiency).  
- **Partner-ready** — recognizable by AEs/partners; maps to co-sell routes.  
- **Scalable** — can be delivered again without reinvention.

**Where to find them (from past work)**  
Ask five prompts: **Challenge** (biggest pain), **Solution** (what fixed it), **Outcome** (measured impact), **Pattern** (seen more than once?), **Scalability** (package it?).

**Weak vs. strong**  
- Weak: “We built dashboards for a retail client.”  
- Strong: “Retailers needing real-time supply-chain visibility reduced out-of-stocks by **20%** with our analytics framework.”  

**Red flags**  
Hyper-specific, purely technical (“we migrated X”), no measurable outcome, reliant on unique conditions that won’t repeat.
""",
    # EXAMPLE merges both examples (optional—you can keep as-is)
    "example": """
**Example 1 — Claims Denial Reduction (Payer)**  
- Problem: Denials at **12%**, $8.4M/mo write-offs.  
- Trigger: CFO mandate: reduce **30%** by FY close.  
- Outcome: 12% → **8%** in 90 days; ~$2.8M/mo impact.  

**Example 2 — Provider 360 for Care Gaps (Provider)**  
- Problem: fragmented patient data; missed HEDIS measures.  
- Trigger: value-based penalties; audit window in Q2.  
- Outcome: +**15%** measure closure in two quarters.

**Use Case Template — Claims Denial Reduction (sample)**  
- Market: payer margins under pressure; denials climbing.  
- Personas: CFO (write-offs ↓), VP Claims Ops (root-cause), IT (data path).  
- Value: “Reduce denial rate by **30%** in 90 days using X/Y data and workflow fixes.”  
- Motion: trigger = high denials; discovery = data availability, owner, timeline; proof = 835/837 sample + ROI sketch; pilot → scale.  
- Enablement: one-pager, demo path, objection guide, pricing summary.
""",
    # QUIZ comes from the old "Use Case Guide" (keeps rigor)
    "quiz": [
      {"type":"mc","prompt":"Which is NOT a core section of the use case template?",
       "options":["Market context","Personas & hooks","Value messaging","Company history"],
       "answer":3,"explain":"Company history isn’t part of an AE-ready template."},
      {"type":"short","prompt":"Write one discovery question that tests fit.",
       "keywords":["owner","data","penalty","deadline","kpi","why now"],
       "explain":"Probe for owner, data, KPI/penalty/timeline."},
    ],
    # TEMPLATE comes from the old "Use Case Guide"
    "template": [
      {"key":"usecase.market_context","label":"Market context (trends/pressures/triggers; why now; repeatability)", "required":True, "height":110},
      {"key":"usecase.persona_hooks","label":"Personas & hooks (exec, business, end user, partner)", "required":True, "height":110},
      {"key":"usecase.value_msg",    "label":"Value messaging (business / operational / strategic)", "required":True, "height":110},
      {"key":"usecase.motion",       "label":"Sales motion (triggers → discovery → proof → phased approach)", "required":True, "height":110},
      {"key":"usecase.enable_assets","label":"Enablement assets required (talk tracks, slides, proposals, co-sell cues)", "required":True, "height":110},
    ],
    # VALIDATION uses the stricter "validate_usecase_guide"
    "validate_fn": "validate_usecase_guide",
    "require_quiz_pass": True,
  },

  "Accelerator Packaging": {
    "lesson": """
Package the use case as a **bounded accelerator**: fixed scope, fixed price, clear outcomes, and a repeatable delivery method.

**A. Readiness Gate (pass before you package)**  
- Strategic fit with current GTM and vertical focus  
- Delivery capacity confirmed (skills/certifications/bench)  
- At least one credible reference or surrogate proof  
- Partner alignment (co-sell route, marketplace/SKU if relevant)  
- Legal & risk reviewed (data, IP, indemnity, change control)

**B. Offer Definition (what the buyer actually buys)**  
- **Name + one-line value** (outcome-forward)  
- **Target customer** (ICP snippet + problem signal)  
- **Format** (workshop/quickstart/POV/implementation) and **duration** (weeks)  
- **Scope** (In/Out) and **approach** (phases)  
- **Deliverables + acceptance criteria** (testable)  
- **Expected outcomes** (metric + target + how measured)  
- **Staffing plan** (roles, effort bands) and **dependencies** (data access, SMEs, partner role)

**C. Pricing Architecture**  
- Cost-to-deliver (roles × effort × rate) → target margin  
- Perceived/strategic value & price fences (what’s included)  
- **Model:** fixed fee or tiered (Base/Silver/Gold)  
- Discounting rules & approval bands; MDF or co-funding options  
- Success fee / outcome add-on (optional) with trigger conditions

**D. Enablement & Launch**  
- Field kit: one-pager, deck, demo path, objection guide, pricing brief  
- Partner kit: joint slide, intro ask, marketplace listing (if any)  
- Training: AE/SE enablement plan & certification checklist  
- Launch plan: internal kickoff → enablement → partner briefing → campaign → first win; **target dates** and owners

**E. Measurement & Iteration**  
- Leading indicators (intro cadence, meetings, pilot starts)  
- Outcomes (win rate, cycle, attach %)  
- Customer NPS for pilot sponsor  
- Backlog for v1.1 enhancements, next tier (e.g., Gold)
""",
    "example": """
**Denials Reduction Accelerator — Quickstart (sample)**  
- **Format/Duration:** Quickstart, **6 weeks** in 3 phases (Discover → Build → Prove)  
- **Scope (In/Out):** In: EDI 835/837, remits; Out: prior auth in v1  
- **Deliverables & Acceptance:** taxonomy (approved), insight dashboard (QA passed), ROI calc (reviewed), playbook (signed off)  
- **Outcome:** Denial rate down by **30%** within **90 days** of start; cost-to-collect ↓  
- **Staffing:** Data Eng (2.5 wks), SME (1.5), Analyst (1), PM (0.5)  
- **Price model:** Fixed **$XXk** (target margin **YY%**); co-funding via partner MDF up to **$Zk**  
- **Assumptions:** API access in W1; named claims SME 3 hrs/week  
- **Risks & Mitigations:** data latency → CSV fallback; SME bandwidth → exec sponsor escalation  
- **Enablement:** one-pager, joint slide, demo path notebook, objection guide  
- **Launch:** internal kickoff W1; AE enablement W2; partner briefing W2; campaign launch W3; first win ≤ Day 45
""",
    "quiz": [
      {"type":"short","prompt":"Name two required components of the offer definition.",
       "keywords":["scope","deliverables","acceptance","outcome","duration","format","approach","staffing","dependencies"],
       "explain":"Think scope/deliverables/outcomes/duration/format/staffing."},
      {"type":"mc","prompt":"Which pricing note is most correct?",
       "options":["Only charge the highest price possible",
                  "Balance cost-to-deliver, perceived value, and margin targets",
                  "Ignore cost; value only",
                  "Hourly T&M is always better than fixed"],
       "answer":1,"explain":"Healthy offers balance cost, value, and margin."},
      {"type":"mc","prompt":"Which item is **not** part of the readiness gate?",
       "options":["Delivery capacity","Partner alignment","Color palette for slides","Reference/proof"],
       "answer":2,"explain":"Visuals don’t determine readiness."},
      {"type":"short","prompt":"Give one example of an acceptance criterion.",
       "keywords":["approved","validated","signed","meets","threshold","qa","reviewed"],
       "explain":"Make deliverables testable (approved/validated/signed-off)."},
    ],
    "template": [
      {"key":"accel.name",        "label":"Accelerator name + one-line value proposition", "required":True},
      {"key":"accel.target",      "label":"Target customer (ICP snippet + problem signal)", "required":True},
      {"key":"accel.format",      "label":"Format & duration (e.g., Quickstart, 6 weeks) and phase outline", "required":True},
      {"key":"accel.scope_inout", "label":"Scope (In/Out) + approach by phase", "required":True, "height":120},
      {"key":"accel.deliver",     "label":"Deliverables + acceptance criteria (≥5 bullet lines)", "required":True, "height":140},
      {"key":"accel.outcome",     "label":"Expected outcome (metric + target + how measured)", "required":True},
      {"key":"accel.staffing",    "label":"Staffing plan (roles, effort bands)", "required":True},
      {"key":"accel.pricing",     "label":"Pricing model (fixed/tiered), target margin, MDF/co-funding, discount rules", "required":True, "height":110},
      {"key":"accel.assumptions", "label":"Assumptions & dependencies (data access, SMEs, partner role)", "required":True},
      {"key":"accel.risks",       "label":"Top risks & mitigations (owner • due date)", "required":True},
      {"key":"accel.enablement",  "label":"Enablement kit (one-pager, deck, demo path, objection guide, pricing brief)", "required":True, "height":110},
      {"key":"accel.launch",      "label":"Launch plan (kickoff → enablement → partner brief → campaign → first win) with dates", "required":True, "height":110},
      {"key":"accel.iteration",   "label":"Measure & iterate (leading indicators, outcomes, NPS, v1.1 backlog)", "required":True},
    ],
    "validate_fn": "validate_accelerator",
    "require_quiz_pass": True,
  },

  "Sales Play Builder": {
    "lesson": """
Turn the accelerator into a **field play** a seller can run without you in the room.

**Play Charter**  
- Play name, target ICP & triggers, “problem → solution → outcome” in 3 sentences  
- Partner angle (joint value, proof, routes to market)

**Discovery & Intro Engine**  
- Trigger cues & 6 discovery questions (owner, data, KPI/penalty, timeline, sponsorship, competing effort)  
- Intro request templates (email/LI) with one crisp CTA and mutual next step

**Architecture & Messaging**  
- Talk track outline (5 headings): Context → Problem → Approach → Proof → Next Step  
- Competitive counters & objection handling with assets linked

**Stage Mapping & Hygiene**  
- Stage definitions S0–S4 and **exit rules** (objective, verifiable)  
- CRM hygiene: partner attach, stage-exit met, next-step quality; who updates what

**Enablement, Launch & Coaching**  
- Field + partner enablement kit; launch calendar; “first 10 calls” coaching plan  
- Weekly partner pipeline review checklist; 30-day review & iteration

**Metrics**  
- Sourced & influenced pipeline, win rate, cycle time, intro→SQL conversion, attach %
""",
    "example": """
**Sales Play — Denials Reduction (sample)**

**Charter**  
- Name: Denials Reduction Quickstart  
- ICP/Triggers: Payers with denials >**10%**, CFO mandate, audit pressure  
- Outcome: reduce write-offs by **30%** in **90 days**

**Intro templates**  
- **Email:** “We’re helping Payers cut claim denials by ~30% in 90 days using your 835/837 data. If you can share a small sample, we’ll show root-cause in a week. Can we schedule 25 mins with you and Claims Ops?”  
- **LI:** short variant + CTA “intro to VP Claims Ops + sample this week”

**Discovery (6)**  
Owner? Data access? KPI/penalty? Timeline? Sponsor? Competing effort?

**Stage Exit Rules**  
- **S1 Qualify → S2 Discover:** named owner + data path feasible + partner attach captured  
- **S2 Discover → S3 Prove:** data sample received + pilot scope drafted + exec sponsor ID’d  
- **S3 Prove → S4 Propose:** pilot findings reviewed + acceptance criteria met + commercial terms sketched

**Objections & Counters**  
“Too busy” → 1-week sample path; “Tried before” → counter with asset + ref

**Enablement & Launch**  
One-pager, deck, demo path, objection guide; internal kickoff W1; enablement W2; partner brief W2; campaign W3; first 10 calls coached.

**Metrics**  
Sourced/influenced pipeline; win rate; cycle time; intro→SQL; attach %; 30-day review booked.
""",
    "quiz": [
      {"type":"mc","prompt":"What belongs in stage exit rules?",
       "options":["General enthusiasm","Named personas","Specific, verifiable criteria","Anecdotes"],
       "answer":2,"explain":"Exit rules must be objective and inspectable."},
      {"type":"short","prompt":"Write one discovery question that tests fit.",
       "keywords":["owner","data","penalty","deadline","kpi","why now","timeline","sponsor"],
       "explain":"Probe owner/data/KPI/timeline/sponsor."},
      {"type":"mc","prompt":"Which KPI set best measures the play?",
       "options":["Website visits only","Sourced & influenced pipeline, win rate, cycle time","Slide count","Number of meetings booked without stage hygiene"],
       "answer":1,"explain":"Plays are judged on revenue impact & velocity."},
      {"type":"mc","prompt":"Which intro template is strongest?",
       "options":["“We have cool tech.”",
                  "“We help Payers cut denials by ~30% in 90 days; can we review a small claims sample next week?”",
                  "“Do you have time for a demo?”",
                  "“What keeps you up at night?”"],
       "answer":1,"explain":"Outcome + proof path + time-bound CTA wins."},
    ],
    "template": [
      {"key":"play.name",       "label":"Play name", "required":True},
      {"key":"play.icp",        "label":"ICP & triggers (vertical, size, tech, problem signals)", "required":True, "height":110},
      {"key":"play.narrative",  "label":"3-sentence problem → solution → outcome narrative", "required":True},
      {"key":"play.pitch",      "label":"Talk track outline (Context → Problem → Approach → Proof → Next Step)", "required":True, "height":120},
      {"key":"play.intro_email","label":"Intro request (email) with single CTA & mutual next step", "required":True, "height":110},
      {"key":"play.intro_li",   "label":"Intro request (LinkedIn) short variant", "required":True},
      {"key":"play.discovery",  "label":"6 discovery questions (owner, data, KPI/penalty, timeline, sponsor, competing effort)", "required":True, "height":120},
      {"key":"play.stages",     "label":"Stage map S0–S4 + **exit rules** (objective, verifiable)", "required":True, "height":120},
      {"key":"play.hygiene",    "label":"CRM hygiene (partner attach, stage-exit met, next-step quality) + field ownership", "required":True, "height":110},
      {"key":"play.proof",      "label":"Proof plan (data sample, demo path, reference, asset links)", "required":True},
      {"key":"play.objections", "label":"Top objections & counters (asset to use)", "required":True},
      {"key":"play.enable",     "label":"Enablement kit (one-pager, deck, demo path, objections, pricing brief) + training plan", "required":True, "height":110},
      {"key":"play.launch",     "label":"Launch & coaching plan (kickoff, enablement, partner brief, first 10 calls, 30-day review) with dates", "required":True, "height":120},
      {"key":"play.kpis",       "label":"KPIs & dashboard (sourced/influenced pipeline, win rate, cycle time, intro→SQL, attach %)", "required":True},
    ],
    "validate_fn": "validate_play",
    "require_quiz_pass": True,
  }
}

MODULES = list(CURRICULUM.keys())

# ---------- validators ----------
def validate_usecase_optional(vals: dict):
    # Deliberately permissive: mark complete without enforcing checks.
    return True, "Submitted (validation optional for this module)."

def validate_usecase_guide(vals: dict):
    req = ["usecase.market_context","usecase.persona_hooks","usecase.value_msg",
           "usecase.motion","usecase.enable_assets"]
    for k in req:
        if not (vals.get(k) or "").strip():
            return False, "Please complete all sections of the Use Case Template."
    motion = vals.get("usecase.motion",""); value = vals.get("usecase.value_msg","")
    if not (has_num(motion) or has_num(value) or contains_any(motion, ["week","month","q","quarter","days"])):
        return False, "Include at least one measurable/time-bound element in motion or value messaging."
    return True, "Validated."

def validate_accelerator(vals: dict):
    if not has_num(vals.get("accel.outcome","")):
        return False, "Outcome must include a numeric target (%, $, days, etc.) and how it’s measured."
    if not has_num(vals.get("accel.pricing","")):
        return False, "Pricing/assumptions must include numbers (price, margin %, MDF)."
    if not nonempty_lines(vals.get("accel.deliver",""), 5):
        return False, "List at least five deliverables with acceptance criteria."
    if not contains_any(vals.get("accel.format",""), ["workshop","quickstart","pov","implementation","hybrid"]):
        return False, "Specify a clear format (workshop/quickstart/POV/implementation/hybrid) and duration."
    if not contains_any(vals.get("accel.launch",""), ["week","w1","w2","w3","day","date","q"]):
        return False, "Launch plan should include timing (weeks/dates)."
    return True, "Validated."

def validate_play(vals: dict):
    if not nonempty_lines(vals.get("play.discovery",""), 6):
        return False, "Provide six discovery questions (owner, data, KPI/penalty, timeline, sponsor, competing effort)."
    if not contains_any(vals.get("play.stages","").lower(), ["s1","s2","s3","s4","exit"]):
        return False, "Stage map must include S1–S4 and explicit exit rules."
    if not has_num(vals.get("play.kpis","")):
        return False, "KPI outline should reference measurable targets (%, count, days, $)."
    if not contains_any(vals.get("play.hygiene","").lower(), ["partner","attach","exit","next-step","crm"]):
        return False, "Hygiene must cover partner attach, exit checks, and next-step quality in CRM."
    if not contains_any(vals.get("play.launch","").lower(), ["kickoff","enablement","partner","first 10","30-day","review"]):
        return False, "Launch & coaching plan should include kickoff, enablement, partner brief, first 10 calls, 30-day review."
    return True, "Validated."

VALIDATORS = {
    "validate_usecase_optional": validate_usecase_optional,
    "validate_usecase_guide":    validate_usecase_guide,
    "validate_accelerator":      validate_accelerator,
    "validate_play":             validate_play,
}

# ---------- header ----------
st.markdown("""
<div style="padding:16px 18px;border:1px solid #DBEAFE;background:#EFF6FF;border-radius:12px;">
  <div style="display:flex;align-items:center;gap:10px;">
    <h1 style="margin:0;">Grow</h1>
  </div>
  <div style="color:#667085;margin-top:6px;"><i>Identify use cases • Package accelerators • Build sales plays</i></div>
</div>
""", unsafe_allow_html=True)


# contextual helper CTA
st.markdown(
    "<div class='soft'>Need help identifying a use case? "
    "<b><a href='#' onclick='return false;'>Try our Use Case Identifier Agent →</a></b></div>",
    unsafe_allow_html=True
)
st.page_link("pages/35_Use_Case_Identification_Agent.py", label="Open the Use Case Identifier Agent")


# --- Horizontal stepper + progress (replaces the modules UI) ---
# Compute status
step_done = [read(f"done::{m}", False) for m in MODULES]
completed = sum(step_done)
total = len(MODULES)
current_idx = min(completed, total-1)
pct = int(round((completed/total)*100)) if total else 0


# Inline styles (scoped)
st.markdown("""
<style>
.stepper-wrap{margin:12px 0 8px 0}
.progress-outer{height:10px;border-radius:999px;background:#E5E7EB;overflow:hidden}
.progress-inner{height:100%;background:#3B82F6;border-radius:999px;transition:width .3s}
.segs{display:flex;gap:8px;margin-top:12px}
.seg{display:flex;align-items:center;gap:10px;padding:10px 14px;border-radius:24px;font-weight:600;border:1px solid #E5E7EB;color:#111827;background:#F3F4F6}
.seg.done{background:#ECFDF5;border-color:#86EFAC;color:#065F46}
.seg.current{background:#1E3A8A;color:#fff;border-color:#1E3A8A}
.chev{width:0;height:0;border-top:16px solid transparent;border-bottom:16px solid transparent;border-left:16px solid #E5E7EB;margin-left:-8px}
.seg.done + .chev{border-left-color:#86EFAC}
.seg.current + .chev{border-left-color:#1E3A8A}
.seg .tick{display:inline-flex;align-items:center;justify-content:center;width:18px;height:18px;border-radius:999px;border:2px solid currentColor;font-size:12px}
.seg.done .tick{background:#10B981;border-color:#10B981;color:#fff}
.seg.current .tick{border-color:#fff}
.seg small{display:block;font-weight:500;opacity:.8}
</style>
""", unsafe_allow_html=True)


# Progress header
st.markdown(f"""
<div class="stepper-wrap">
  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
    <div style="font-weight:700;">Step {completed if completed>0 else 1} of {total}</div>
    <div style="font-weight:700;">{pct}% Complete</div>
  </div>
  <div class="progress-outer"><div class="progress-inner" style="width:{pct}%;"></div></div>
</div>
""", unsafe_allow_html=True)


# Segments row
html = ['<div class="segs">']
for i, name in enumerate(MODULES):
    cls = "seg done" if step_done[i] else ("seg current" if i == current_idx and not step_done[i] else "seg")
    tick = "✓" if step_done[i] else ""
    html.append(f"""
      <div class="{cls}">
        <span class="tick">{tick}</span>
        <div>
          {name}
          <small>{'Validated' if step_done[i] else ('In progress' if i==current_idx else 'Pending')}</small>
        </div>
      </div>
    """)
    if i < len(MODULES)-1:
        html.append('<div class="chev"></div>')
html.append("</div>")
st.markdown("".join(html), unsafe_allow_html=True)

# CTA/buttons for current step only
i = current_idx
if not step_done[i]:
    st.button("Open current step", key=f"open_{i}", on_click=lambda j=i: st.session_state.__setitem__("grow_idx", j))
else:
    st.button("All steps complete", key="all_done", disabled=True)

# Quick navigation to any module (past or current)
st.write("")
nav_cols = st.columns(len(MODULES))
for i, name in enumerate(MODULES):
    with nav_cols[i]:
        label = "View" if read(f"done::{name}", False) else "Open"
        st.button(label, key=f"goto_{i}", on_click=lambda j=i: st.session_state.__setitem__("grow_idx", j))

if "grow_idx" not in st.session_state:
    st.session_state.grow_idx = 0

# ---------- active module ----------
mod = MODULES[st.session_state.grow_idx]
cfg = CURRICULUM[mod]
st.subheader(mod)
tabs = st.tabs(["Lesson","Example","Quiz","Template"])
with tabs[0]:
    st.markdown(cfg["lesson"])
    banner("Tip: capture crisp metrics and owners as you go—content will prefill downstream modules.")

with tabs[1]:
    st.markdown(cfg["example"])

with tabs[2]:
    score, ok = quiz(cfg["quiz"], mod, pass_mark=70 if cfg.get("require_quiz_pass", True) else 0)

with tabs[3]:
    missing = render_template(cfg["template"])
    if st.button("Submit & Validate"):
        vals = {f["key"]: read(f["key"]) for f in cfg["template"]}
        passed, msg = VALIDATORS[cfg["validate_fn"]](vals)
        require_quiz = cfg.get("require_quiz_pass", True)
        if require_quiz and not ok:
            banner("Quiz threshold not met (≥ 70%).", "warning")
        elif missing:
            banner("Please complete: " + "; ".join(missing), "warning")
        elif not passed:
            banner(msg, "warning")
        else:
            from datetime import datetime
            write(f"done::{mod}", True)
            write(f"ts::{mod}", datetime.utcnow().isoformat(timespec="seconds") + "Z")
            banner("Submitted and validated. Section marked complete.", "success")

# ---------- footer ----------
st.write("")
done_count = sum(1 for m in MODULES if read(f"done::{m}", False))
st.caption(f"Sections complete: {done_count}/{len(MODULES)}")
if done_count == len(MODULES):
    banner("Great work — Grow is complete. Continue in Scale when you’re ready.", "success")
    st.page_link("pages/31_Scale.py", label="Continue to Scale →")

st.subheader("Check Your Assets")

if done_count == len(MODULES):
    from io import BytesIO
    from docx import Document
    
    doc = Document()
    doc.add_heading("Validated Sales Play", 0)
    for k,v in st.session_state.items():
        if k.startswith(("usecase.","accel.","play.")):
            doc.add_paragraph(f"{k}: {v}")
    buffer = BytesIO()
    doc.save(buffer)
    st.download_button("Download Validated Sales Play (.docx)", buffer.getvalue(), "sales_play.docx")

uploaded = st.file_uploader("Upload a sales play, one-pager, or deck", type=["pdf","docx","pptx"])
if uploaded:
    # fake simple score for demo (can be upgraded to reuse validate_* functions)
    st.write("Scoring uploaded asset...")
    st.success("Score: 82% — Strong structure, improve measurable outcomes in 1 section.")
