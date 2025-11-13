# theme.py
import streamlit as st

def shared_css():
    st.markdown("""
    <style>
      :root{
        --ink:#0B1220;
        --muted:#667085;
        --line:#E5E7EB;
        --bg:#FFFFFF;
        --bg-soft:#F7F8FA;
        --brand:#0B5FFF;
        --brand-ink:#0A3ECC;
      }
      .block-container {max-width: 1200px; padding-top: 3rem; padding-bottom: 3rem;}
      body {color: var(--ink);}
      h1,h2,h3,h4,h5{ color: var(--ink); letter-spacing:-0.01em }

      /* HERO */
      .hero{
        border:1px solid var(--line);
        background: linear-gradient(180deg, #FFFFFF 0%, #FAFBFF 100%);
        border-radius:16px; padding:22px 22px;
        box-shadow: 0 1px 2px rgba(16,24,40,0.04);
      }
      .hero h1{ margin:0 0 .25rem 0; font-size:28px; }
      .hero p{ color:var(--muted); margin:.25rem 0 0 0; }

      /* CARDS */
      .card{
        border:1px solid var(--line); border-radius:14px; background:#FFF;
        padding:16px 18px; box-shadow:0 1px 2px rgba(16,24,40,.04);
      }
      .nav-card{
        transition: all .15s ease; cursor:pointer;
        border:1px solid var(--line); border-radius:14px; background:#FFF;
        padding:14px 16px; box-shadow:0 1px 2px rgba(16,24,40,.03);
      }
      .nav-card:hover{ transform: translateY(-1px); box-shadow:0 4px 10px rgba(16,24,40,.08); }
      .nav-card .title{ font-weight:600; }
      .nav-card .desc{ color:var(--muted); font-size:13px; margin-top:4px; }

      /* BADGES */
      .pill{ display:inline-block; font-weight:600; font-size:12px; color:var(--ink);
             background:#EEF2FF; border:1px solid var(--line);
             padding:4px 10px; border-radius:999px; }

      /* BUTTONS */
      .stButton>button{
        border-radius:10px; padding:10px 16px; font-weight:600;
        border:1px solid var(--brand-ink) !important;
        background: var(--brand) !important; color:#fff !important;
      }
      .stButton>button:hover{ background: var(--brand-ink) !important; }

      /* LINKS */
      a, .stMarkdown a{ color: var(--brand-ink); text-decoration:none; }
      .muted{ color:var(--muted); }

      /* DIVIDERS + KANBAN TILES */
      .divider{height:1px;background:var(--line); margin:18px 0;}
      .tile{
        border:1px dashed var(--line); border-radius:12px; background:var(--bg-soft);
        padding:14px 14px;
      }

      /* METRIC WRAP */
      .metric{ border:1px solid var(--line); border-radius:12px; padding:12px 14px; background:#FFF;}
    </style>
    """, unsafe_allow_html=True)
