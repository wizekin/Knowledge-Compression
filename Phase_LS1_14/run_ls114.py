""""Build OEWN and run the LS-1.14 semantic-network production evaluation."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from Phase_LS1.run_ls1 import run as build_lexicon
from Phase_LS1_14.build_semantic_network import build_report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("Phase_LS1_14/output"))
    parser.add_argument("--conformance-sample", type=int, default=1500)
    args = parser.parse_args()
    build_lexicon()
    report = build_report(
        Path("Phase_LS1/output/lexicon.sqlite"),
        args.output_dir,
        require_official_source=True,
        conformance_sample=args.conformance_sample,
    )
    print({
        "status": report["status"],
        "counts": report["counts"],
        "retrieval_conformance": report["retrieval_conformance"],
    })


if __name__ == "__main__":
    main()
