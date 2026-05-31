"""APP-007 Visualization Builder — entry point."""
import sys, os
_APP_DIR  = os.path.dirname(os.path.abspath(__file__))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path: sys.path.insert(0, _p)

import streamlit as st
from engine import init_state

st.set_page_config(page_title="Visualization Builder — OSEPA PMU Tools",
                   page_icon="📊", layout="wide")
init_state()

st.markdown("# 📊 Visualization Builder")
st.markdown("**APP-007 · OSEPA PMU Tool Suite**")
st.markdown("---")
st.markdown("""
### What this tool does

Generate KPI cards, charts, and summary tables from any district, block,
or school-level dataset — assembled into a formatted Excel dashboard.

Define what to measure (KPIs), how to visualize it (charts), and what to
summarize (tables). The tool assembles everything into a single dashboard
workbook and a clean dataset file for Power BI or Looker Studio.

---

### Workflow

| Step | Page | What you do |
|------|------|-------------|
| 1 | **Upload** | Load your dataset |
| 2 | **KPIs** | Define key metric cards (totals, averages, counts) |
| 3 | **Charts** | Define column, bar, line, area, or pie charts |
| 4 | **Tables** | Define formatted summary tables |
| 5 | **Generate** | Download dashboard.xlsx + dashboard_dataset.xlsx |

---

### Outputs

| File | Contents |
|------|----------|
| **dashboard.xlsx** | Dashboard sheet with KPI cards + embedded charts + tables |
| **dashboard_dataset.xlsx** | Clean data views for Power BI / Looker Studio import |
""")
st.info("👈 Use the sidebar to navigate between steps.")
