"""Small development-launcher test helper, with no scheduling or aggregation."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
import os
from pathlib import Path
import subprocess
import sys

from tests.platform_support import PROJECT_ROOT


def run_development_tests(
    mode: Sequence[str],
    *,
    suite: Path,
    junit: Path,
    environment_overrides: Mapping[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    """Run the real launcher with collection confined to one generated suite."""
    environment = os.environ.copy()
    if environment_overrides:
        environment.update(environment_overrides)
    # The launcher starts pytest from PROJECT_ROOT. A suite on another drive
    # can otherwise make Windows workers stat unrelated, short-lived Temp entries.
    suite = suite.resolve(strict=True)
    arguments = [
        *mode, "--", f"--rootdir={suite}", f"--confcutdir={suite}",
        str(suite), "--junitxml", str(junit.resolve()),
    ]
    return subprocess.run(
        [sys.executable, str(PROJECT_ROOT / "tools" / "run_tests.py"), *arguments],
        cwd=suite, env=environment, text=True,
        capture_output=True, check=False,
    )
