# pages/35_Use_Case_Identification_Agent.py
import io, re, json
from pathlib import Path
from typing import List, Dict, Any, Tuple

import streamlit as st

# Local helpers
from store import read, write
from components import banner  # you already import banner elsewhere

st.set_page_config(page_title="Use Case Identification Helper", layout="wide")

# ---------- optional imports (won't crash if missing) ----------
EXTRACT_AVAILABLE = False
SCORE_AVAILABLE = False
try:
    import usecase_extraction as uxe  # your uploaded module
    EXTRACT_AVAILABLE = True
except Exception:
    pass

try:
    import usecase_scoring as uxs  # your uploaded module
    SCORE_AVAILABLE = True
except Exception:
    pass

# ---------- basic text extraction for uploads ----------
def _extract_text(uploaded) -> str:
    if not uploaded:
        return ""
    name = (uploaded.name or "").lower()
    buf = uploaded.read()
    uploaded.seek(0)
    # PDF
    if name.endswith(".pdf"):
        try:
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(buf))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception:
            return ""
    # DOCX
    if name.endswith(".docx"):
        try:
            from docx import Document
            doc = Document(io.BytesIO(buf))
            return "\n".join(p.text for p in doc.paragraphs)
        except Exception:
            return ""
    # PPTX
    if name.endswith(".pptx"):
        try:
            from pptx import Presentation
            prs = Presentation(io.BytesIO(buf))
            texts = []
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        texts.append(shape.text)
            return "\n".join(texts)
        except Exception:
            return ""
    # TXT (fallback)
    try:
        return buf.decode("utf-8", errors="ignore")
    except Exception:
        return ""

# ---------- fallback extractor (challenge/solution/outcome + triggers) ----------
def fallback_extract(text: str) -> List[Dict[str, str]]:
    t = text.strip()
    if not t:
        return []
    # naive sections
    def grab(label):
        m = re.search(rf"({label})\s*[:\-]\s*(.+?)(?=\n[A-Z][a-zA-Z ]{{2,}}:|\Z)", t, flags=re.I|re.S)
        if not m:
            return ""
        g = m.group(2) if m.lastindex and m.lastindex >= 2 else m.group(1)
        return g.strip() if g else ""

    c = grab("Challenge|Problem|Pain")
    s = grab("Solution|Approach")
    o = grab("Outcome|Result|Impact")
    trg = grab("Trigger|Why now|Deadline")
    rep = grab("Repeat|Pattern|Scalability")
    per = grab("Persona|Owner|Buyer|Operator")
    if c or s or o:
        return [{
            "problem": c,
            "solution": s,
            "outcome": o,
            "trigger": trg,
            "repeat": rep,
            "personas": per
        }]
    # If no labels, attempt sentence-level heuristic
    lines = [ln.strip() for ln in t.splitlines() if ln.strip()]
    joined = " ".join(lines)
    # crude split: first 2 sentences = problem; next = solution; last = outcome
    parts = re.split(r"(?<=[\.\!\?])\s+", joined)
    if len(parts) >= 3:
        return [{
            "problem": " ".join(parts[:2]),
            "solution": parts[2],
            "outcome": " ".join(parts[3:]) if len(parts) > 3 else "",
            "trigger": "",
            "repeat": "",
            "personas": ""
        }]
    return []

# ---------- score (fallback) ----------
def fallback_score(uc: Dict[str, str]) -> int:
    text = " ".join(uc.values()).lower()
    score = 50
    if any(ch.isdigit() for ch in text): score += 10
    if "%" in text: score += 5
    if "$" in text or " usd" in text: score += 5
    if any(w in text for w in [" day", " days", " week", " weeks", " quarter", "q1","q2","q3","q4"]): score += 5
    # presence quality
    hits = sum(bool(uc.get(k)) for k in ["problem","solution","outcome","trigger","repeat","personas"])
    score += min(20, hits*3)
    return max(0, min(100, score))

def score_usecase(uc: Dict[str, str]) -> int:
    if SCORE_AVAILABLE:
        try:
            # your module’s API may differ; attempt a generic interface
            return int(uxs.score_usecase(uc))  # type: ignore
        except Exception:
            return fallback_score(uc)
    return fallback_score(uc)

# ---------- map a candidate into Grow ▸ Use Case template ----------
def to_grow_template(uc: Dict[str, str]) -> Dict[str, str]:
    market_context = f"{uc.get('trigger','')}\nRepeatability: {uc.get('repeat','')}".strip()
    value_msg = []
    if uc.get("outcome"): value_msg.append(f"Outcome: {uc['outcome']}")
    if uc.get("problem"): value_msg.append(f"Business problem: {uc['problem']}")
    value_msg = "\n".join(value_msg)
    motion = []
    if uc.get("trigger"): motion.append(f"Trigger: {uc['trigger']}")
    motion.append("Discovery: owner, data path, KPI/penalty, timeline, sponsor")
    motion.append("Proof: small sample/demo + ROI sketch → pilot → scale")
    motion = "\n".join(motion)
    persona_hooks = uc.get("personas","Executive (value/risk), Business Ops (throughput/cost), End user (workflow), Partner (co-sell route)")
    enable = "One-pager, 3-slide deck, talk track, objection guide, pricing brief, co-sell cues"
    return {
        "usecase.market_context": market_context,
        "usecase.persona_hooks": persona_hooks,
        "usecase.value_msg": value_msg,
        "usecase.motion": motion,
        "usecase.enable_assets": enable
    }

# ---------- UI ----------
st.markdown("""
<div style="padding:16px 18px;border:1px solid #DBEAFE;background:#EFF6FF;border-radius:12px;">
  <div style="display:flex;align-items:center;gap:10px;">
    <h1 style="margin:0;">Use Case Identification Helper</h1>
  </div>
  <div style="color:#667085;margin-top:6px;"><i>Extract candidates → score → send to Grow template
</i></div>
</div>
""", unsafe_allow_html=True)


colL, colR = st.columns([3,2], gap="large")

with colL:
    st.subheader("1) Provide notes or upload a doc")
    default_notes = read("uc_helper.notes", """Challenge: Denials at 12% causing ~$8.4M/mo write-offs.
Solution: Analyze 835/837 data and fix top workflow gaps; pilot in 6 weeks.
Outcome: 12% → 8% in ~90 days; ~$2.8M/mo impact.
Trigger: CFO mandate to reduce write-offs by 30% before Q4 audits.
Repeatability: Seen across multiple regional payers in last 12 months.
Personas: CFO, VP Claims Ops, IT data owner.""")
    notes = st.text_area("Raw notes", value=default_notes, height=180, key="uc_helper.notes")
    write("uc_helper.notes", notes)

    up = st.file_uploader("Or upload a source file", type=["pdf","docx","pptx","txt"])
    with st.expander("Options", expanded=False):
        st.caption("If available, the page will use your project’s usecase_extraction/usecase_scoring modules.")

    if st.button("Extract candidates", type="primary"):
        text = notes
        if up:
            text = (text + "\n" + _extract_text(up)).strip()
        if not text:
            banner("Please provide notes or upload a file.", "warning")
        else:
            # Try project extractor first
            candidates: List[Dict[str,str]] = []
            if EXTRACT_AVAILABLE:
                try:
                    # Try a generic API style; adjust if your module differs.
                    # Expect list[dict] with keys like problem/solution/outcome/trigger/repeat/personas
                    candidates = uxe.extract_usecases(text)  # type: ignore
                except Exception:
                    candidates = fallback_extract(text)
            else:
                candidates = fallback_extract(text)

            if not candidates:
                banner("No candidates found. Try adding 'Challenge/Solution/Outcome' sections.", "warning")
            else:
                # Score them
                results: List[Tuple[int, Dict[str,str]]] = []
                for uc in candidates:
                    results.append((score_usecase(uc), uc))
                # Sort by score desc
                results.sort(key=lambda x: x[0], reverse=True)
                st.session_state["uc_helper.results"] = results
                banner(f"Found {len(results)} candidate(s).", "success")

with colR:
    st.subheader("2) Review & select")
    results: List[Tuple[int, Dict[str,str]]] = st.session_state.get("uc_helper.results", [])
    if not results:
        st.info("Run extraction on the left to see candidates here.")
    else:
        choices = []
        for i, (sc, uc) in enumerate(results):
            problem = uc.get("problem","").strip() or "—"
            outcome = uc.get("outcome","").strip() or "—"
            trigger = uc.get("trigger","").strip() or "—"
            choices.append((f"{i}: Score {sc} — {problem[:50]}… / {outcome[:50]}… / {trigger[:50]}…", i))
        labels = [c[0] for c in choices]
        idx_map = {c[0]: c[1] for c in choices}
        pick_label = st.selectbox("Pick the best candidate", labels, index=0)
        pick_idx = idx_map[pick_label]
        pick_score, pick_uc = results[pick_idx]

        with st.expander("Candidate details", expanded=True):
            st.write(f"**Score:** {pick_score}/100")
            st.write(f"**Problem:** {pick_uc.get('problem','—')}")
            st.write(f"**Solution:** {pick_uc.get('solution','—')}")
            st.write(f"**Outcome:** {pick_uc.get('outcome','—')}")
            st.write(f"**Trigger / Why now:** {pick_uc.get('trigger','—')}")
            st.write(f"**Repeatability:** {pick_uc.get('repeat','—')}")
            st.write(f"**Personas:** {pick_uc.get('personas','—')}")

        st.subheader("3) Send to Grow template")
        if st.button("Send to Grow ▸ Use Case (Lesson + Guide)", type="primary"):
            mapped = to_grow_template(pick_uc)
            for k, v in mapped.items():
                write(k, v)
            # (Optional) mark this module in-progress but not complete
            write("done::Use Case (Lesson + Guide)", False)
            banner("Mapped to Grow ▸ Use Case template. Open Grow to validate.", "success")
            st.page_link("pages/21_Grow.py", label="Open Grow Path →", icon="↗")

# Footer / debug (optional)
with st.expander("Debug: saved fields", expanded=False):
    keys = ["usecase.market_context","usecase.persona_hooks","usecase.value_msg","usecase.motion","usecase.enable_assets"]
    data = {k: read(k, "") for k in keys}
    st.code(json.dumps(data, indent=2))
