# pages/11_Launch.py — Launch Path (Program-depth: GTM Alignment → ICP & Segmentation → 90-Day GTM Execution)
import re
import streamlit as st
from components import inject_css, quiz, render_template, banner
from store import read, write

st.set_page_config(page_title="Launch Path", layout="wide")
inject_css()

# ---------- small validators & utils ----------
NUM_RE = re.compile(r"\d")
DATE_HINT_RE = re.compile(r"\b(\d{1,2}[\/\-]\d{1,2}|\d{4}|wk|week|q\d|quarter|month|day|days)\b", re.I)
def has_num(s: str) -> bool: return bool(NUM_RE.search(s or ""))
def looks_datey(s: str) -> bool: return bool(DATE_HINT_RE.search(s or ""))

def count_targets(s: str) -> int:
    if not s: return 0
    items = []
    for line in s.replace(",", "\n").splitlines():
        v = line.strip(" •-—\t").strip()
        if v: items.append(v)
    seen, out = set(), []
    for v in items:
        if v.lower() not in seen:
            out.append(v); seen.add(v.lower())
    return len(out)

def has_rag(s: str) -> bool:
    low = (s or "").lower()
    return ("r/a/g" in low) or all(w in low for w in ["red","amber","green"])

# ---------- PROGRAM CURRICULUM (deep content) ----------
CURRICULUM = {
    "GTM Alignment": {
        "lesson": """
**Purpose**  
Create a single operating model that connects strategy → revenue plan → partner motions so Sales, Alliances, RevOps, and SEs make the same trade-offs.

**Learning outcomes**  
- Run a 5S capability audit (Strategy, Structure, Systems, Skills, Shared Values) and turn gaps into owned actions.  
- Stand up governance that actually changes behavior: executive sponsorship, weekly pipeline inspection, and quarterly QBRs with partners.  
- Choose the partner motion (sell-with / sell-through / build-with), define AE pairing, and specify proof assets required to progress deals.

**5S audit — questions to answer**  
- **Strategy:** What 3–5 business objectives matter most this year? What won’t we do? What are the measurable targets?  
- **Structure:** Where do handoffs break (AE⇄SE, AE⇄Alliances, AE⇄CS)? Who owns intros? Who owns proof?  
- **Systems:** Which CRM fields force good hygiene? (partner attach, stage exit rules, next-step quality). Can we report on them weekly?  
- **Skills:** Where are we weak (discovery, objection handling, co-sell)? What’s the minimum enablement to fix that?  
- **Shared Values:** Do pipeline reviews reward clarity + next steps, or show-and-tell? Are we “one plan” or side projects?

**Governance that sticks**  
- **Exec sponsor:** named exec who attends QBRs and unblocks partner moves.  
- **Weekly pipeline review (30–45 min):** inspection checklist, clear exit criteria, decisions & owners captured.  
- **Quarterly QBR (60–90 min):** what we said we’d do, what happened, what’s next, unblockers, funding requests.

**Partner motion & assets**  
- Motion: sell-with / through / build-with per segment; AE-to-AE pairing matrix; intro request process.  
- Required assets to move: one-pager (value/outcomes), demo path, objection guide, ROI sketch, 1 reference.
""",
        "example": """
**Worked example — Alignment in practice**

**Objectives (12 months)**
1) Grow ARR to **$12M** (+40% YoY) — *Owner:* CRO  
2) Land **Provider & Payer** verticals — *Owner:* VP Sales  
3) Launch co-sell with Hyperscaler X — *Owner:* Alliances Director

**5S snapshot & actions**  
- *Strategy* — priorities published; trade-offs documented (no custom data warehouse SOWs in Q1).  
- *Structure* — AE⇄Alliances pairing by region; intro owner = Alliances; proof owner = SE Mgr.  
- *Systems* — CRM adds: **Partner Attach (Yes/No/Which)**, **Next-Step Quality (Y/N)**, **Stage Exit Met (Y/N)**; weekly dashboard built.  
- *Skills* — discovery & objection-handling workshops in W2, W5.  
- *Shared Values* — pipeline review standard: “next step must be scheduled, owner named, date set.”

**Weekly pipeline review — 7-item checklist**  
1) Partner attach captured? 2) Stage exit criteria met? 3) Next step scheduled?  
4) Proof asset requested/sent? 5) Exec coverage needed? 6) Risk & owner? 7) Ageing exceptions?  

**Quarterly QBR agenda (condensed)**  
- What we committed, what we delivered (intros, SQLs, wins, $).  
- Top 10 accounts & next moves.  
- Unblockers (data access, exec coverage, MDF).  
- Decisions & owners (date, impact).

**Partner motion & assets**  
- Sell-with; AE pairing list by region; intro template approved.  
- Required assets: 1-pager (Claims Denials Reduction), demo notebook, objection guide, ROI calc, 1 reference (Provider A).
""",
        "quiz": [
            {"type":"mc","prompt":"Which set best proves alignment?",
             "options":["Mission statement only",
                        "Exec sponsor + weekly pipeline review + quarterly QBR",
                        "Generic GTM slides",
                        "Anecdotes from reps"],
             "answer":1,"explain":"Governance + cadence + ownership change behavior."},
            {"type":"short","prompt":"Name any two 5S pillars.",
             "keywords":["strategy","structure","systems","skills","shared"],"explain":"Strategy / Structure / Systems / Skills / Shared Values."},
            {"type":"mc","prompt":"Which CRM fields best support co-sell hygiene?",
             "options":["Bio field",
                        "Partner Attach, Stage Exit Met, Next-Step Quality",
                        "Color tag",
                        "Slack handle"],
             "answer":1,"explain":"Make attach & exit rules inspectable weekly."},
            {"type":"short","prompt":"What is the purpose of AE-to-AE pairing?",
             "keywords":["coverage","ownership","intro","alignment","consistency"],"explain":"Creates ownership and repeatable intros."},
            {"type":"mc","prompt":"QBRs are optional if weekly review is strong.",
             "options":["True","False"],"answer":1,"explain":"False—QBRs drive exec decisions & unblockers."},
            {"type":"short","prompt":"List one asset required to progress a co-sell deal.",
             "keywords":["one-pager","demo","objection","roi","reference"],"explain":"Buyer-facing proof accelerates cycles."},
            {"type":"short","prompt":"One failure pattern this governance avoids?",
             "keywords":["stalled","ad-hoc","unowned","no next step","no attach"],"explain":"Unowned next steps; no attach; ad-hoc cycles."},
        ],
        "template": [
            {"key":"alignment.objectives",  "label":"3–5 business objectives (include KPI/target & owner for each)", "required":True, "height":140},
            {"key":"alignment.5s_gaps",     "label":"Top 3 5S gaps (mark Red/Amber/Green) + owner + due date", "required":True, "height":140},
            {"key":"alignment.exec_sponsor","label":"Executive sponsor (name & title); their QBR role", "required":True},
            {"key":"alignment.cadence",     "label":"Operating cadence (weekly pipeline agenda + quarterly QBR agenda)", "required":True, "height":120},
            {"key":"alignment.motion",      "label":"Partner motion (sell-with/through/build-with) + AE pairing model + intro owner", "required":True, "height":110},
            {"key":"alignment.assets",      "label":"Required proof assets (1-pager, demo path, objection guide, ROI, reference)", "required":True},
        ],
        "validate_fn": "validate_alignment",
    },

    "ICP & Segmentation": {
        "lesson": """
**Purpose**  
Focus plays and partner motions where we can win fastest by defining ICP & prioritized segments tied to triggers and partner routes.

**How to build ICP**  
- **Firmographic:** industry, size, region, buying center (who signs).  
- **Technographic:** platform/EHR/data stack; adjoining tools we integrate.  
- **Problem signals / Why now:** regulatory deadlines, penalties, KPI gaps, backlog, migration windows.  
- **Partner fit:** where co-sell works (references, marketplace SKUs, AE coverage).

**Segmentation & prioritization**  
- Tier 1/2 with rationale; approximate TAM/SAM.  
- Write a **qualification rubric sellers actually use**: discovery cues; disqualifiers (no owner, not measurable, “just dashboards”).

**Target list (Tier-1 ≥10 logos)**  
- Add partner attach notes, mapped AE/Alliances owner, and an entry point per logo.

**Common pitfalls & fixes**  
- “Everyone is ICP” → pick 1–2 verticals and prove success.  
- Tech-only ICP → add a measurable business outcome.  
- Target list with no owner → assign AE + Alliances for each logo.
""",
        "example": """
**ICP snapshot (Provider & Payer)**  
- Firmographic: US; 500–5,000 FTE; Provider & Payer buying centers.  
- Technographic: Lakehouse X; EHR Y; Tool Z.  
- Signals: value-based penalties; **denials >10%**; manual chart review.  
- Partner fit: Hyperscaler X marketplace; refs at Provider A & Payer B.

**Segmentation**  
- Tier 1: Providers on platform X (TAM ~$400M).  
- Tier 2: Payers modernizing analytics (TAM ~$250M).

**Qualification rubric (R/A/G)**  
- **R:** economic buyer + data feasible + reference interest.  
- **A:** sponsor engaged; data sample pending.  
- **G:** no owner; “dashboards” only; no measurable outcome.

**Tier-1 targets (sample entries)**  
- Provider A — attach: Hyperscaler X — AE: West-RVP pod — Entry: Claims denial reduction.  
- Payer B — attach: Hyperscaler X — AE: Central pod — Entry: Care gap closure.
""",
        "quiz": [
            {"type":"mc","prompt":"Best ICP definition includes:",
             "options":["Only firmographics","Firmographics + technographics + problem signals","One reference logo","TAM only"],
             "answer":1,"explain":"All three dimensions matter."},
            {"type":"short","prompt":"Give one time-bound problem signal.",
             "keywords":["penalty","deadline","fine","renewal","quarter","kpi gap","initiative"],"explain":"Tie to a deadline/penalty/KPI gap."},
            {"type":"short","prompt":"Why include partner attach per logo?",
             "keywords":["intro","influence","coverage","route","marketplace","co-sell"],"explain":"It enables intros and the right route to revenue."},
            {"type":"mc","prompt":"Minimum Tier-1 logo count here?",
             "options":["3","5","10","No minimum"],"answer":2,"explain":"Focused list (≥10) for execution."},
            {"type":"mc","prompt":"Valid disqualifier?",
             "options":["No economic owner","They use cloud","We like the logo","They have an analytics team"],
             "answer":0,"explain":"No owner → no deal."},
            {"type":"short","prompt":"Write one discovery question to test ICP fit.",
             "keywords":["why now","impact","owner","data","penalty","kpi"],"explain":"Probe for owner/data/KPI."},
            {"type":"short","prompt":"One fix for 'everyone is ICP'?",
             "keywords":["focus","vertical","segment","win","prove"],"explain":"Pick a vertical & prove wins first."},
        ],
        "template": [
            {"key":"icp.firmographic", "label":"Firmographic profile (industry, size, region, buying center)", "required":True, "height":110},
            {"key":"icp.technographic","label":"Technographic profile (platform/EHR/data stack + adjacent tools)", "required":True, "height":110},
            {"key":"icp.signals",      "label":"Problem signals & 'why now' (deadlines, penalties, KPI gaps, backlog, migrations)", "required":True, "height":110},
            {"key":"icp.segments",     "label":"Segments (Tier-1/2) + rationale + rough TAM/SAM + partner attach notes", "required":True, "height":130},
            {"key":"icp.rubric",       "label":"Qualification rubric (R/A/G cues + disqualifiers sellers use)", "required":True, "height":110},
            {"key":"icp.targets",      "label":"Tier-1 target logos (≥10; include partner attach & mapped AE/Alliances owner when known)", "required":True, "height":130},
        ],
        "validate_fn": "validate_icp",
    },

    "90-Day GTM Execution": {
        "lesson": """
**Purpose**  
Turn Alignment + ICP into a 90-day, calendarized plan across Pipeline, Partner, and Enablement with measurable KPIs and weekly inspection.

**Operating plan structure**  
- **Pipeline (Sales/RevOps):** SQL & stage targets; commit process; exit rules; weekly review.  
- **Partner (Alliances):** AE pairing; intro targets; exec coverage; marketplace/MDF plan; QBR cadence.  
- **Enablement (SE/PMM):** one-pagers & battlecards; demo path; objection handling; role-based training.

**Weekly rhythm (example)**  
- **W1–4:** finalize Tier-1 list; launch campaigns; **2 enablement sessions**; **4 partner intros**.  
- **W5–8:** inspect conversion; ship missing assets; **+4 intros**.  
- **W9–12:** push pilots/close plans; **2 case studies** in flight.

**KPIs & leading indicators**  
- Win rate ≥ **22%**; Cycle ≤ **45 days**; SQLs by segment; **qualified intros/quarter**; partner attach %.

**Risks & mitigations**  
Data access delays; SME time; dependency on partner AEs; asset gaps → pre-book access; calendar SMEs; exec cover; asset sprint.
""",
        "example": """
**Worked example — 90-Day plan**

**Owners**  
- Pipeline: RVP Sales (weekly commit)  
- Partner: Alliances Director (12 qualified intros; QBR booked)  
- Enablement: SE Manager (3 sessions; 2 one-pagers; objection guide)

**Initiatives & milestones**  
- Init #1 (Pipeline): Tier-1 outreach; M1 **10 SQLs**, M2 **20**, M3 **30** — milestones weekly.  
- Init #2 (Partner): AE pairing finalized W1; intro engine live W2; **12 qualified intros** by Day 90.  
- Init #3 (Enablement): Sessions W2, W5, W8; demo path v1 W3; objection guide W6.

**KPIs**  
Win ≥ **22%**; Cycle ≤ **45 days**; 2 case studies in flight by Day 90.

**Risks**  
Data access to EDI feed (owner RevOps, due W2); Partner AE coverage in Central (owner Alliances, due W2).
""",
        "quiz": [
            {"type":"mc","prompt":"Strongest 90-day commitment?",
             "options":["Do partner activities","12 qualified intros with Hyperscaler X with named AEs","Talk to more prospects","More enablement"],
             "answer":1,"explain":"Specific + measurable + owner wins."},
            {"type":"short","prompt":"One leading indicator for enablement?",
             "keywords":["sessions","attendance","one-pager","battlecard","certified","demo","content"],"explain":"Sessions run; assets shipped; certifications."},
            {"type":"mc","prompt":"What belongs in stage exit rules?",
             "options":["General enthusiasm","Named personas","Specific, verifiable criteria","Anecdotes"],
             "answer":2,"explain":"Exit rules must be objective & inspectable."},
            {"type":"short","prompt":"Why calendar weekly review *and* QBR?",
             "keywords":["inspect","unblock","exec","governance","cadence"],"explain":"Weekly = inspection; QBR = exec decisions."},
            {"type":"mc","prompt":"Early risk to mitigate?",
             "options":["Color palette","Data access","Slack emojis","Laptop stickers"],
             "answer":1,"explain":"Data access delays kill timelines."},
            {"type":"short","prompt":"Write one KPI with a numeric target.",
             "keywords":["%","sql","win","cycle","days","intros","pipeline","$","revenue"],"explain":"Include a number."},
            {"type":"short","prompt":"Name one asset to ship in first 30 days.",
             "keywords":["one-pager","demo","battlecard","objection","roi","reference"],"explain":"Proof accelerates cycles."},
        ],
        "template": [
            {"key":"plan90.pipeline_owner", "label":"Pipeline owner + weekly review cadence (agenda bullets)", "required":True},
            {"key":"plan90.partner_owner",  "label":"Partner owner + intro/QBR cadence (targets & calendar)", "required":True},
            {"key":"plan90.enable_owner",   "label":"Enablement owner + session plan (titles/dates)", "required":True},
            {"key":"plan90.init1",          "label":"Initiative #1 (owner • milestones • dates)", "required":True, "height":110},
            {"key":"plan90.init2",          "label":"Initiative #2 (owner • milestones • dates)", "required":True, "height":110},
            {"key":"plan90.init3",          "label":"Initiative #3 (owner • milestones • dates)", "required":True, "height":110},
            {"key":"plan90.kpis",           "label":"KPIs & leading indicators (with numeric targets)", "required":True, "height":120},
            {"key":"plan90.risks",          "label":"Top risks & mitigations (owner • due date)", "required":True},
            {"key":"plan90.assets",         "label":"Assets to ship in first 30 days (1-pager, demo path, objections, ROI, refs)", "required":True},
        ],
        "validate_fn": "validate_plan90",
    },
}

MODULES = list(CURRICULUM.keys())

# ---------- validators ----------
def validate_alignment(vals: dict):
    obj = vals.get("alignment.objectives","")
    lines = [ln for ln in obj.splitlines() if ln.strip()]
    if len(lines) < 3 or not has_num(obj):
        return False, "Objectives must include ≥3 lines with measurable targets (numbers)."
    gaps = vals.get("alignment.5s_gaps","")
    if not has_rag(gaps):
        return False, "5S gaps must indicate Red/Amber/Green and include owners/dates."
    cad = (vals.get("alignment.cadence","") or "").lower()
    if not ("week" in cad and ("qbr" in cad or "quarter" in cad)):
        return False, "Cadence must include a weekly pipeline review and a quarterly QBR."
    motion = (vals.get("alignment.motion","") or "").lower()
    if not any(k in motion for k in ["sell-with","sell with","sell-through","build-with","pair","ae"]):
        return False, "Describe motion type and AE pairing model."
    return True, "Validated."

def validate_icp(vals: dict):
    if count_targets(vals.get("icp.targets","")) < 10:
        return False, "Provide ≥10 Tier-1 target logos (comma/newline list)."
    if not has_rag(vals.get("icp.rubric","")):
        return False, "Rubric must include R/A/G (or Red/Amber/Green) cues."
    sig = vals.get("icp.signals","")
    if not (has_num(sig) or any(k in sig.lower() for k in ["penalty","deadline","fine","q","quarter","month","week","kpi"])):
        return False, "Signals must reference a time or metric (deadline/penalty/KPI)."
    return True, "Validated."

def validate_plan90(vals: dict):
    if not has_num(vals.get("plan90.kpis","")):
        return False, "KPIs must include numeric targets."
    for k in ("plan90.init1","plan90.init2","plan90.init3"):
        if not looks_datey(vals.get(k,"")):
            return False, f"{k.split('.')[-1].title()} must include a date or timing (e.g., W2, Q1, 03/15)."
    if "week" not in (vals.get("plan90.pipeline_owner","").lower()):
        return False, "Pipeline owner entry must include a weekly cadence."
    if not any(k in (vals.get("plan90.partner_owner","").lower()) for k in ["week","qbr","quarter"]):
        return False, "Partner owner entry must include intro and/or QBR cadence."
    return True, "Validated."

VALIDATORS = {
    "validate_alignment": validate_alignment,
    "validate_icp": validate_icp,
    "validate_plan90": validate_plan90,
}

# ---------- header ----------
st.markdown("""
<div style="padding:16px 18px;border:1px solid #DBEAFE;background:#EFF6FF;border-radius:12px;">
  <div style="display:flex;align-items:center;gap:10px;">
    <h1 style="margin:0;">Launch</h1>
  </div>
  <div style="color:#667085;margin-top:6px;"><i>GTM Alignment • ICP & Segmentatio • 90-Day GTM Execution</i></div>
</div>
""", unsafe_allow_html=True)

# ---------- section tiles ----------
st.write("")
if "launch_idx" not in st.session_state: st.session_state.launch_idx = 0
cols = st.columns(len(MODULES))
for i, name in enumerate(MODULES):
    done = read(f"done::{name}", False)
    with cols[i]:
        st.markdown(f"**{name}**")
        st.caption("✅ Complete" if done else "• In progress")
        st.button("Open", key=f"open_{i}", on_click=lambda j=i: st.session_state.__setitem__("launch_idx", j))

# ---------- active module ----------
mod = MODULES[st.session_state.launch_idx]
cfg = CURRICULUM[mod]
st.subheader(mod)
tabs = st.tabs(["Lesson","Example","Quiz","Template"])

with tabs[0]:
    st.markdown(cfg["lesson"])
    banner("Tip: use the Example tab to pattern-match. The Template tab is validated and persists across pages.")

with tabs[1]:
    st.markdown(cfg["example"])

with tabs[2]:
    score, ok = quiz(cfg["quiz"], mod, pass_mark=70)

with tabs[3]:
    missing = render_template(cfg["template"])
    if st.button("Submit & Validate"):
        vals = {f["key"]: read(f["key"]) for f in cfg["template"]}
        passed, msg = VALIDATORS[cfg["validate_fn"]](vals)
        if not ok:
            banner("Quiz threshold not met (≥70%).", "warning")
        elif missing:
            banner("Please complete: " + "; ".join(missing), "warning")
        elif not passed:
            banner(msg, "warning")
        else:
            write(f"done::{mod}", True)
            banner("Submitted and validated. Section marked complete.", "success")

# ---------- footer / gating ----------
st.write("")
done_count = sum(1 for m in MODULES if read(f"done::{m}", False))
st.caption(f"Sections complete: {done_count}/{len(MODULES)}")
if done_count == len(MODULES):
    banner("Great work — Launch is complete. Continue in Grow when you’re ready.", "success")
    st.page_link("pages/21_Grow.py", label="Continue to Grow →")
