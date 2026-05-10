import json
import math
import traceback
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Union

import pandas as pd

from agents.dax_agent import DAXAgent
from agents.pbip_agent import PBIPAgent
from agents.profiling_agent import ProfilingAgent
from agents.relationship_agent import RelationshipAgent
from agents.semantic_model_agent import SemanticModelAgent
from agents.visual_agent import VisualAgent
from execution_logger import ExecutionLogger
from memory_store import MemoryStore
from shared_state import SharedState


@dataclass
class LangGraphNode:
    name: str
    handler: Callable[[SharedState], Any]
    input_keys: List[str] = field(default_factory=list)
    output_keys: List[str] = field(default_factory=list)
    retry_policy: int = 2
    description: str = ""


@dataclass
class LangGraphWorkflow:
    name: str
    nodes: List[LangGraphNode] = field(default_factory=list)

    def add_node(self, node: LangGraphNode):
        self.nodes.append(node)

    def execute(self, shared_state: SharedState, logger: ExecutionLogger):
        for node in self.nodes:
            logger.log_event(
                "agent_route",
                f"Routing to agent {node.name}",
                {"input_keys": node.input_keys, "output_keys": node.output_keys},
            )
            self._execute_node(node, shared_state, logger)

    def _execute_node(self, node: LangGraphNode, shared_state: SharedState, logger: ExecutionLogger):
        attempt = 0
        while attempt <= node.retry_policy:
            attempt += 1
            start = datetime.utcnow()
            try:
                result = node.handler(shared_state)
                duration = (datetime.utcnow() - start).total_seconds()
                logger.log_agent(
                    agent_name=node.name,
                    status="SUCCESS",
                    duration=duration,
                    attempt=attempt,
                    input_keys=node.input_keys,
                    output_keys=node.output_keys,
                )
                shared_state.set_agent_status(node.name, "SUCCESS", {"attempt": attempt})
                if result is not None and isinstance(result, dict):
                    for key, value in result.items():
                        shared_state.add_artifact(key, value)
                return
            except Exception as exc:
                duration = (datetime.utcnow() - start).total_seconds()
                error_payload = traceback.format_exc()
                logger.log_agent(
                    agent_name=node.name,
                    status="FAILURE",
                    duration=duration,
                    attempt=attempt,
                    input_keys=node.input_keys,
                    output_keys=node.output_keys,
                    error=str(exc),
                )
                shared_state.append_error(str(exc), node.name)
                shared_state.set_agent_status(node.name, "ERROR", {"attempt": attempt, "error": str(exc)})
                if attempt > node.retry_policy:
                    logger.log_event(
                        "agent_failure",
                        f"Agent {node.name} failed after {attempt} attempts",
                        {"error": str(exc)},
                    )
                    raise
                logger.log_event(
                    "agent_retry",
                    f"Retrying agent {node.name} (attempt {attempt}/{node.retry_policy})",
                    {"error": str(exc)},
                )


class AgentOrchestrator:
    def __init__(self, log_path: Union[str, Path] = "outputs/logs", memory_path: Union[str, Path] = "outputs/memory"):
        self.logger = ExecutionLogger(log_path)
        self.memory_store = MemoryStore(memory_path)
        self.workflow = LangGraphWorkflow(name="AgenticAnalyticsPipeline")
        self._build_default_pipeline()

    def _build_default_pipeline(self):
        self.workflow.add_node(
            LangGraphNode(
                name="ProfilingAgent",
                handler=self._run_profiling,
                input_keys=["data_context"],
                output_keys=["profile"],
                description="Create profile metadata for each source table",
            )
        )
        self.workflow.add_node(
            LangGraphNode(
                name="SemanticModelAgent",
                handler=self._run_semantic_model,
                input_keys=["profile"],
                output_keys=["semantic_model"],
                description="Build semantic model and dimensional structure",
            )
        )
        self.workflow.add_node(
            LangGraphNode(
                name="RelationshipAgent",
                handler=self._run_relationships,
                input_keys=["semantic_model"],
                output_keys=["relationships"],
                description="Discover relationships and validation patterns",
            )
        )
        self.workflow.add_node(
            LangGraphNode(
                name="DAXAgent",
                handler=self._run_dax,
                input_keys=["semantic_model"],
                output_keys=["dax"],
                description="Generate DAX expressions and reusable measure patterns",
            )
        )
        self.workflow.add_node(
            LangGraphNode(
                name="VisualAgent",
                handler=self._run_visuals,
                input_keys=["profile", "semantic_model", "relationships", "dax"],
                output_keys=["visuals"],
                description="Recommend visuals and report layout suggestions",
            )
        )
        self.workflow.add_node(
            LangGraphNode(
                name="PBIPAgent",
                handler=self._run_pbip,
                input_keys=["semantic_model", "visuals", "dax"],
                output_keys=["pbip"],
                description="Persist PBIP/TMDL artifacts and metadata exports",
            )
        )

    def register_plugin_agent(
        self,
        name: str,
        handler: Callable[[SharedState], Any],
        input_keys: Optional[List[str]] = None,
        output_keys: Optional[List[str]] = None,
        retry_policy: int = 2,
        description: str = "",
    ):
        self.workflow.add_node(
            LangGraphNode(
                name=name,
                handler=handler,
                input_keys=input_keys or [],
                output_keys=output_keys or [],
                retry_policy=retry_policy,
                description=description,
            )
        )

    def get_pipeline_health(self) -> Dict[str, Any]:
        errors = self.logger.metrics.get("errors", [])
        status = "HEALTHY" if not errors else "DEGRADED"
        return {
            "status": status,
            "agent_count": len(self.workflow.nodes),
            "error_count": len(errors),
        }

    def execute(self, input_sources: Union[str, Path, pd.DataFrame, Iterable[Union[str, Path, pd.DataFrame]]]):
        self.logger.start_pipeline()
        run_id = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
        shared_state = SharedState(
            run_id=run_id,
            data_context={},
            memory_context=self.memory_store.load_memory(),
        )

        summary: Dict[str, Any] = {}
        try:
            data_context = self._load_data_context(input_sources)
            shared_state.data_context = data_context
            self._register_schemas(shared_state)
            self.logger.log_event(
                "pipeline_start",
                "Pipeline execution started",
                {"run_id": run_id, "tables": list(data_context.keys())},
            )
            self.workflow.execute(shared_state, self.logger)
            shared_state.finalize("SUCCESS")
            self.logger.end_pipeline("SUCCESS")
            summary = self._build_summary(shared_state)
        except Exception as exc:
            self.logger.log_event(
                "pipeline_error",
                "Pipeline execution failed",
                {"error": str(exc), "traceback": traceback.format_exc()},
            )
            shared_state.append_error(str(exc))
            shared_state.finalize("FAILURE")
            self.logger.end_pipeline("FAILURE")
            summary = self._build_summary(shared_state)
        finally:
            self._persist_results(shared_state)
        return summary

    def _load_data_context(self, input_sources):
        if isinstance(input_sources, (str, Path)):
            input_sources = [input_sources]

        if isinstance(input_sources, pd.DataFrame):
            return {"MainTable": input_sources.copy()}

        data_context: Dict[str, pd.DataFrame] = {}
        for index, source in enumerate(input_sources, start=1):
            if isinstance(source, pd.DataFrame):
                key = f"Table{index}"
                data_context[key] = source.copy()
                continue

            path = Path(source)
            if not path.exists():
                raise FileNotFoundError(f"Input source not found: {path}")

            if path.suffix.lower() in [".csv", ".txt"]:
                df = pd.read_csv(path, encoding="latin1")
            elif path.suffix.lower() in [".xls", ".xlsx"]:
                df = pd.read_excel(path)
            else:
                raise ValueError(f"Unsupported file type: {path.suffix}")

            data_context[path.stem] = df
        return data_context

    def _register_schemas(self, shared_state: SharedState):
        for table_name, df in shared_state.data_context.items():
            schema = {
                "table_name": table_name,
                "columns": [],
                "row_count": len(df),
            }
            for col in df.columns:
                dtype = str(df[col].dtype)
                schema["columns"].append(
                    {
                        "column_name": col,
                        "dtype": dtype,
                        "nullable": bool(df[col].isnull().any()),
                        "cardinality": int(df[col].nunique(dropna=True)),
                    }
                )
            shared_state.update_schema(table_name, schema)
            self.memory_store.append(
                "schema_patterns",
                {"table_name": table_name, "schema": schema},
            )

    def _run_profiling(self, shared_state: SharedState):
        profiler = ProfilingAgent()
        profile = profiler.profile(shared_state.data_context)
        shared_state.add_memory_pattern("semantic_context", {"profile_snapshot": profile})
        return {"profile": profile}

    def _run_semantic_model(self, shared_state: SharedState):
        semantic_agent = SemanticModelAgent()
        semantic_model = semantic_agent.generate(shared_state.artifacts.get("profile", {}))
        shared_state.add_memory_pattern("semantic_context", {"semantic_model": semantic_model})
        return {"semantic_model": semantic_model}

    def _run_relationships(self, shared_state: SharedState):
        relationship_agent = RelationshipAgent()
        relationships = relationship_agent.discover(shared_state.artifacts.get("semantic_model", {}))
        shared_state.add_memory_pattern("schema_patterns", {"relationships": relationships})
        return {"relationships": relationships}

    def _run_dax(self, shared_state: SharedState):
        dax_agent = DAXAgent()
        dax = dax_agent.generate(shared_state.artifacts.get("semantic_model", {}))
        shared_state.add_memory_pattern("dax_patterns", dax)
        return {"dax": dax}

    def _run_visuals(self, shared_state: SharedState):
        visual_agent = VisualAgent()
        visuals = visual_agent.recommend(
            shared_state.artifacts.get("profile", {}),
            shared_state.artifacts.get("semantic_model", {}),
            shared_state.artifacts.get("relationships", {}),
            shared_state.artifacts.get("dax", {}),
        )
        shared_state.add_memory_pattern("visual_recommendations", visuals)
        return {"visuals": visuals}

    def _run_pbip(self, shared_state: SharedState):
        pbip_agent = PBIPAgent()
        try:
            pbip = pbip_agent.generate(
                shared_state.artifacts.get("semantic_model", {}),
                shared_state.artifacts.get("visuals", {}),
                shared_state.artifacts.get("dax", {}),
                profile=shared_state.artifacts.get("profile", {}),
            )
            shared_state.add_memory_pattern("business_logic", {"pbip": pbip})
            return {"pbip": pbip}
        except Exception:
            print("\n========== PBIP FULL TRACEBACK ==========")
            traceback.print_exc()
            attempted_root = pbip_agent.builder.output_path
            print("\nPBIP build attempt root:", attempted_root)
            checks = [
                attempted_root / "report.pbip",
                attempted_root / "definition.pbir",
                attempted_root / "Report" / "report.json",
                attempted_root / "SemanticModel" / "model.tmdl",
            ]
            for path in checks:
                print(f"  {path}: {path.exists()}")
            raise

    def _persist_results(self, shared_state: SharedState):
        output_dir = Path("outputs")
        output_dir.mkdir(parents=True, exist_ok=True)

        self.logger.save()
        self.logger.save_summary()

        state_path = output_dir / f"shared_state_{shared_state.run_id}.json"
        shared_state.save(state_path)

        artifacts_dir = output_dir / "artifacts"
        artifacts_dir.mkdir(parents=True, exist_ok=True)

        for artifact_name, artifact_value in shared_state.artifacts.items():
            artifact_file = artifacts_dir / f"{artifact_name}.json"
            artifact_file.write_text(json.dumps(artifact_value, indent=2, default=str))

    def _build_summary(self, shared_state: SharedState) -> Dict[str, Any]:
        generated_outputs = [f"outputs/artifacts/{name}.json" for name in shared_state.artifacts.keys()]
        pbip_project_path = None
        pbip_artifact = shared_state.artifacts.get("pbip")
        if isinstance(pbip_artifact, dict):
            pbip_project_path = pbip_artifact.get("entry_file") or pbip_artifact.get("project_root")
            if pbip_project_path:
                generated_outputs.append(pbip_project_path)

        summary = {
            "pipeline_status": shared_state.execution_context["status"],
            "agents_executed": [
                {
                    "agent_name": entry["agent_name"],
                    "status": entry["status"],
                    "timestamp": entry["timestamp"],
                }
                for entry in shared_state.agent_history
            ],
            "execution_time_seconds": self.logger.metrics.get("duration_seconds", 0),
            "generated_outputs": generated_outputs,
        }

        if pbip_project_path:
            summary["pbip_project_path"] = pbip_project_path

        return {"execution_summary": summary}
