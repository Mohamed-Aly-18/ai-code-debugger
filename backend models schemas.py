from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
import uuid


@dataclass
class DebugRequest:
    code: str
    error: str
    language: str = "python"
    session_id: str = field(default_factory=lambda: str(uuid.uuid4()))


@dataclass
class IterationResult:
    iteration: int
    llm_response: str
    fixed_code: str
    execution_output: str
    execution_error: str
    success: bool
    error_analysis: str = ""
    optimizations: str = ""
    edge_cases: str = ""
    execution_notes: str = ""


@dataclass
class DebugSession:
    session_id: str
    original_code: str
    original_error: str
    language: str
    iterations: list
    final_code: str
    final_output: str
    success: bool
    total_iterations: int
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def to_dict(self):
        return {
            "session_id": self.session_id,
            "original_code": self.original_code,
            "original_error": self.original_error,
            "language": self.language,
            "iterations": [
                {
                    "iteration": it.iteration,
                    "llm_response": it.llm_response,
                    "fixed_code": it.fixed_code,
                    "execution_output": it.execution_output,
                    "execution_error": it.execution_error,
                    "success": it.success,
                    "error_analysis": it.error_analysis,
                    "optimizations": it.optimizations,
                    "edge_cases": it.edge_cases,
                    "execution_notes": it.execution_notes,
                }
                for it in self.iterations
            ],
            "final_code": self.final_code,
            "final_output": self.final_output,
            "success": self.success,
            "total_iterations": self.total_iterations,
            "timestamp": self.timestamp,
        }
