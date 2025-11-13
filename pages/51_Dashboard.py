# pages/26_Dashboard.py
import json
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
from pathlib import Path
from store import read

st.set_page_config(page_title="Dashboard", layout="wide")
st.markdown("""
<div style="padding:16px 18px;border:1px solid #DBEAFE;background:#EFF6FF;border-radius:12px;">
  <div style="display:flex;align-items:center;gap:10px;">
    <h1 style="margin:0;">prtnrIQ Dashboard</h1>
  </div>
  <div style="color:#667085;margin-top:6px;"><i>See where you rank against your peers and check the quality of your assets</i></div>
</div>
""", unsafe_allow_html=True)

DATA_DIR = Path(".data"); DATA_DIR.mkdir(exist_ok=True)
COHORT_FILE = DATA_DIR / "cohort.json"

# --- Cohort source: JSON preferred; allow upload to overwrite ---
up = st.file_uploader("Upload assets", type=["csv"], key="cohort_csv")

def _coerce(df: pd.DataFrame) -> pd.DataFrame:
    if "score" in df.columns:
        df["score"] = pd.to_numeric(df["score"], errors="coerce").fillna(0)
    if "grow_complete" in df.columns:
        # accept 0/1, true/false, Yes/No
        df["grow_complete"] = df["grow_complete"].astype(str).str.lower().isin(
            ["1","true","yes","y","t"]
        )
    return df

if up:
    raw = pd.read_csv(up)
    required = {"partner_id","score","grow_complete"}
    if not required.issubset(raw.columns):
        st.error(f"CSV must include columns: {', '.join(sorted(required))}")
        st.stop()
    df = _coerce(raw)
    json.dump(df.to_dict(orient="records"), open(COHORT_FILE, "w"), indent=2)
elif COHORT_FILE.exists():
    df = pd.DataFrame(json.load(open(COHORT_FILE, "r")))
    df = _coerce(df)
else:
    df = pd.DataFrame({
        "partner_id": [f"P{i:02d}" for i in range(1, 26)],
        "score": [62,68,71,74,78,80,81,83,85,59,64,66,69,73,76,79,82,84,87,90,58,61,65,70,75],
        "grow_complete": [True, False, True, True, True, True, False, True, True, False,
                          False, False, True, True, True, True, True, True, True, True,
                          False, False, False, True, True]
    })
    json.dump(df.to_dict(orient="records"), open(COHORT_FILE, "w"), indent=2)

# --- Top KPIs ---
cA, cB, cC = st.columns(3)
with cA: st.metric("Cohort size", len(df))
with cB: st.metric("Avg readiness score", f"{df['score'].mean():.1f}")
with cC: st.metric("Grow completion", f"{(df['grow_complete'].mean()*100):.0f}%")

st.divider()

# --- Your partner vs cohort (anonymized) ---
my_score = read("readiness.score", None)
if isinstance(my_score, (int, float)):
    percentile = float((df['score'] <= my_score).mean() * 100.0)
    st.subheader("Your Partner vs Cohort (anonymized)")
    col1, col2 = st.columns([2,1])
    with col1:
        st.write(f"Score: **{my_score}** — percentile: **{percentile:.0f}th**")
    with col2:
        st.progress(max(0.0, min(1.0, my_score/100.0)))
    band = ("Ready to Engage" if my_score >= 80
            else "Emerging" if my_score >= 66
            else "Incubation Required")
    st.info(f"Band: **{band}**")
else:
    st.info("No readiness score stored for this partner yet.")
    

# --- Reports (choose visual) ---
report = st.selectbox(
    "Report type",
    [
        "Score distribution (bar)",
        "Grow completion (donut)",
        "Readiness bands (pie)",
        "Score spread (box)"
    ],
    index=0,
)

if report == "Score distribution (bar)":
    bins   = [0, 50, 60, 66, 70, 80, 90, 100]
    labels = ["<50", "50–60", "60–66", "66–70", "70–80", "80–90", "90–100"]
    buckets = pd.cut(df["score"], bins=bins, right=False, labels=labels, include_lowest=True)
    score_counts = (buckets.value_counts()
                            .reindex(labels, fill_value=0)
                            .rename_axis("Score band")
                            .reset_index(name="Count"))
    st.bar_chart(score_counts.set_index("Score band")["Count"])

elif report == "Grow completion (donut)":
    counts = df["grow_complete"].map({True: "Completed", False: "Not completed"}).value_counts()
    labels = ["Completed", "Not completed"]
    sizes  = [counts.get(l, 0) for l in labels]

    fig, ax = plt.subplots()
    wedges, texts, autotexts = ax.pie(
        sizes,
        labels=labels,
        startangle=90,
        autopct="%1.0f%%",
        textprops={'color':"white"}
    )
    # donut hole
    centre_circle = plt.Circle((0,0), 0.70, fc='white')
    ax.add_artist(centre_circle)

    ax.axis('equal')
    st.pyplot(fig)

elif report == "Readiness bands (pie)":
    def band(x):
        if x >= 80: return "Ready to Engage (80+)"
        if x >= 66: return "Emerging (66–79)"
        return "Incubation Required (<66)"
    band_counts = df["score"].apply(band).value_counts()
    labels = ["Ready to Engage (80+)", "Emerging (66–79)", "Incubation Required (<66)"]
    sizes  = [band_counts.get(l, 0) for l in labels]
    fig, ax = plt.subplots()
    ax.pie(sizes, labels=labels, startangle=90, autopct="%1.0f%%")
    ax.axis('equal')
    st.pyplot(fig)

elif report == "Score spread (box)":
    fig, ax = plt.subplots()
    ax.boxplot(df["score"].dropna(), vert=True, labels=["Readiness score"])
    ax.set_ylabel("Score")
    st.pyplot(fig)


from components import analyze_asset
upload = st.file_uploader(
    "Drop an asset (one-pager / sales play / deck) to score",
    type=["pdf","docx","pptx","txt"],
    key="dashboard_asset"
)
if upload:
    score, strengths, recs = analyze_asset(upload)
    st.metric("Asset Score", f"{score}/100")
    if strengths:
        st.write("**Strengths**")
        for s in strengths: st.write(f"• {s}")
    if recs:
        st.write("**Recommendations**")
        for r in recs: st.write(f"• {r}")
