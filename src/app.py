import streamlit as st
import pandas as pd
import sqlite3
from agents.planner import PlannerAgent
from agents.executor import ExecutorAgent
from agents.reporter import ReporterAgent

st.set_page_config(page_title="Clinical Data Ops Agent", layout="wide")
st.title("🧬 Clinical Data Ops Agent — CDISC Quality Checks")

data_dir = st.text_input("Data directory", "./data")
apply_fixes = st.checkbox("Apply autofixes (AGE clamp, AE date swap, LB placeholder)", value=False)

if st.button("Run Validation"):
    planner = PlannerAgent()
    plan = planner.plan_checks(['DM','AE','LB','VS'])

    executor = ExecutorAgent()
    results, meta = executor.run(data_dir, plan, apply_fixes=apply_fixes, write_fixed=True)

    reporter = ReporterAgent()
    report_csv, findings_md = reporter.write_reports(results, out_dir='outputs')

    st.success(f"Run complete. Run ID: {meta['run_id']} | Audit DB: {meta['db']}")
    df = pd.DataFrame(results)
    st.subheader("Quality Report")
    st.dataframe(df)

    fails = df[df['Status']=='FAIL']
    st.metric("Checks: PASS", int((df['Status']=='PASS').sum()))
    st.metric("Checks: FAIL", int((df['Status']=='FAIL').sum()))
    if apply_fixes:
        st.subheader("Applied Fixes")
        st.write(meta['fixes'])

    # Show recent runs from SQLite
    con = sqlite3.connect(meta['db'])
    runs = pd.read_sql_query("SELECT * FROM runs ORDER BY ts DESC LIMIT 10", con)
    st.subheader("Recent Runs")
    st.dataframe(runs)
    con.close()

st.caption("© 2025 Spencer King | Data Science & Clinical Systems")
