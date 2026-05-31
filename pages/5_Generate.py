"""Page 5 — Generate and download output files."""
import sys, os
_APP_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path: sys.path.insert(0, _p)

import streamlit as st
from engine import (
    init_state, reset_state,
    get_df, get_job, set_job,
    get_kpi_results, set_kpi_results,
    get_chart_data, set_chart_data,
    get_table_data, set_table_data,
    has_data, has_content,
    compute_all_kpis, prepare_chart_data, build_all_tables,
    save_dashboard, save_dashboard_dataset, register_outputs,
)
from shared import generate_id

st.set_page_config(page_title="Generate — Visualization Builder", page_icon="📥", layout="wide")
init_state()

with st.sidebar:
    st.markdown("## 📊 Visualization Builder")
    st.caption("APP-007 · OSEPA PMU Tool Suite")
    st.markdown("---")
    job = get_job()
    st.info(f"KPIs: **{len(job.kpis)}** · Charts: **{len(job.charts)}** · Tables: **{len(job.tables)}**")
    if st.button("🗑 Start Over", use_container_width=True): reset_state(); st.rerun()

st.markdown("# 📥 Generate Dashboard")
st.caption("Step 5 of 5 — Preview and download your dashboard files")
st.markdown("---")

if not has_data():
    st.warning("Please upload a file first.")
    st.stop()
if not has_content():
    st.warning("No KPIs, charts, or tables defined. Go back and add at least one.")
    st.stop()

df  = get_df()
job = get_job()
project_code = job.project_code or "PMU"
artifact_id  = job.artifact_id or generate_id(project_code, "VIZ")
job.artifact_id = artifact_id
set_job(job)

# ── Compute all results ───────────────────────────────────────────────────────
if not get_kpi_results() and job.kpis:
    set_kpi_results(compute_all_kpis(df, job.kpis))

if not get_chart_data() and job.charts:
    set_chart_data({c.chart_id: prepare_chart_data(df, c)
                    for c in job.charts if c.enabled})

if not get_table_data() and job.tables:
    set_table_data(build_all_tables(df, job.tables))

kpi_results    = get_kpi_results()
chart_data_map = get_chart_data()
table_data_map = get_table_data()

# ── Summary metrics ───────────────────────────────────────────────────────────
m1, m2, m3, m4 = st.columns(4)
m1.metric("KPI Cards", len(kpi_results))
m2.metric("Charts", len(chart_data_map))
m3.metric("Tables", len(table_data_map))
m4.metric("Artifact ID", artifact_id)
st.markdown("---")

# ── KPI preview ───────────────────────────────────────────────────────────────
if kpi_results:
    st.markdown("### KPI Preview")
    cols = st.columns(min(len(kpi_results), 4))
    for i, kpi in enumerate(kpi_results):
        with cols[i % 4]:
            st.metric(label=kpi.get("title", ""),
                      value=kpi.get("formatted", "—"),
                      delta=kpi.get("change_str") or None)

# ── Chart data previews ───────────────────────────────────────────────────────
if chart_data_map:
    st.markdown("### Chart Data Previews")
    for cdef in job.charts:
        df_ = chart_data_map.get(cdef.chart_id)
        if df_ is not None and not df_.empty:
            with st.expander(f"{cdef.title} ({cdef.chart_type})", expanded=False):
                st.dataframe(df_, use_container_width=True, hide_index=True)

# ── Table previews ─────────────────────────────────────────────────────────────
if table_data_map:
    st.markdown("### Table Previews")
    for tdef in job.tables:
        df_ = table_data_map.get(tdef.table_id)
        if df_ is not None and not df_.empty:
            with st.expander(f"{tdef.title}", expanded=False):
                st.dataframe(df_, use_container_width=True, hide_index=True)

st.markdown("---")

# ── Download buttons ──────────────────────────────────────────────────────────
b1, b2 = st.columns(2)

with b1:
    if st.button("📊 Generate dashboard.xlsx", use_container_width=True, type="primary"):
        with st.spinner("Building dashboard…"):
            path, buf = save_dashboard(kpi_results, chart_data_map, table_data_map,
                                       job, artifact_id)
        st.download_button("⬇ Download dashboard.xlsx", buf,
            file_name=os.path.basename(str(path)),
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True)

with b2:
    if st.button("📦 Generate dashboard_dataset.xlsx", use_container_width=True, type="primary"):
        with st.spinner("Building dataset…"):
            path, buf = save_dashboard_dataset(chart_data_map, table_data_map, job, artifact_id)
        st.download_button("⬇ Download dashboard_dataset.xlsx", buf,
            file_name=os.path.basename(str(path)),
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True)

st.markdown("---")
if st.button("📦 Generate All Outputs", use_container_width=True):
    with st.spinner("Generating all outputs…"):
        dash_path, dash_buf = save_dashboard(kpi_results, chart_data_map, table_data_map,
                                              job, artifact_id)
        data_path, data_buf = save_dashboard_dataset(chart_data_map, table_data_map,
                                                      job, artifact_id)
        register_outputs(artifact_id, project_code, dash_path, data_path)
    st.success(f"All outputs generated! Artifact ID: **{artifact_id}**")
    st.info(f"Saved to `PMU_Tools/outputs/APP-007_Visualization_Builder/`  |  Registry updated.")
    d1, d2 = st.columns(2)
    with d1:
        st.download_button("⬇ dashboard.xlsx", dash_buf,
            file_name=os.path.basename(str(dash_path)),
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True, type="primary")
    with d2:
        st.download_button("⬇ dashboard_dataset.xlsx", data_buf,
            file_name=os.path.basename(str(data_path)),
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True, type="primary")
