# pages/31_Scale.py — Scale Path (Co-Selling → Partner Sales Enablement → Partner Management)
import re
import streamlit as st
from components import inject_css, quiz, render_template, banner
from store import read, write

st.set_page_config(page_title="Scale Path", layout="wide")
inject_css()

# ---------- small validators ----------
NUM_RE        = re.compile(r"\d")
DATE_HINT_RE  = re.compile(r"\b(\d{1,2}[\/\-]\d{1,2}|q\d|quarter|wk|week|day|days|month|mo|fy\d{2,4}|y\d)\b", re.I)

def has_num(s: str) -> bool: return bool(NUM_RE.search(s or ""))
def looks_datey(s: str) -> bool: return bool(DATE_HINT_RE.search(s or ""))
def nonempty_lines(s: str, n: int) -> bool:
    if not s: return False
    return len([ln for ln in s.splitlines() if ln.strip()]) >= n
def contains_any(s: str, words: list[str]) -> bool:
    low = (s or "").lower()
    return any(w in low for w in words)

# ---------- PROGRAM CURRICULUM (deep content) ----------
CURRICULUM = {
    "Co-Selling": {
        "lesson": """
**Why co-sell needs a framework**  
Co-sell works when account teams align on the same customers, the same value, and the same next step. We turn that into an operating model: who we target together, how we create pipeline, and how we move opportunities to revenue—consistently.

**Readiness gates**  
- Internal alignment (Strategy/Structure/Process/Skills/Shared Values)  
- AE-to-AE mapping and intro engine defined  
- Stage hygiene in CRM (partner attach, exit rules, next-step quality)  
- Governance: **weekly pipeline review**, **quarterly QBR** with partners

**Lifecycle (lead → win)**  
Lead sourcing → Discovery → Solutioning → Proposal → Validation → Negotiation → Close → Post-sale handoff.

**Templates you’ll build**  
- Joint target list & account maps  
- Co-sell playbook (internal/partner activities by stage; who leads; enablement required)  
- 90-day execution plan (initiatives, owners, dates)  
- KPI dashboard (sourced/influenced pipeline, win rate, cycle time)
""",
        "example": """
**Worked example — Payer “Denials Reduction” co-sell**

**Internal alignment**  
- Alliances paired to RVPs; intro owner = Alliances; proof owner = SE Mgr  
- CRM: Partner Attach (Y/N/Which), Stage Exit Met (Y/N), Next-Step Quality (Y/N)

**Joint targeting & AE mapping**  
- Tier-1 logos (10) with named partner AEs; entry = claims denials > **10%**; ICP on platform X

**Co-sell playbook (stage slice)**  
- **S1 Qualify → S2 Discover:** owner named + data path feasible + partner attach captured  
- **S2 Discover → S3 Prove:** sample received + pilot scope drafted + exec sponsor ID’d  
- **S3 Prove → S4 Propose:** findings reviewed + acceptance criteria met + commercial terms sketched

**90-day plan**  
- W1: enablement; W2: partner briefing; W3: campaign; ≥ **12** qualified intros by Day 90

**What “good” looks like**  
- Partner-sourced pipeline **25–35%** of total; influenced deals close **1.3–1.5×** higher than solo  
- QBRs run quarterly; stage hygiene visible weekly
""",
        "quiz": [
            {"type":"mc","prompt":"Which trio best proves co-sell readiness?",
             "options":["Nice pitch + logo slide + partner list",
                        "AE-to-AE mapping + stage hygiene + weekly pipeline review",
                        "Discounts + SPIFFs + swag",
                        "A long battlecard only"],
             "answer":1,"explain":"Ownership + hygiene + governance → repeatability."},
            {"type":"mc","prompt":"What belongs in stage exit rules?",
             "options":["Excitement from buyer",
                        "Specific, verifiable criteria (e.g., data sample received; pilot scope drafted)",
                        "Number of emails sent",
                        "Deck length"],
             "answer":1,"explain":"Exit rules must be objective and inspectable."},
            {"type":"short","prompt":"Name one metric to track in a co-sell KPI dashboard.",
             "keywords":["sourced","influenced","win","cycle","intro","sql","attach"],"explain":"Pipeline sourced/influenced, win rate, cycle, attach %, etc."},
        ],
        "template": [
            {"key":"cosell.internal_alignment", "label":"Internal alignment (Strategy/Structure/Process/Skills/Shared Values gaps + owners/dates)", "required":True, "height":120},
            {"key":"cosell.joint_targets",      "label":"Joint target list (Tier-1 logos + partner AEs + entry trigger)", "required":True, "height":110},
            {"key":"cosell.ae_mapping",         "label":"AE-to-AE mapping and intro engine (who asks whom; template)", "required":True, "height":110},
            {"key":"cosell.playbook",           "label":"Co-sell playbook by stage (internal/partner activities, who leads, enablement needed)", "required":True, "height":140},
            {"key":"cosell.hygiene",            "label":"Stage hygiene & CRM fields (partner attach, exit rules, next-step quality)", "required":True},
            {"key":"cosell.exec_governance",    "label":"Governance (weekly pipeline review agenda + quarterly QBR agenda)", "required":True, "height":110},
            {"key":"cosell.plan90",             "label":"90-day execution plan (3 initiatives • owners • target dates)", "required":True, "height":120},
            {"key":"cosell.kpis",               "label":"KPI dashboard outline (sourced/influenced pipeline, win rate, cycle time, attach %)", "required":True},
            {"key":"cosell.risks",              "label":"Top risks & mitigations (data access, AE coverage, asset gaps)", "required":True},
        ],
        "validate_fn": "validate_cosell",
    },

    "Partner Sales Enablement": {
        "lesson": """
**Why enablement matters**  
Recruiting partners without enabling internal AEs and partner reps leads to stalls. Enablement aligns GTM, clarifies roles, and supplies tools so both sides sell with confidence.

**Enablement journey**  
1) Align internally (sales understands partner value; motion documented)  
2) Design the program (partner personas, buyer journey alignment)  
3) Build the toolkit (playbooks, battlecards, objection handling, demo path)  
4) Launch & train (role-based content; certification)  
5) Reinforce & measure (confidence, usage, pipeline lift)

**Architect your program**  
- Training plan (topics × audiences × format × owners × dates)  
- Field execution toolkit (cheat sheets, battlecards, intake/deal-desk, FAQs)  
- Feedback loops (surveys, office hours, win-loss, partner councils)  
- KPIs (trained %, confidence, reg volume, partner-influenced pipeline growth)
""",
        "example": """
**Worked example — Enablement plan**

**Readiness & GTM alignment**  
- Motion documented; RevOps fields live; AE briefing “Co-sell 101” W2

**Personas & content audit**  
- Partner AE (pipeline creation), Partner SE (demo+objections), Internal AE (position joint value)

**Training plan (slice)**  
- Partner Overview 101 → Internal AEs → live + recording → Owner: Alliances (W2)  
- Co-sell Motions → Partners → deck + recorded → Owner: Channel (W3)  
- Objection Handling → Both → cheat sheet + workshop → Owner: PMM (W4)

**Field toolkit**  
- Cheat sheet, battlecard, demo script, objection guide, deal-desk intake form

**KPIs**  
- **100%** AEs trained; partner objection-handling confidence **≥85%**; deal registration +**30%** QoQ
""",
        "quiz": [
            {"type":"mc","prompt":"Which sequence matches an effective enablement journey?",
             "options":["Launch → Build toolkit → Design → Align → Measure",
                        "Align → Design → Build → Launch/Train → Reinforce/Measure",
                        "Design → Measure → Launch → Build → Align",
                        "Only build a deck"],
             "answer":1,"explain":"Start with alignment; end with reinforcement & measurement."},
            {"type":"short","prompt":"Name one role-based asset for partners.",
             "keywords":["battlecard","cheat","demo","objection","faq","intake"],"explain":"Cheat sheets, battlecards, demo scripts, etc."},
            {"type":"mc","prompt":"Which KPI best reflects enablement impact?",
             "options":["Slide count",
                        "Partner-influenced pipeline growth and AE confidence",
                        "Number of emojis in Slack",
                        "Meeting duration"],
             "answer":1,"explain":"Measure pipeline lift and capability, not vanity metrics."},
        ],
        "template": [
            {"key":"enable.readiness",   "label":"Internal readiness & GTM alignment checklist (gaps + owners + dates)", "required":True, "height":110},
            {"key":"enable.personas",    "label":"Partner persona mapping (types, titles, motivations, objections)", "required":True, "height":110},
            {"key":"enable.content_audit","label":"Enablement content audit (what exists, what’s missing, priority fixes)", "required":True, "height":120},
            {"key":"enable.training",    "label":"Training plan (topics × audience × format × owner × delivery date)", "required":True, "height":130},
            {"key":"enable.toolkit",     "label":"Field execution toolkit (cheat sheets, battlecards, demo/objection, deal-desk)", "required":True, "height":110},
            {"key":"enable.feedback",    "label":"Feedback loops (surveys, office hours, win-loss, partner council)", "required":True},
            {"key":"enable.kpis",        "label":"Enablement KPIs (trained %, confidence %, deal reg growth %, influenced pipeline lift %)", "required":True},
        ],
        "validate_fn": "validate_enablement",
    },

    "Partner Management": {
        "lesson": """
**From relationships to a managed system**  
Strategic partner management aligns executives, sales, marketing, and product with a cadence and scorecard that ties activity to pipeline and revenue.

**Operating model**  
- **Exec & internal alignment:** sponsor mapping; strategy & capability audit; vision alignment  
- **Market & ecosystem insights:** ICP, ecosystem analysis, partner readiness quick audit  
- **Joint account planning & enablement:** AE mapping, top accounts, co-plan & sales support  
- **Execution cadence:** co-sell plan, 90-day roadmap, reporting, QBRs, timeline  
- **Campaign planning:** shared themes, roles, launches, KPIs; monthly performance review

**Benchmarks (what “good” looks like)**  
- Partner-sourced pipeline **25–35%**; influenced deals **1.3–1.5×** higher close rate  
- Documented co-sell stages embedded; AE/partner joint plans live; QBR reviews in place
""",
        "example": """
**Worked example — Partner management**

**Executive alignment tracker**  
- CRO ↔ Partner RVP — last touch W3 — next exec sync **Q2** — objective: expand co-sell to Provider

**QBR snapshot**  
- Pipeline (sourced/influenced), closed revenue, win-rate with/without partner, attach %  
- Decisions: MDF for healthcare webinar; exec coverage for Payer B account

**Joint account planning**  
- Tier-1 accounts (10) with partner role & motion; risks/gaps; next steps + owners

**Co-sell execution & reporting**  
- 90-day plan + timeline milestones; reporting cadence weekly (pipeline) & quarterly (QBR)

**Campaign planner**  
- Theme “Unlock Data Value” — Target ENU IT Execs — CTA “Register webinar” — Launch **8/15** — KPIs: **100+** registrants; **2** pipeline opps
""",
        "quiz": [
            {"type":"mc","prompt":"Which pair best represents partner management cadence?",
             "options":["Occasional ad-hoc meetings",
                        "Weekly pipeline inspection + quarterly QBR",
                        "Only annual summit",
                        "Slack messages only"],
             "answer":1,"explain":"Inspection weekly; exec decisions quarterly."},
            {"type":"short","prompt":"Name one QBR metric you must review.",
             "keywords":["sourced","influenced","win","revenue","attach","pipeline"],"explain":"Sourced/influenced, win rate, revenue, attach %, etc."},
            {"type":"mc","prompt":"What’s the purpose of the executive alignment tracker?",
             "options":["Collect job titles for fun","Track leadership relationships to unlock influence and budget","Decide swag items","Replace CRM entirely"],
             "answer":1,"explain":"Exec maps drive access, funding, and unblockers."},
        ],
        "template": [
            {"key":"partner_mgmt.exec_tracker", "label":"Executive alignment tracker (names, titles, roles, last/next touch, objective)", "required":True, "height":120},
            {"key":"partner_mgmt.qbr_plan",     "label":"QBR plan (agenda, attendees, metrics to review, decisions log)", "required":True, "height":110},
            {"key":"partner_mgmt.account_plans","label":"Joint account planning (Tier-1 accounts, motion, risks/gaps, next steps + owners)", "required":True, "height":140},
            {"key":"partner_mgmt.co_sell_plan", "label":"Co-sell plan (objectives, segments, shared plays, AE mapping, success metrics)", "required":True, "height":130},
            {"key":"partner_mgmt.execution",    "label":"Execution & reporting cadence (weekly pipeline; quarterly QBR; dashboards)", "required":True},
            {"key":"partner_mgmt.timeline",     "label":"Timeline (kickoff, enablement complete, first co-marketing, first qualified opp, first win, QBRs)", "required":True},
            {"key":"partner_mgmt.campaigns",    "label":"Campaign planner (theme, target, CTA, launch date, channels, roles, KPIs)", "required":True, "height":120},
            {"key":"partner_mgmt.benchmarks",   "label":"Benchmarks & goals (sourced %, influenced win-rate delta, attach %, cadence adherence)", "required":True},
        ],
        "validate_fn": "validate_partner_mgmt",
    },
}

MODULES = list(CURRICULUM.keys())

# ---------- validators ----------
def validate_cosell(vals: dict):
    if not contains_any(vals.get("cosell.hygiene","").lower(), ["partner","attach","exit","next-step","crm"]):
        return False, "Stage hygiene must include partner attach, exit checks, and next-step quality in CRM."
    if not looks_datey(vals.get("cosell.plan90","")):
        return False, "90-day plan must include timing (weeks/dates)."
    gov = (vals.get("cosell.exec_governance","") or "").lower()
    if not ("week" in gov and ("qbr" in gov or "quarter" in gov)):
        return False, "Governance must include a weekly pipeline review and a quarterly QBR."
    if not has_num(vals.get("cosell.kpis","")):
        return False, "KPI dashboard should reference measurable targets (%, count, days, $)."
    return True, "Validated."

def validate_enablement(vals: dict):
    if not nonempty_lines(vals.get("enable.training",""), 3):
        return False, "Training plan must include multiple topics with audience, format, owner, and delivery dates."
    if not has_num(vals.get("enable.kpis","")):
        return False, "Enablement KPIs must include numeric targets (e.g., 100% trained, 85% confidence, +30% reg volume)."
    if not nonempty_lines(vals.get("enable.toolkit",""), 3):
        return False, "Field toolkit should include multiple assets (cheat sheet, battlecard, demo/objection, intake)."
    return True, "Validated."

def validate_partner_mgmt(vals: dict):
    if not looks_datey(vals.get("partner_mgmt.timeline","")):
        return False, "Timeline must include dates or quarters (e.g., 08/15, Q2, W3)."
    if not has_num(vals.get("partner_mgmt.benchmarks","")):
        return False, "Benchmarks/goals must include numeric targets (e.g., 25–35% sourced, 1.3–1.5× win-rate delta)."
    if not nonempty_lines(vals.get("partner_mgmt.account_plans",""), 3):
        return False, "Provide multiple joint account entries (risks/gaps and next steps + owners)."
    return True, "Validated."

VALIDATORS = {
    "validate_cosell":         validate_cosell,
    "validate_enablement":     validate_enablement,
    "validate_partner_mgmt":   validate_partner_mgmt,
}

# ---------- header ----------
st.markdown("""
<div style="padding:16px 18px;border:1px solid #DBEAFE;background:#EFF6FF;border-radius:12px;">
  <div style="display:flex;align-items:center;gap:10px;">
    <h1 style="margin:0;">Scale</h1>
  </div>
  <div style="color:#667085;margin-top:6px;"><i>Co-Sell • Partner Sales Enablement • Partner Management</i></div>
</div>
""", unsafe_allow_html=True)

# ---------- section tiles ----------
st.write("")
if "scale_idx" not in st.session_state: st.session_state.scale_idx = 0
cols = st.columns(len(MODULES))
for i, name in enumerate(MODULES):
    done = read(f"done::{name}", False)
    with cols[i]:
        st.markdown(f"**{name}**")
        st.caption("✅ Complete" if done else "• In progress")
        st.button("Open", key=f"open_{i}", on_click=lambda j=i: st.session_state.__setitem__("scale_idx", j))

# ---------- active module ----------
mod = MODULES[st.session_state.scale_idx]
cfg = CURRICULUM[mod]
st.subheader(mod)
tabs = st.tabs(["Lesson","Example","Quiz","Template"])

with tabs[0]:
    st.markdown(cfg["lesson"])
    banner("Use the Example to pattern-match; capture specifics in Template. Validation enforces the operating model.")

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

# ---------- footer ----------
st.write("")
done_count = sum(1 for m in MODULES if read(f"done::{m}", False))
st.caption(f"Sections complete: {done_count}/{len(MODULES)}")
if done_count == len(MODULES):
    banner("Nice — Scale is complete. Review your Progress or Dashboards when ready.", "success")
