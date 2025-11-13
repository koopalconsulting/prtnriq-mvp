# components.py — reusable lesson/quiz/template components
import re, streamlit as st
from store import read, write

def inject_css():
    st.markdown("""
    <style>
      :root{ --ink:#0B1220; --muted:#667085; --line:#E5E7EB; --card:#e8f6fa; --brand:#0B5FFF;}
      .block-container{max-width:1200px;padding-top:1.5rem;padding-bottom:3rem;}
      h1,h2,h3{color:var(--ink)} p,li{color:var(--muted)}
      .soft{border:1px solid var(--line);border-radius:14px;background:var(--card);padding:12px 14px;margin:6px 0 14px}
      .pill{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:4px 10px;font-size:12px;color:#475569;margin-right:6px}
      .ok{color:#16A34A} .warn{color:#EAB308} .bad{color:#DC2626}
      .stTabs [role="tab"]{padding:10px 14px;font-weight:700;border:1px solid var(--line);border-bottom:2px solid transparent;border-radius:12px 12px 0 0;background:#fff}
      .stTabs [role="tab"][aria-selected="true"]{border-color:#0B5FFF;border-bottom-color:#fff;box-shadow:0 -1px 0 0 #fff inset}
    </style>
    """, unsafe_allow_html=True)

def quiz(questions, section_key, pass_mark=70):
    total, score = len(questions), 0
    for i, q in enumerate(questions):
        st.markdown(f"**Q{i+1}. {q['prompt']}**")
        if q["type"] == "mc":
            choice = st.radio("Select one", q["options"], index=None,
                              key=f"quiz::{section_key}::{i}", label_visibility="collapsed")
            if choice is not None and q["options"].index(choice) == q["answer"]:
                score += 1
        else:
            ans = st.text_input("Your answer", key=f"quiz::{section_key}::{i}", label_visibility="collapsed")
            if ans and any(k in ans.lower() for k in q["keywords"]):
                score += 1
        st.caption(q.get("explain",""))
        st.divider()
    pct = int(round((score/total)*100)) if total else 100
    st.metric("Quiz score", f"{pct}%")
    write(f"score::{section_key}", pct)
    return pct, pct >= pass_mark

def render_template(fields):
    """fields = list of dicts {key,label,required,height?,help?}"""
    missing = []
    for f in fields:
        v = bind_text_area(f["label"], f["key"], height=f.get("height",100), help=f.get("help"))
        if f.get("required") and not v.strip():
            missing.append(f["label"])
    return missing

def require_numeric(text):
    return bool(re.search(r"\d", text or ""))

def banner(msg, tone="info"):
    css = {"success":"ok","warning":"warn","error":"bad","info":""}.get(tone,"")
    st.markdown(f"<div class='soft {css}'>{msg}</div>", unsafe_allow_html=True)

def render_template(items):
    """
    Renders a list of text areas (template fields),
    auto-saves answers to store, and returns missing required fields.
    """
    missing = []
    for f in items:
        k       = f["key"]
        label   = f.get("label", k)
        req     = f.get("required", False)
        height  = int(f.get("height", 90))

        # Prefill from store
        default_val = read(k, "")
        current_val = st.session_state.get(k, default_val)

        # Render
        new_val = st.text_area(label, value=current_val, key=k, height=height)

        # Save if changed
        if new_val != current_val or new_val != default_val:
            write(k, new_val)

        if req and not (new_val or "").strip():
            missing.append(label)

    return missing
# --- Asset scoring (PDF/DOCX/PPTX/TXT) ---
import io, re
from typing import Tuple, List

def _extract_text(uploaded) -> str:
    name = (uploaded.name or "").lower()
    buf = uploaded.read()
    uploaded.seek(0)  # reset for any re-use

    # Try PDF
    if name.endswith(".pdf"):
        try:
            from pypdf import PdfReader  # pip install pypdf
            reader = PdfReader(io.BytesIO(buf))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception:
            return ""

    # Try DOCX
    if name.endswith(".docx"):
        try:
            from docx import Document  # pip install python-docx
            doc = Document(io.BytesIO(buf))
            return "\n".join(p.text for p in doc.paragraphs)
        except Exception:
            return ""

    # Try PPTX
    if name.endswith(".pptx"):
        try:
            from pptx import Presentation  # pip install python-pptx
            prs = Presentation(io.BytesIO(buf))
            texts = []
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        texts.append(shape.text)
            return "\n".join(texts)
        except Exception:
            return ""

    # Fallback: try utf-8 text
    try:
        return buf.decode("utf-8", errors="ignore")
    except Exception:
        return ""

def analyze_asset(uploaded) -> Tuple[int, List[str], List[str]]:
    """
    Returns (score, strengths, recommendations) based on simple, demo-friendly heuristics.
    Looks for AE-ready structure and measurable outcomes.
    """
    t = (_extract_text(uploaded) or "").lower()
    strengths, recs = [], []
    score = 50  # base

    # Heuristic 1: measurable outcomes present
    has_num = bool(re.search(r"\d", t))
    has_pct = "%" in t
    has_money = "$" in t or " usd" in t
    has_time = any(w in t for w in [" day", " days", " week", " weeks", " q", " quarter"])
    if has_num: score += 10; strengths.append("Includes quantitative details.")
    else: recs.append("Add numbers to quantify impact (%, $, days).")
    if has_pct: score += 5
    if has_money: score += 5
    if has_time: score += 5

    # Heuristic 2: sales play structure
    keys = {
        "triggers": any(k in t for k in ["trigger", "when to", "signal"]),
        "discovery": any(k in t for k in ["discovery", "questions"]),
        "proof": any(k in t for k in ["proof", "reference", "case study", "sample", "demo path"]),
        "objections": any(k in t for k in ["objection", "counter", "concern"]),
        "kpis": any(k in t for k in ["kpi", "win rate", "pipeline", "cycle", "attach"]),
        "personas": any(k in t for k in ["persona", "cfo", "vp", "ae", "se", "owner"]),
        "outcome": "outcome" in t or "result" in t or "impact" in t
    }
    structure_hits = sum(keys.values())
    score += min(20, structure_hits * 3)  # up to +20

    for k, ok in keys.items():
        if ok and k != "outcome": strengths.append(f"Includes {k}.")
    for k, ok in keys.items():
        if not ok:
            recs.append(f"Add {k} section for AE clarity.")

    # Heuristic 3: length (too short → likely weak)
    words = len(t.split())
    if words >= 250: score += 5; strengths.append("Sufficient detail (250+ words).")
    else: recs.append("Add more detail (targets, scope, steps).")

    # Clamp
    score = max(0, min(100, score))

    # De-dup + trim recs
    seen = set(); recs = [r for r in recs if not (r in seen or seen.add(r))]
    return score, strengths[:5], recs[:5]

import streamlit as st  # (already at top, fine to leave duplicated import)

def inject_css():
    st.markdown("""
    <style>
    :root{
      --pri:#2563eb; --pri-600:#1d4ed8; --ok:#16a34a; --warn:#f59e0b; --muted:#667085;
      --bg:#f8fafc; --card:#ffffff; --border:#e5e7eb;
    }
    .soft{padding:14px 18px;background:var(--bg);border:1px solid var(--border);border-radius:12px;}
    .tile{padding:16px;border:1px solid var(--border);border-radius:14px;background:var(--card);transition:.2s}
    .tile:hover{box-shadow:0 6px 18px rgba(0,0,0,.06);transform:translateY(-1px)}
    .pill{display:inline-flex;gap:8px;align-items:center;padding:4px 10px;border-radius:999px;font-weight:600;font-size:12px}
    .pill-ok{background:#ecfdf5;color:#065f46;border:1px solid #a7f3d0}
    .pill-warn{background:#fffbeb;color:#92400e;border:1px solid #fde68a}
    .btn-primary{display:inline-block;width:100%}
    .btn-primary>div>button{width:100%;background:var(--pri)!important;border-color:var(--pri)!important;color:#fff!important}
    .btn-primary>div>button:hover{background:var(--pri-600)!important}
    .badge{display:inline-block;padding:4px 8px;border:1px solid var(--border);border-radius:8px;color:#0b1220;background:#fff}
    .stat{display:flex;flex-direction:column;padding:14px;border:1px solid var(--border);border-radius:12px;background:#fff}
    .stat h3{margin:0;font-size:13px;color:var(--muted);font-weight:600}
    .stat .v{font-size:22px;font-weight:700;margin-top:4px}
    .step{display:flex;gap:10px;align-items:flex-start;margin:10px 0}
    .step .dot{width:22px;height:22px;border-radius:50%;display:flex;align-items:center;justify-content:center;
               border:2px solid var(--border);color:#64748b;background:#fff;font-weight:700;font-size:12px}
    .step.done .dot{background:#ecfdf5;border-color:#86efac;color:#065f46}
    .step .body{flex:1}
    </style>
    """, unsafe_allow_html=True)
from typing import Callable, List, Tuple

class _UI:
    def stat_card(self, title: str, value: str, caption: str | None = None):
        html = f'<div class="stat"><h3>{title}</h3><div class="v">{value}</div>'
        if caption: html += f'<div style="color:#667085;margin-top:6px;font-size:12px">{caption}</div>'
        html += '</div>'
        st.markdown(html, unsafe_allow_html=True)

    def primary_button(self, label: str, key: str | None = None) -> bool:
        st.markdown('<div class="btn-primary">', unsafe_allow_html=True)
        clicked = st.button(label, key=key)
        st.markdown('</div>', unsafe_allow_html=True)
        return clicked

    def module_tile(self, name: str, done: bool, open_key: str, on_open: Callable[[], None]):
        st.markdown(f"""
        <div class="tile">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <div style="font-weight:700">{name}</div>
            <span class="pill {'pill-ok' if done else 'pill-warn'}">
              {'✅ Completed' if done else '• In progress'}
            </span>
          </div>
        </div>
        """, unsafe_allow_html=True)
        if done:
            st.button("Completed", key=f"{open_key}_done", disabled=True)
        else:
            st.button("Open", key=open_key, on_click=on_open)

    def stepper(self, modules: List[str], is_done: Callable[[str], bool]):
        st.markdown('<div class="soft"><div style="display:flex;gap:18px;flex-wrap:wrap;">', unsafe_allow_html=True)
        for idx, name in enumerate(modules, start=1):
            done = is_done(name)
            st.markdown(
                f"""<div class="step {'done' if done else ''}">
                      <div class="dot">{'✓' if done else idx}</div>
                      <div class="body">
                        <div style="font-weight:700">{name}</div>
                        <div style="color:#667085;font-size:12px">{'Validated' if done else 'Pending'}</div>
                      </div>
                    </div>""",
                unsafe_allow_html=True)
        st.markdown('</div></div>', unsafe_allow_html=True)

    def asset_score_panel(self, upload_key: str = "asset_upload"):
        from components import analyze_asset  # your earlier helper
        up = st.file_uploader("Upload a sales play, one-pager, or deck to score",
                              type=["pdf","docx","pptx","txt"], key=upload_key)
        if not up:
            return
        score, strengths, recs = analyze_asset(up)
        c1, c2 = st.columns([1,2])
        with c1:
            st.metric("Asset Score", f"{score}/100")
            if score >= 80:
                st.balloons()
        with c2:
            if strengths:
                st.write("**Strengths**")
                for s in strengths: st.write(f"• {s}")
            if recs:
                st.write("**Recommendations**")
                for r in recs: st.write(f"• {r}")

ui = _UI()
