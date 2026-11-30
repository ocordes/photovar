#!/usr/bin/env python3
"""Bootstrap for photovar.

bin/photovar creates/updates the repository-local virtual environment and then
runs this module with that interpreter. The starter verifies that every module
pinned in requirements.txt is installed with the pinned version before it
imports and runs the main program in src/main.py.

Run this file directly only for debugging; the supported entry point is
./bin/photovar.
"""

from __future__ import annotations

import re
import sys
from importlib import metadata
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"
REQUIREMENTS_FILE = PROJECT_ROOT / "requirements.txt"

# name[extras] == version   (comments are stripped before matching)
_REQUIREMENT_RE = re.compile(
    r"^(?P<name>[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?)"
    r"(?:\[(?P<extras>[^\]]*)\])?"
    r"\s*(?P<op>===|==|=)?\s*(?P<version>[^;,\s]+)?"
    r"\s*(?:;.*)?$"
)


class RequirementError(RuntimeError):
    """requirements.txt is malformed."""


def parse_requirements(path: Path = REQUIREMENTS_FILE) -> list[tuple[str, str]]:
    """Return the ``(name, version)`` pairs pinned in *path*."""
    requirements: list[tuple[str, str]] = []
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        match = _REQUIREMENT_RE.match(line)
        if match is None:
            raise RequirementError(f"{path.name}:{number}: cannot parse requirement {raw!r}")
        name = match.group("name")
        version = match.group("version")
        if version is None:
            raise RequirementError(
                f"{path.name}:{number}: {name} must be pinned with '==' (see AGENTS.md)"
            )
        if match.group("op") not in ("==", "==="):
            raise RequirementError(
                f"{path.name}:{number}: use '==' to pin {name}, not {match.group('op')!r}"
            )
        requirements.append((name, version))
    return requirements


def check_requirements(requirements: list[tuple[str, str]]) -> list[str]:
    """Return a problem description for every requirement that is not satisfied."""
    problems: list[str] = []
    for name, version in requirements:
        try:
            installed = metadata.version(name)
        except metadata.PackageNotFoundError:
            problems.append(f"  - {name}=={version} is not installed")
            continue
        if installed != version:
            problems.append(
                f"  - {name}=={version} is required, but version {installed} is installed"
            )
    return problems


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:]) if argv is None else list(argv)

    try:
        requirements = parse_requirements()
    except (OSError, RequirementError) as exc:
        print(f"photovar: cannot use {REQUIREMENTS_FILE}: {exc}", file=sys.stderr)
        return 2

    problems = check_requirements(requirements)
    if problems:
        print(
            "photovar: required Python modules are missing or have the wrong version:",
            file=sys.stderr,
        )
        print("\n".join(problems), file=sys.stderr)
        print(
            "\nRun ./bin/photovar to install the pinned versions into .venv/ "
            "(see AGENTS.md); if that does not help, remove .venv/ and start again.",
            file=sys.stderr,
        )
        return 1

    sys.path.insert(0, str(SRC_DIR))
    from main import main as run_main

    return int(run_main(argv) or 0)


if __name__ == "__main__":
    raise SystemExit(main())
