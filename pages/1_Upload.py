"""Page 1 — Upload dataset."""
import sys, os
_APP_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path: sys.path.insert(0, _p)

import streamlit as st
import pandas as pd
from engine import init_state, reset_state, get_df, get_job, set_df, set_job, has_data

st.set_page_config(page_title="Upload — Visualization Builder", page_icon="📂", layout="wide")
init_state()

with st.sidebar:
    st.markdown("## 📊 Visualization Builder")
    st.caption("APP-007 · OSEPA PMU Tool Suite")
    st.markdown("---")
    if has_data():
        df_ = get_df()
        st.success(f"**{len(df_):,}** rows · **{len(df_.columns)}** columns")
    if st.button("🗑 Start Over", use_container_width=True): reset_state(); st.rerun()

st.markdown("# 📂 Upload Dataset")
st.caption("Step 1 of 5 — Load the dataset for your dashboard")
st.markdown("---")

job = get_job()
c1, c2 = st.columns([2, 1])
with c1:
    project_code = st.text_input("Project Code", value=job.project_code or "PMU")
with c2:
    dashboard_title = st.text_input("Dashboard Title", value=job.dashboard_title or "PMU Dashboard")

uploaded = st.file_uploader("Upload your dataset (XLSX or CSV)", type=["xlsx", "xls", "csv"])

if uploaded:
    try:
        df = pd.read_csv(uploaded) if uploaded.name.endswith(".csv") else pd.read_excel(uploaded)
        df = df.dropna(how="all").reset_index(drop=True)
        set_df(df)
        job.project_code = project_code.strip().upper() or "PMU"
        job.dashboard_title = dashboard_title.strip() or "PMU Dashboard"
        set_job(job)
        st.success(f"Loaded **{len(df):,}** rows and **{len(df.columns)}** columns from **{uploaded.name}**")
        st.markdown("---")
        col_info = []
        for c in df.columns:
            col_info.append({
                "Column": c,
                "Type": str(df[c].dtype),
                "Nulls": int(df[c].isna().sum()),
                "Unique": int(df[c].nunique()),
                "Sample": str(df[c].dropna().iloc[0])[:50] if df[c].notna().any() else "—",
            })
        st.markdown("### Column Summary")
        st.dataframe(pd.DataFrame(col_info), use_container_width=True, hide_index=True)
        st.markdown("### Preview (first 10 rows)")
        st.dataframe(df.head(10), use_container_width=True)
    except Exception as e:
        st.error(f"Could not read file: {e}")
elif has_data():
    df = get_df()
    st.info(f"Dataset loaded — **{len(df):,}** rows, **{len(df.columns)}** columns.")
    st.dataframe(df.head(5), use_container_width=True)
