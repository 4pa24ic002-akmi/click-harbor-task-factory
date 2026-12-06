from __future__ import annotations

import json
import os
from pathlib import Path

from .models import HarborTaskPackage


def _make_executable(path: Path) -> None:
    mode = path.stat().st_mode
    os.chmod(path, mode | 0o111)


def export_tasks(packages: list[HarborTaskPackage], out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    tasks_dir = out_dir / "tasks"
    tasks_dir.mkdir(parents=True, exist_ok=True)

    jsonl_path = out_dir / "dataset.jsonl"
    valid_count = 0
    total_tests = 0

    with jsonl_path.open("w", encoding="utf-8") as jf:
        for pkg in packages:
            t_dir = tasks_dir / pkg.task_id
            env_dir = t_dir / "environment"
            sol_dir = t_dir / "solution"
            tst_dir = t_dir / "tests"
            for d in (t_dir, env_dir, sol_dir, tst_dir):
                d.mkdir(parents=True, exist_ok=True)

            (t_dir / "task.toml").write_text(pkg.task_toml, encoding="utf-8")
            (t_dir / "instruction.md").write_text(pkg.instruction_md, encoding="utf-8")
            (env_dir / "Dockerfile").write_text(pkg.dockerfile, encoding="utf-8")

            solve_path = sol_dir / "solve.sh"
            solve_path.write_text(pkg.solve_sh, encoding="utf-8")
            _make_executable(solve_path)

            test_sh_path = tst_dir / "test.sh"
            test_sh_path.write_text(pkg.test_sh, encoding="utf-8")
            _make_executable(test_sh_path)

            (tst_dir / "test_outputs.py").write_text(pkg.test_outputs_py, encoding="utf-8")

            record = pkg.to_record()
            jf.write(json.dumps(record) + "\n")

            if pkg.validation and pkg.validation.is_valid:
                valid_count += 1
                total_tests += pkg.validation.total_tests

    summary = {
        "target_repo": packages[0].target_repo if packages else "",
        "baseline_commit": packages[0].baseline_commit if packages else "",
        "harbor_version": "0.25.x",
        "total_tasks": len(packages),
        "verified_valid_tasks": valid_count,
        "validation_pass_rate": round((valid_count / len(packages)) * 100.0, 2) if packages else 0.0,
        "total_automated_tests": total_tests,
        "results": [p.validation.to_dict() for p in packages if p.validation],
    }
    (out_dir / "validation_report.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    md_lines = [
        "# Harbor v0.25.x Validation Evidence Report",
        "",
        f"- **Target Repository:** `{summary['target_repo']}`",
        f"- **Baseline Commit:** `{summary['baseline_commit']}`",
        f"- **Total Tasks Generated:** {summary['total_tasks']}",
        f"- **Verified Valid Tasks:** {summary['verified_valid_tasks']} ({summary['validation_pass_rate']}%)",
        f"- **Total Executed Unit Tests:** {summary['total_automated_tests']}",
        "",
        "| Task ID | Family | Difficulty | Harbor Policy | Nop Baseline | Oracle Solution | Tests | Duration (ms) |",
        "| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |",
    ]
    for pkg in packages:
        v = pkg.validation
        if not v:
            continue
        pol = "PASS" if v.harbor_policy_passed else "FAIL"
        nop = "FAIL (0)" if v.nop_baseline_failed else "PASS (bad)"
        ora = "PASS (1)" if v.oracle_solution_passed else "FAIL"
        md_lines.append(
            f"| `{pkg.task_id}` | {pkg.family} | {pkg.difficulty} | {pol} | {nop} | {ora} | {v.passed_tests}/{v.total_tests} | {v.duration_ms} |"
        )
    (out_dir / "validation_report.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return summary
