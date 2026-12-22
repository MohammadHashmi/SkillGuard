# SkillGuard

S0 is a Python CLI scaffold. It shows help and version information.
Scanning is unavailable.

## Windows setup

Use Python 3.12 or newer. From the project root in PowerShell, run the
following after approving package downloads. Substitute your installed
Python version for 3.13 if needed.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\skillguard.exe --help
.\.venv\Scripts\skillguard.exe --version
```

The editable install exposes the package under `src/` and creates the
`skillguard` launcher in the environment. Source edits take effect directly.
Repeat the install after changing dependencies or entry points.

## Checks

Run these from the root without activating the environment.

```powershell
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m mypy src
.\.venv\Scripts\python.exe -m pytest
```

With the environment activated and Make installed, `make check` runs
the same checks in order and stops on failure.

Keep secrets and untrusted datasets outside the checkout. Git ignore
rules only reduce accidental staging.
