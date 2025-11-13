import io, re, streamlit as st

def save_state(ns: str, payload: dict):
    st.session_state[ns] = payload
    st.session_state[f"{ns}_saved"] = True

# --- simple asset-only scoring (v1) ---
BUSINESS_TERMS=["cost","revenue","backlog","fraud","churn","compliance","cycle","margin","pipeline"]
INDUSTRY_CLUES=["health","retail","bank","insurer","university","manufacturing","utilities","telco","public sector"]
TRIGGER_TERMS=["migration","regulation","backlog","upgrade","sunset","merger","acquisition","audit","renewal"]
PROOF_TERMS=["case study","reference","logo","before","after","roi","testimonial"]
ACCEL_WORDS=["accelerator","quickstart","pov","workshop","implementation"]
PRICING_WORDS=["price","pricing","usd","$","assumptions","exclusions","statement of work","sow"]
PARTNER_WORDS=["salesforce","servicenow","databricks","snowflake","sap","microsoft","aws","gcp","partner"]
CTA_WORDS=["workshop","assessment","pov","book","schedule","demo","contact"]
TIMELINE_REGEX=re.compile(r"\b(\d{1,2})\s*(weeks|week|wk|wks)\b", re.I)

def _read_text(upload):
    name=(upload.name or "").lower(); ext=name.split(".")[-1]; txt=""
    try:
        if ext in ("txt","md"): txt=upload.read().decode(errors="ignore")
        elif ext=="pdf":
            try:
                import PyPDF2; upload.seek(0); r=PyPDF2.PdfReader(upload)
                txt="\n".join((p.extract_text() or "") for p in r.pages)
            except: txt=""
        elif ext=="docx":
            try:
                import docx, io as _io; upload.seek(0)
                d=docx.Document(_io.BytesIO(upload.read()))
                txt="\n".join(p.text for p in d.paragraphs)
            except: txt=""
        elif ext=="pptx":
            try:
                from pptx import Presentation; import io as _io; upload.seek(0)
                p=Presentation(_io.BytesIO(upload.read())); parts=[]
                for s in p.slides:
                    for sh in s.shapes:
                        if hasattr(sh,"text"): parts.append(sh.text)
                txt="\n".join(parts)
            except: txt=""
        elif ext=="csv":
            upload.seek(0); txt="\n".join(upload.read().decode(errors="ignore").splitlines()[:50])
    except: txt=""
    return name, (txt or "").lower()

def score_readiness(files):
    if not files: return 0,"Launch",[],["No assets uploaded."],{}
    texts=[]; names=[]
    for f in files:
        nm, tx=_read_text(f); texts.append(tx); names.append(nm)

    def any_terms(terms): return any(any(t in x for x in texts) for t in terms)
    def bullets(): return sum(sum(1 for ln in x.splitlines() if ln.strip().startswith(("-", "*","•"))) for x in texts)

    strengths=[]; gaps=[]

    uc=0
    if any_terms(BUSINESS_TERMS): uc+=8; strengths.append("Business problem framing present")
    else: gaps.append("Add business problem framing")
    if any(re.search(r"\b\d+(\.\d+)?\s?%|\$\s?\d|hours|hrs|days|weeks", x) for x in texts):
        uc+=10; strengths.append("Measurable outcomes detected")
    else: gaps.append("Add measurable outcomes")
    if any_terms(INDUSTRY_CLUES): uc+=6; strengths.append("ICP/vertical referenced")
    else: gaps.append("Name an ICP/vertical")
    if any_terms(TRIGGER_TERMS) or any_terms(PROOF_TERMS): uc+=6; strengths.append("Triggers/proof present")
    else: gaps.append("Add triggers & proof")

    acc=0
    if any_terms(ACCEL_WORDS): acc+=6; strengths.append("Accelerator language found")
    else: gaps.append("Package as an Accelerator/POV/Quickstart")
    weeks=[]
    for x in texts:
        weeks += [int(m.group(1)) for m in TIMELINE_REGEX.finditer(x)]
    if any(6<=w<=12 for w in weeks): acc+=8; strengths.append("6–12 week timeline present")
    else: gaps.append("Specify a 6–12 week timeline")
    if bullets()>=3: acc+=8; strengths.append("Deliverables list detected")
    else: gaps.append("List 3–6 deliverables")
    if any_terms(PRICING_WORDS): acc+=8; strengths.append("Pricing/assumptions present")
    else: gaps.append("Add pricing + assumptions")

    sp=0
    elems = sum([
        any("trigger" in txt for txt in texts),
        any("discovery" in txt for txt in texts),
        any("objection" in txt for txt in texts),
        any(("proof" in txt) or ("case study" in txt) for txt in texts),
    ])

    if elems>=3: sp+=10; strengths.append("Sales play elements detected")
    else: gaps.append("Build a sales play kit")
    if any("value prop" in x or "we help" in x or "so that" in x for x in texts):
        sp+=8; strengths.append("Concise value prop present")
    else: gaps.append("Add a concise value prop")
    if any_terms(CTA_WORDS): sp+=6; strengths.append("CTA present")
    else: gaps.append("Add a clear CTA")
    if any_terms(PARTNER_WORDS): sp+=6; strengths.append("Partner fit present")
    else: gaps.append("Identify partner fit")

    ce=0
    has_op = any(("one-pager" in n or "onepager" in n or "one_pager" in n) for n in names) or any("one pager" in t for t in texts)
    if has_op: ce+=6; strengths.append("One-pager detected")
    else: gaps.append("Create a one-pager")
    if any("faq" in t or "objection" in t or "enablement" in t or "training" in t or "email copy" in t for t in texts):
        ce+=4; strengths.append("Enablement assets referenced")
    else: gaps.append("Prepare enablement assets")

    sections={"Use Case":uc,"Accelerator":acc,"Sales Play":sp,"Collateral/Enablement":ce}
    total=uc+acc+sp+ce
    tier="Launch" if total<50 else ("Grow" if total<80 else "Scale")
    return total,tier,strengths,gaps,sections
