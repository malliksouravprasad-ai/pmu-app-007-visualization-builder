"""Page 4 — Define summary tables."""
import sys, os
_APP_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path: sys.path.insert(0, _p)

import streamlit as st
import pandas as pd
from engine import (
    init_state, reset_state, get_df, get_job, has_data,
    TableDef, AGG_FUNCS, add_table, remove_table, build_table,
)

st.set_page_config(page_title="Tables — Visualization Builder", page_icon="📋", layout="wide")
init_state()

with st.sidebar:
    st.markdown("## 📊 Visualization Builder")
    st.caption("APP-007 · OSEPA PMU Tool Suite")
    st.markdown("---")
    if has_data():
        st.info(f"**{len(get_job().tables)}** table(s) defined")
    if st.button("🗑 Start Over", use_container_width=True): reset_state(); st.rerun()

st.markdown("# 📋 Table Builder")
st.caption("Step 4 of 5 — Define formatted summary tables")
st.markdown("---")

if not has_data():
    st.warning("Please upload a file first.")
    st.stop()

df  = get_df()
job = get_job()
all_cols     = list(df.columns)
numeric_cols = [c for c in all_cols if pd.api.types.is_numeric_dtype(df[c])]

if job.tables:
    st.markdown("### Defined Tables")
    for tdef in job.tables:
        with st.expander(f"**{tdef.title}**", expanded=False):
            c1, c2 = st.columns([4, 1])
            with c1:
                st.write(f"Group by: **{', '.join(tdef.group_cols)}** · "
                         f"Metrics: **{', '.join(tdef.metric_cols)}**"
                         + (f" · Top {tdef.top_n}" if tdef.top_n > 0 else ""))
            with c2:
                if st.button("Remove", key=f"del_tbl_{tdef.table_id}"):
                    remove_table(tdef.table_id)
                    st.rerun()
                if st.button("Preview", key=f"prev_tbl_{tdef.table_id}"):
                    result = build_table(df, tdef)
                    st.dataframe(result, use_container_width=True, hide_index=True)
    st.markdown("---")

st.markdown("### Add New Table")

with st.form("add_table_form", clear_on_submit=True):
    title = st.text_input("Table Title *", placeholder="e.g., District-wise Enrolment Summary")

    c1, c2 = st.columns(2)
    with c1:
        group_cols = st.multiselect("Group By Columns *", all_cols,
                                     help="Categorical columns to group by (e.g., District, Block)")
    with c2:
        metric_cols = st.multiselect("Metric Columns *", numeric_cols,
                                      help="Numeric columns to aggregate")

    if metric_cols:
        st.markdown("**Aggregation per metric:**")
        cols_per_row = 4
        agg_funcs = {}
        for i in range(0, len(metric_cols), cols_per_row):
            row_cols = st.columns(cols_per_row)
            for j, mc in enumerate(metric_cols[i:i + cols_per_row]):
                with row_cols[j]:
                    agg_funcs[mc] = st.selectbox(mc, list(AGG_FUNCS.keys()),
                                                   format_func=lambda k: AGG_FUNCS[k],
                                                   key=f"agg_{mc}")
    else:
        agg_funcs = {}

    c3, c4, c5 = st.columns(3)
    with c3:
        sort_col = st.selectbox("Sort by", ["(default)"] + numeric_cols)
        sort_asc = st.checkbox("Sort ascending?", value=False)
    with c4:
        top_n = st.number_input("Limit rows (0 = all)", min_value=0, max_value=500,
                                  value=0, step=10)
    with c5:
        include_totals = st.checkbox("Include TOTAL row?", value=True)

    submitted = st.form_submit_button("Save Table", type="primary")
    if submitted:
        if not title.strip():
            st.error("Table title is required.")
        elif not group_cols:
            st.error("Select at least one group-by column.")
        elif not metric_cols:
            st.error("Select at least one metric column.")
        else:
            sc = sort_col if sort_col != "(default)" else ""
            tdef = TableDef(
                title=title.strip(),
                group_cols=group_cols,
                metric_cols=metric_cols,
                agg_funcs=agg_funcs,
                top_n=int(top_n),
                sort_col=sc,
                sort_asc=sort_asc,
                include_totals=include_totals,
            )
            add_table(tdef)
            st.success(f"Table **{title.strip()}** saved.")
            st.rerun()

st.markdown("---")
st.info("You can skip this step if summary tables are not needed. Proceed to **Generate**.")
