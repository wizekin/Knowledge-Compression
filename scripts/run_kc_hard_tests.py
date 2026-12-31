#!/usr/bin/env python3
"""Decode and execute the frozen KC hard-test archive against this checkout."""
from __future__ import annotations

import base64
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_B64 = ROOT / "tests" / "fixtures" / "kc_hard_tests.zip.b64"
RUNNER = ROOT / "scripts" / "run_hard_tests.py"
OUT = ROOT / "output_test" / "kc-hard-tests"


def main() -> int:
    text = ARCHIVE_B64.read_text(encoding="ascii").strip()
    prefix = "KC_HARD_TESTS_ZIP_BASE64="
    if not text.startswith(prefix):
        raise SystemExit("INVALID_HARD_TEST_ARCHIVE_FIXTURE")
    archive = base64.b64decode(text[len(prefix):], validate=True)

    with tempfile.TemporaryDirectory(prefix="kc-hard-tests-") as temp:
        temp_root = Path(temp)
        with zipfile.ZipFile(__import__("io").BytesIO(archive)) as zf:
            for info in zf.infolist():
                rel = PurePosixPath(info.filename)
                if rel.is_absolute() or ".." in rel.parts:
                    raise SystemExit(f"UNSAFE_ARCHIVE_PATH:{info.filename}")
            zf.extractall(temp_root)

        tests_dir = temp_root / "kc_hard_tests"
        if not tests_dir.is_dir():
            raise SystemExit("HARD_TESTS_DIRECTORY_MISSING")

        env = os.environ.copy()
        env["KC_REPO"] = str(ROOT)
        env.setdefault("KC_LEXICON_DB", str(ROOT / "output_test" / "lexicon.sqlite"))
        env.setdefault("KC_BENCHMARK", str(ROOT / "output_test" / "benchmark" / "benchmark.jsonl"))
        OUT.mkdir(parents=True, exist_ok=True)
        command = [
            sys.executable, str(RUNNER), str(tests_dir),
            str(OUT / "hard-tests.json"), str(OUT / "hard-tests.md"),
        ]
        return subprocess.run(command, cwd=ROOT, env=env, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
