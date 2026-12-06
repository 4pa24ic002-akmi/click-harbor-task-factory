from __future__ import annotations

import argparse
import json
from pathlib import Path

from factory import TaskFactory, TaskValidator, export_tasks


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Coding Task Factory — Synthetic benchmark generator & verifier for AI coding systems."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="Generate and verify synthetic coding tasks")
    gen.add_argument("--count", type=int, default=12, help="Number of tasks to generate")
    gen.add_argument("--seed", type=int, default=42, help="Deterministic random seed")
    gen.add_argument("--out", type=Path, default=Path("output"), help="Output directory")
    gen.add_argument("--verify", action="store_true", help="Run 3-stage validation harness")

    args = parser.parse_args()

    if args.command == "generate":
        factory = TaskFactory(seed=args.seed)
        tasks = factory.generate(count=args.count)
        if args.verify:
            validator = TaskValidator()
            for task in tasks:
                validator.validate(task)
        summary = export_tasks(tasks, args.out)
        print(json.dumps({k: v for k, v in summary.items() if k != "results"}, indent=2))
        if args.verify and summary["verified_valid_tasks"] != summary["total_tasks"]:
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
