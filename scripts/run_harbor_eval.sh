#!/usr/bin/env bash
set -euo pipefail

TASK_DIR="${1:-output/tasks/click_duration_param_001}"

echo "=== Running Harbor v0.25.x Nop Baseline (Expected Reward: 0) ==="
harbor run -p "$TASK_DIR" -a nop --env docker

echo "=== Running Harbor v0.25.x Oracle Solution (Expected Reward: 1) ==="
harbor run -p "$TASK_DIR" -a oracle --env docker
