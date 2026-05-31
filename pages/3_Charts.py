"""Page 3 — Define charts."""
import sys, os
_APP_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path: sys.path.insert(0, _p)

import streamlit as st
import pandas as pd
from engine import (
    init_state, reset_state, get_df, get_job, has_data,
    ChartDef, CHART_TYPES, AGG_FUNCS,
    add_chart, remove_chart, prepare_chart_data,
)

st.set_page_config(page_title="Charts — Visualization Builder", page_icon="📈", layout="wide")
init_state()

with st.sidebar:
    st.markdown("## 📊 Visualization Builder")
    st.caption("APP-007 · OSEPA PMU Tool Suite")
    st.markdown("---")
    if has_data():
        st.info(f"**{len(get_job().charts)}** chart(s) defined")
    if st.button("🗑 Start Over", use_container_width=True): reset_state(); st.rerun()

st.markdown("# 📈 Chart Builder")
st.caption("Step 3 of 5 — Define charts for the dashboard")
st.markdown("---")

if not has_data():
    st.warning("Please upload a file first.")
    st.stop()

df  = get_df()
job = get_job()
all_cols     = list(df.columns)
numeric_cols = [c for c in all_cols if pd.api.types.is_numeric_dtype(df[c])]
cat_cols     = [c for c in all_cols if not pd.api.types.is_numeric_dtype(df[c])]

if job.charts:
    st.markdown("### Defined Charts")
    for cdef in job.charts:
        with st.expander(f"**{cdef.title}** · {cdef.chart_type.title()} Chart", expanded=False):
            c1, c2 = st.columns([4, 1])
            with c1:
                st.write(f"X: **{cdef.x_col}** · Y: **{', '.join(cdef.y_cols)}** · "
                         f"Aggregation: **{AGG_FUNCS.get(cdef.agg_func, '')}**"
                         + (f" · Top {cdef.top_n}" if cdef.top_n > 0 else ""))
            with c2:
                if st.button("Remove", key=f"del_ch_{cdef.chart_id}"):
                    remove_chart(cdef.chart_id)
                    st.rerun()
                if st.button("Preview", key=f"prev_ch_{cdef.chart_id}"):
                    preview_df = prepare_chart_data(df, cdef)
                    if not preview_df.empty:
                        st.dataframe(preview_df, use_container_width=True, hide_index=True)
                    else:
                        st.warning("No data to display.")
    st.markdown("---")

st.markdown("### Add New Chart")

with st.form("add_chart_form", clear_on_submit=True):
    c1, c2 = st.columns(2)
    with c1:
        title      = st.text_input("Chart Title *", placeholder="e.g., District Attendance Comparison")
        chart_type = st.selectbox("Chart Type *", list(CHART_TYPES.keys()),
                                   format_func=lambda k: CHART_TYPES[k])
    with c2:
        x_col    = st.selectbox("X-Axis / Category Column *",
                                  cat_cols + numeric_cols if cat_cols else all_cols,
                                  help="Categorical column (e.g., District, Block, School Type)")
        agg_func = st.selectbox("Aggregation", list(AGG_FUNCS.keys()),
                                  format_func=lambda k: AGG_FUNCS[k])

    # Y-axis columns
    pie_note = " (only first selected column is used)" if chart_type == "pie" else ""
    y_cols = st.multiselect(f"Y-Axis / Value Column(s) *{pie_note}",
                              numeric_cols,
                              help="Numeric column(s) to plot")

    c3, c4, c5 = st.columns(3)
    with c3:
        sort_col = st.selectbox("Sort by", ["(default)"] + (numeric_cols if numeric_cols else []))
        sort_asc = st.checkbox("Sort ascending?", value=False)
    with c4:
        top_n = st.number_input("Show top N entities (0 = all)", min_value=0, max_value=100,
                                  value=0, step=5)
    with c5:
        stacked = st.checkbox("Stacked?", value=False,
                               help="Stack bars/areas (applies to bar, column, area charts)")

    submitted = st.form_submit_button("Save Chart", type="primary")
    if submitted:
        if not title.strip():
            st.error("Chart title is required.")
        elif not y_cols:
            st.error("Select at least one Y-axis column.")
        elif not x_col:
            st.error("X-axis column is required.")
        else:
            sc = sort_col if sort_col != "(default)" else ""
            cdef = ChartDef(
                title=title.strip(),
                chart_type=chart_type,
                x_col=x_col,
                y_cols=y_cols,
                agg_func=agg_func,
                top_n=int(top_n),
                sort_col=sc,
                sort_asc=sort_asc,
                stacked=stacked,
            )
            add_chart(cdef)
            st.success(f"Chart **{title.strip()}** saved.")
            st.rerun()

st.markdown("---")
st.info("You can skip this step if charts are not needed. Proceed to **Tables**.")
