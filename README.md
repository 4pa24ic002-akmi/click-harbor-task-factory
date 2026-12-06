# Click-Harbor Coding Task Factory

Automated, deterministic pipeline for generating **Harbor v0.25.x**-compliant containerized software-engineering evaluation tasks on **`pallets/click`** (pinned at verified commit `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`), built for the **Innodata AI Hackathon**.

## Standardized Harbor v0.25.x Task Architecture
Every generated task under `output/tasks/<task_id>/` conforms to Harbor's specification:
```text
<task_id>/
├── task.toml              # Harbor v1.0 config, timeouts, resource limits, canary GUID
├── instruction.md         # Agent-facing feature specification (zero test leakage)
├── environment/
│   └── Dockerfile         # Clones pallets/click at verified commit cf19179e..., installs pytest
├── solution/
│   └── solve.sh           # Reference oracle patch
└── tests/
    ├── test.sh            # Executes pytest and writes 1 or 0 to /logs/verifier/reward.txt
    └── test_outputs.py    # Automated behavioral & edge-case test suite
```

## 4 Parameterized Feature-Development Families
1. `click_duration_param`: Human-readable `DurationParamType` (`ms`/`s`/`m`/`h`) with configurable bounds.
2. `click_aliased_group`: `AliasedGroup(click.Group)` with explicit aliases and ambiguity-safe prefix matching.
3. `click_json_help`: `format_help_json` structured CLI schema introspector.
4. `click_envvar_prefix`: `PrefixedGroup(click.Group)` automatic `PREFIX_CMD_OPT` envvar derivation.

## Quickstart
```bash
# 1. Run factory unit tests
python3 -m unittest discover -s tests -v

# 2. Generate 8 Harbor v0.25.x task packages + validation evidence
python3 main.py generate --count 8 --seed 42 --verify --out output

# 3. (With Docker + Harbor 0.25.x installed) Run nop vs oracle verification
pip install "harbor==0.25.0"
bash scripts/run_harbor_eval.sh output/tasks/click_duration_param_001
```
