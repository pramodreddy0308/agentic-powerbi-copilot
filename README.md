# Agentic Analytics

Enterprise-grade autonomous analytics orchestration for Power BI.
This Python-based engine builds semantic models, generates DAX measures, recommends visuals, and produces Power BI project artifacts automatically.

## Project Overview

Agentic Analytics is an AI-powered analytics engineering platform that orchestrates multi-agent workflows to convert raw datasets into a complete Power BI semantic report.
The system is designed for analytics and data engineering professionals who want automated data modeling, measure generation, and report export without manual Power BI authoring.

## Key Features

- Multi-agent orchestration for profiling, semantic modeling, relationships, DAX, visuals, and PBIP export
- Automatic Power BI Desktop launch with generated `outputs/pbip/report.pbip`
- Semantic model export via TMDL and report metadata generation
- Reusable architecture built with Python, Pathlib, and enterprise-grade file handling
- Dataset sample support: `data/Retail_Analysis.csv`

## Architecture

- `orchestrator.py` — pipeline control and workflow execution
- `agents/` — modular agents for analytics tasks
- `pbip_builder.py` — PBIP/TMDL project generation
- `powerbi_launcher.py` — Power BI Desktop detection and launch
- `report_generator.py` — report schema, layout, theme, and visuals
- `layout_engine.py`, `theme_engine.py`, `storytelling_engine.py` — declarative report composition
- `app/` — optional Streamlit UI and FastAPI endpoints

## Folder Structure

```text
Agentic_Analytics/
├── agents/                # modular analytics and model agents
├── app/                   # optional UI and API components
├── connectors/            # data loading utilities
├── data/                  # sample dataset(s)
├── outputs/               # generated artifacts (ignored by git)
├── pbip/                  # generated Power BI projects (ignored by git)
├── README.md
├── requirements.txt
├── run_pipeline.py        # main pipeline entrypoint
└── *.py                   # core orchestration and generation modules
```

## Tech Stack

- Python 3.x
- pandas
- pathlib
- Power BI Desktop automation
- Streamlit (optional UI)
- FastAPI (optional API)

## Run Instructions

1. Create a Python virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # macOS/Linux
   .\.venv\Scripts\activate  # Windows
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the pipeline with the sample dataset:
   ```bash
   python run_pipeline.py
   ```
4. Confirm generated Power BI artifacts under `outputs/pbip/`.

### Optional

- Run the Streamlit UI:
  ```bash
  streamlit run app/streamlit_app.py
  ```
- Run the API server:
  ```bash
  uvicorn app.api:app --reload
  ```

## Dataset Example

This project can process sample input files under `data/`.
The included example is:

- `data/Retail_Analysis.csv`

Replace or extend the sample dataset with your own CSV files to generate new PBIP reports.

## Future Enhancements

- Add enterprise connectors for databases and cloud storage
- Integrate additional AI/ML model recommendations
- Add test coverage and CI/CD validation
- Extend Power BI automation with parameterized report templates
- Add role-based analytics workflow customization

## Notes

This project is positioned as an AI Engineering / Analytics Engineering portfolio piece focused on backend automation and data model orchestration, not frontend or full-stack development.
