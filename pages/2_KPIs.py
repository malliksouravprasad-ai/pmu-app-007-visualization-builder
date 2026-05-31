"""Page 2 — Define KPI cards."""
import sys, os
_APP_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path: sys.path.insert(0, _p)

import streamlit as st
import pandas as pd
from engine import (
    init_state, reset_state, get_df, get_job, has_data,
    KPIDef, AGG_FUNCS, add_kpi, remove_kpi, compute_kpi,
)

st.set_page_config(page_title="KPIs — Visualization Builder", page_icon="🔢", layout="wide")
init_state()

with st.sidebar:
    st.markdown("## 📊 Visualization Builder")
    st.caption("APP-007 · OSEPA PMU Tool Suite")
    st.markdown("---")
    if has_data():
        st.info(f"**{len(get_job().kpis)}** KPI(s) defined")
    if st.button("🗑 Start Over", use_container_width=True): reset_state(); st.rerun()

st.markdown("# 🔢 KPI Cards")
st.caption("Step 2 of 5 — Define metric cards for the dashboard header")
st.markdown("---")

if not has_data():
    st.warning("Please upload a file first.")
    st.stop()

df  = get_df()
job = get_job()
all_cols     = list(df.columns)
numeric_cols = [c for c in all_cols if pd.api.types.is_numeric_dtype(df[c])]

if job.kpis:
    st.markdown("### Defined KPIs")
    cols = st.columns(min(len(job.kpis), 4))
    for i, kdef in enumerate(job.kpis):
        result = compute_kpi(df, kdef)
        with cols[i % 4]:
            status_emoji = {"good": "✅", "warn": "⚠️", "bad": "🔴", "neutral": "🔵"}.get(
                result.get("status", "neutral"), "🔵")
            st.metric(
                label=f"{status_emoji} {kdef.title}",
                value=result.get("formatted", "—"),
                delta=result.get("change_str") or None,
            )
            if st.button("Remove", key=f"del_kpi_{kdef.kpi_id}", use_container_width=True):
                remove_kpi(kdef.kpi_id)
                st.rerun()
    st.markdown("---")

st.markdown("### Add New KPI Card")

with st.form("add_kpi_form", clear_on_submit=True):
    c1, c2 = st.columns(2)
    with c1:
        title      = st.text_input("KPI Title *", placeholder="e.g., Total Students Enrolled")
        source_col = st.selectbox("Data Column *", numeric_cols or all_cols)
        agg_func   = st.selectbox("Aggregation", list(AGG_FUNCS.keys()),
                                   format_func=lambda k: AGG_FUNCS[k])
    with c2:
        unit     = st.text_input("Unit (suffix)", placeholder="e.g., %, Cr, lakh — optional")
        comp_type = st.radio("Compare against", ["None", "Fixed target", "Target column"])
        higher_is_better = st.checkbox("Higher value = better", value=True)

    target_val = None
    target_col = ""
    target_agg = "sum"

    if comp_type == "Fixed target":
        target_val = st.number_input("Target value", value=100.0, step=1.0)
    elif comp_type == "Target column":
        c3, c4 = st.columns(2)
        with c3:
            target_col = st.selectbox("Target column",
                                       [c for c in numeric_cols if c != source_col] or numeric_cols)
        with c4:
            target_agg = st.selectbox("Target aggregation", list(AGG_FUNCS.keys()),
                                       format_func=lambda k: AGG_FUNCS[k])

    submitted = st.form_submit_button("Save KPI Card", type="primary")
    if submitted:
        if not title.strip():
            st.error("KPI title is required.")
        else:
            comp_map = {"None": "none", "Fixed target": "fixed", "Target column": "column"}
            kdef = KPIDef(
                title=title.strip(),
                source_col=source_col,
                agg_func=agg_func,
                unit=unit.strip(),
                comparison_type=comp_map[comp_type],
                target_value=float(target_val) if target_val is not None else None,
                target_col=target_col,
                target_agg=target_agg,
                higher_is_better=higher_is_better,
            )
            add_kpi(kdef)
            st.success(f"KPI **{title.strip()}** saved.")
            st.rerun()

st.markdown("---")
st.info("You can skip this step if KPI cards are not needed. Proceed to **Charts**.")
