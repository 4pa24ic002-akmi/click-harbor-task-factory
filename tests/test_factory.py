import tempfile
import unittest
from pathlib import Path

from factory import TaskFactory, TaskValidator, export_tasks


class TestHarborCodingTaskFactory(unittest.TestCase):
    def test_harbor_policy_and_oracle_vs_nop(self):
        pkgs1 = TaskFactory(seed=42).generate(count=4)
        pkgs2 = TaskFactory(seed=42).generate(count=4)
        self.assertEqual([p.sha256 for p in pkgs1], [p.sha256 for p in pkgs2])

        validator = TaskValidator()
        for pkg in pkgs1:
            res = validator.validate(pkg)
            self.assertTrue(res.harbor_policy_passed, f"{pkg.task_id} policy failed")
            self.assertTrue(res.nop_baseline_failed, f"{pkg.task_id} nop baseline passed")
            self.assertTrue(res.oracle_solution_passed, f"{pkg.task_id} oracle failed")
            self.assertTrue(res.is_valid)

    def test_export_harbor_directory_structure(self):
        pkgs = TaskFactory(seed=9).generate(count=4)
        validator = TaskValidator()
        for pkg in pkgs:
            validator.validate(pkg)

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            summary = export_tasks(pkgs, out)
            self.assertEqual(summary["verified_valid_tasks"], 4)
            for pkg in pkgs:
                t_dir = out / "tasks" / pkg.task_id
                self.assertTrue((t_dir / "task.toml").exists())
                self.assertTrue((t_dir / "instruction.md").exists())
                self.assertTrue((t_dir / "environment" / "Dockerfile").exists())
                self.assertTrue((t_dir / "solution" / "solve.sh").exists())
                self.assertTrue((t_dir / "tests" / "test.sh").exists())
                self.assertTrue((t_dir / "tests" / "test_outputs.py").exists())


if __name__ == "__main__":
    unittest.main()
