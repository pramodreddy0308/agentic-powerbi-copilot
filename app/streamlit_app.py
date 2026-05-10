import streamlit as st
from orchestrator import AgentOrchestrator

st.set_page_config(page_title="Agentic Analytics", layout="wide")

st.title("Agentic Analytics: Power BI Orchestration")
st.markdown("Use this UI to orchestrate data profiling, semantic modeling, DAX creation, and PBIP export.")

with st.sidebar:
    st.header("Inputs")
    business_problem = st.text_area("Business problem description", height=120)
    kpis = st.text_input("Key KPIs (comma separated)")
    dimensions = st.text_input("Important dimensions (comma separated)")
    data_path = st.text_input("Data source path or connection string")
    start = st.button("Start orchestration")

if start:
    orchestrator = AgentOrchestrator()
    result = orchestrator.run(
        business_problem=business_problem,
        kpis=kpis,
        dimensions=dimensions,
        data_source=data_path,
    )
    st.success("Orchestration completed")
    st.json(result)
