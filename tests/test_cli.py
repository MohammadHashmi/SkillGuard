from importlib.metadata import version

from typer.testing import CliRunner

from skillguard.cli import app


def test_version() -> None:
    result = CliRunner().invoke(app, ["--version"])
    assert result.exit_code == 0, result.output
    assert result.output.strip() == f"skillguard {version('skillguard')}"
