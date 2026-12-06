from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class HarborPolicyCheck:
    has_task_toml: bool
    has_instruction_md: bool
    has_dockerfile: bool
    pins_baseline_commit: bool
    no_solution_leakage_in_dockerfile: bool
    has_executable_solve_sh: bool
    has_executable_test_sh: bool
    writes_reward_txt: bool
    has_canary_guid: bool

    @property
    def passed(self) -> bool:
        return all(
            [
                self.has_task_toml,
                self.has_instruction_md,
                self.has_dockerfile,
                self.pins_baseline_commit,
                self.no_solution_leakage_in_dockerfile,
                self.has_executable_solve_sh,
                self.has_executable_test_sh,
                self.writes_reward_txt,
                self.has_canary_guid,
            ]
        )

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["passed"] = self.passed
        return d


@dataclass
class ValidationResult:
    task_id: str
    harbor_policy_passed: bool
    nop_baseline_failed: bool
    oracle_solution_passed: bool
    passed_tests: int
    total_tests: int
    duration_ms: float
    is_valid: bool
    policy_details: HarborPolicyCheck
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "task_id": self.task_id,
            "harbor_policy_passed": self.harbor_policy_passed,
            "nop_baseline_failed": self.nop_baseline_failed,
            "oracle_solution_passed": self.oracle_solution_passed,
            "passed_tests": self.passed_tests,
            "total_tests": self.total_tests,
            "duration_ms": self.duration_ms,
            "is_valid": self.is_valid,
            "policy_details": self.policy_details.to_dict(),
            "error": self.error,
        }


@dataclass
class HarborTaskPackage:
    task_id: str
    family: str
    difficulty: str
    target_repo: str
    baseline_commit: str
    title: str
    task_toml: str
    instruction_md: str
    dockerfile: str
    solve_sh: str
    test_sh: str
    test_outputs_py: str
    # Local verification helpers (used by local Python harness; not leaked into Dockerfile)
    local_module_name: str
    local_oracle_py: str
    parameters: dict[str, Any] = field(default_factory=dict)
    sha256: str = ""
    validation: ValidationResult | None = None

    def to_record(self) -> dict[str, Any]:
        return {
            "task_id": self.task_id,
            "family": self.family,
            "difficulty": self.difficulty,
            "target_repo": self.target_repo,
            "baseline_commit": self.baseline_commit,
            "title": self.title,
            "parameters": self.parameters,
            "sha256": self.sha256,
            "validation": self.validation.to_dict() if self.validation else None,
        }
