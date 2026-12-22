from importlib.metadata import version
from typing import Annotated

import typer

app = typer.Typer(add_completion=False)


@app.command()
def main(
    show_version: Annotated[
        bool, typer.Option("--version", help="Show version.")
    ] = False,
    debug: Annotated[bool, typer.Option("--debug", help="Enable debug mode.")] = False,
) -> None:
    """SkillGuard scaffold. Scanning is unavailable."""
    if show_version:
        typer.echo(f"skillguard {version('skillguard')}")
    elif debug:
        typer.echo("Debug mode is enabled.")
    else:
        typer.echo("Use skillguard --help for available options.")
