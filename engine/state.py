"""Session state management for APP-007 Visualization Builder."""
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
import pandas as pd
import streamlit as st

from .viz_model import DashboardJob, KPIDef, ChartDef, TableDef

_KEY = "viz_state"


@dataclass
class _State:
    df: Optional[pd.DataFrame] = None
    job: DashboardJob = field(default_factory=DashboardJob)
    kpi_results: List[Dict[str, Any]] = field(default_factory=list)
    chart_data: Dict[str, pd.DataFrame] = field(default_factory=dict)
    table_data: Dict[str, pd.DataFrame] = field(default_factory=dict)


def init_state():
    if _KEY not in st.session_state:
        st.session_state[_KEY] = _State()


def reset_state():
    st.session_state[_KEY] = _State()


def _s() -> _State:
    return st.session_state[_KEY]


def get_df() -> Optional[pd.DataFrame]:               return _s().df
def set_df(df: pd.DataFrame):                          _s().df = df
def get_job() -> DashboardJob:                         return _s().job
def set_job(job: DashboardJob):                        _s().job = job
def get_kpi_results() -> List[Dict[str, Any]]:         return _s().kpi_results
def set_kpi_results(r: List[Dict[str, Any]]):          _s().kpi_results = r
def get_chart_data() -> Dict[str, pd.DataFrame]:       return _s().chart_data
def set_chart_data(d: Dict[str, pd.DataFrame]):        _s().chart_data = d
def get_table_data() -> Dict[str, pd.DataFrame]:       return _s().table_data
def set_table_data(d: Dict[str, pd.DataFrame]):        _s().table_data = d

def has_data() -> bool:
    return _s().df is not None and not _s().df.empty

def has_content() -> bool:
    j = _s().job
    return bool(j.kpis or j.charts or j.tables)

def invalidate():
    _s().kpi_results = []
    _s().chart_data = {}
    _s().table_data = {}


def add_kpi(k: KPIDef):      _s().job.kpis.append(k); invalidate()
def remove_kpi(kpi_id: str):
    _s().job.kpis = [k for k in _s().job.kpis if k.kpi_id != kpi_id]; invalidate()

def add_chart(c: ChartDef):  _s().job.charts.append(c); invalidate()
def remove_chart(chart_id: str):
    _s().job.charts = [c for c in _s().job.charts if c.chart_id != chart_id]; invalidate()

def add_table(t: TableDef):  _s().job.tables.append(t); invalidate()
def remove_table(table_id: str):
    _s().job.tables = [t for t in _s().job.tables if t.table_id != table_id]; invalidate()
