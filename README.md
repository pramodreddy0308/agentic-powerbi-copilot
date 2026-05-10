# Agentic Analytics

Enterprise-grade autonomous analytics orchestration for Power BI.

This Python-based engine builds semantic models, generates DAX measures, recommends visuals, and produces Power BI analytics artifacts automatically using a modular multi-agent architecture.

---

# Project Overview

Agentic Analytics is an AI-powered analytics engineering platform that orchestrates autonomous workflows to convert raw datasets into semantic analytics intelligence for Power BI.

The system is designed for analytics engineers, BI developers, and data engineering workflows that require automated:

* dataset profiling
* semantic modeling
* relationship inference
* DAX generation
* visual recommendations
* storytelling insights
* Power BI orchestration

without manual report engineering.

---

# Key Features

* Multi-agent orchestration for profiling, semantic modeling, relationships, DAX, visuals, and PBIP export
* Automatic Power BI Desktop launch support
* Semantic model export via TMDL generation
* Automated report metadata and storytelling generation
* Enterprise-style layout and theme generation
* Reusable modular architecture using Python and Pathlib
* Dataset sample support: `data/Retail_Analysis.csv`

---

# Implemented Analytics Agents

The platform uses a modular multi-agent orchestration architecture.

## Agents

### ProfilingAgent

* Detects schema, datatypes, nulls, and dataset statistics
* Generates profiling metadata

### SemanticModelAgent

* Builds semantic metadata and model structures
* Identifies dimensions and measures

### RelationshipAgent

* Infers relationships and dimensional structures
* Generates relationship metadata

### DAXAgent

* Generates DAX measures and KPI logic automatically

### VisualAgent

* Recommends report visuals and dashboard layouts
* Generates visual storytelling metadata

### PBIPAgent

* Generates Power BI project artifacts
* Creates PBIP/TMDL export structures

---

# Supporting Engines

### LayoutEngine

* Dynamic dashboard layout generation
* Visual placement orchestration

### ThemeEngine

* Enterprise-style report theming
* Branding and color mapping

### StorytellingEngine

* Executive summary generation
* Narrative insight and KPI storytelling

---

# Architecture

* `orchestrator.py` — pipeline control and workflow execution
* `agents/` — modular agents for analytics tasks
* `pbip_builder.py` — PBIP/TMDL project generation
* `powerbi_launcher.py` — Power BI Desktop detection and launch
* `report_generator.py` — report schema, layout, theme, and visuals
* `layout_engine.py`, `theme_engine.py`, `storytelling_engine.py` — declarative report composition
* `app/` — optional Streamlit UI and FastAPI endpoints

---

# Example Workflow

```text
CSV Dataset
↓
ProfilingAgent
↓
SemanticModelAgent
↓
RelationshipAgent
↓
DAXAgent
↓
VisualAgent
↓
PBIPAgent
↓
Power BI Desktop Launch
```

---

# Folder Structure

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

---

# Tech Stack

## Languages & Frameworks

* Python 3.x
* pandas
* pathlib
* Power BI Desktop automation
* Streamlit (optional UI)
* FastAPI (optional API)

## Architecture

* Multi-agent orchestration
* Shared state execution
* Metadata-driven analytics
* Semantic model automation
* AI-assisted report intelligence

---

# Run Instructions

## 1. Create a Python virtual environment

```bash
python -m venv .venv
```

### macOS/Linux

```bash
source .venv/bin/activate
```

### Windows

```bash
.\.venv\Scripts\activate
```

---

## 2. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 3. Run the pipeline

```bash
python run_pipeline.py
```

---

## 4. Confirm generated outputs

Generated artifacts are written under:

```text
outputs/
```

---

# Optional

## Run the Streamlit UI

```bash
streamlit run app/streamlit_app.py
```

## Run the API server

```bash
uvicorn app.api:app --reload
```

---

# Dataset Example

This project can process CSV datasets under:

```text
data/
```

Included sample dataset:

```text
data/Retail_Analysis.csv
```

Replace or extend datasets to generate new analytics outputs.

---

# Current Limitation

The project currently generates Power BI PBIP artifacts programmatically.

Microsoft PBIP internal schemas and URI structures are partially undocumented and version-sensitive, which creates compatibility limitations for fully autonomous native PBIP rendering.

The core orchestration, semantic modeling, DAX generation, and analytics intelligence pipeline are fully functional, while PBIP compatibility remains an ongoing enhancement area.

This project is therefore positioned primarily as:

* AI-powered analytics orchestration
* semantic intelligence automation
* Power BI analytics engineering

rather than complete reverse-engineering of proprietary Power BI internals.

---

# Future Enhancements

* Add enterprise database connectors
* Add SQL and cloud warehouse support
* Integrate Fabric and Power BI Service workflows
* Add Natural Language Querying (NLQ)
* Add RAG business glossary support
* Add KPI anomaly detection
* Add CI/CD validation pipelines
* Add report optimization workflows
* Add advanced analytics recommendations

---

# Portfolio Positioning

This project demonstrates:

* AI Engineering
* Analytics Engineering
* Data Engineering
* Power BI Automation
* Semantic Modeling
* Multi-agent orchestration

## Notes

This project is positioned as an AI Engineering and Analytics Engineering portfolio project focused on autonomous analytics orchestration, semantic modeling, DAX generation, and backend data automation rather than frontend or full-stack application development.
