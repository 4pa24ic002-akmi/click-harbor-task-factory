import unittest
import click
from click.testing import CliRunner

try:
    from click.ext_duration import DurationParamType
except ImportError:
    from ext_duration import DurationParamType


class TestDurationParamType(unittest.TestCase):
    def test_valid_units_and_cli_runner(self):
        @click.command()
        @click.option("--timeout", type=DurationParamType(), required=True)
        def cmd(timeout):
            click.echo(f"timeout={timeout}")

        runner = CliRunner()
        res = runner.invoke(cmd, ["--timeout", "1m"])
        self.assertEqual(res.exit_code, 0)
        self.assertIn("timeout=60.0", res.output)

    def test_bounds_and_invalid_unit_rejected(self):
        pt = DurationParamType(min_seconds=1.0, max_seconds=300.0)
        with self.assertRaises(click.BadParameter):
            pt.convert("bad-duration", None, None)
        with self.assertRaises(click.BadParameter):
            pt.convert("400.0s", None, None)

    def test_milliseconds_parsing(self):
        pt = DurationParamType(min_seconds=0.0, max_seconds=60.0)
        self.assertAlmostEqual(pt.convert("500ms", None, None), 0.5)


if __name__ == "__main__":
    unittest.main()
