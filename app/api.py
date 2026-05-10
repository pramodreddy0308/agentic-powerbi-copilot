from fastapi import FastAPI
import pandas as pd

from agents.profiling_agent import ProfilingAgent

app = FastAPI(
    title="Agentic Analytics API"
)


@app.get("/")
def home():
    return {
        "status": "running"
    }


@app.get("/profile")
def profile_data():

    df = pd.read_csv(
        "Retail_Analysis.csv"
    )

    profiler = ProfilingAgent()

    result = profiler.profile({
        "RetailSales": df
    })

    return result
