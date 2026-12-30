from __future__ import annotations
import argparse
import json
from pathlib import Path
from retrieval_benchmark import run_benchmark

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
OUT = ROOT / "output"


def main():
    parser = argparse.ArgumentParser(description="Run the machine-only Phase 6 retrieval comparison.")
    parser.add_argument("--natural-image", type=Path, default=None,
                        help="Optional natural photograph as non-interlaced 8-bit PNG (RGB/RGBA/grayscale).")
    parser.add_argument("--repeats", type=int, default=25)
    args = parser.parse_args()
    capsules = [
        REPO / "Phase_3/output/capsule.json",
        REPO / "Phase_3/output/structured/capsule.json"
    ]
    for path in capsules:
        if not path.is_file():
            raise SystemExit("MISSING_INPUT:" + str(path))
    OUT.mkdir(exist_ok=True)
    report = run_benchmark(capsules, args.natural_image, args.repeats)
    target = OUT / "phase6_report.json"
    target.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print("REPORT_PATH=" + str(target.relative_to(REPO)))


if __name__ == "__main__":
    main()
