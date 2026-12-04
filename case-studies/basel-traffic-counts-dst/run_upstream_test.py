#!/usr/bin/env python3
"""Run upstream/test_time_columns.py against an etl.py variant, offline.

Copies the variant as etl.py next to the test and to no-op stubs for the
repository's `common` and `dotenv` imports, then runs pytest there.

Usage: python run_upstream_test.py [variant-name]   (default: proposed; pr618_logic = PR #618 unchanged)
"""

import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from dst_check import STUBS  # noqa: E402


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "proposed"
    with tempfile.TemporaryDirectory(prefix=f"pytest_{name}_") as tmp:
        work = Path(tmp)
        for rel, text in STUBS.items():
            (work / rel).parent.mkdir(parents=True, exist_ok=True)
            (work / rel).write_text(text, encoding="utf-8")
        source = HERE / "variants" / f"etl_{name}.py"
        if not source.exists():
            source = HERE / "upstream" / f"etl_{name}.py"
        (work / "etl.py").write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
        (work / "test_time_columns.py").write_text(
            (HERE / "upstream" / "test_time_columns.py").read_text(encoding="utf-8"), encoding="utf-8"
        )
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-rf", "-p", "no:cacheprovider", "test_time_columns.py"], cwd=work
        )
        return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
