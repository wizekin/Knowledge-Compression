"""Reproduce Phase 0.3S migration and structural conformance checks."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parent
sys.path.insert(0,str(ROOT))
from canonical_capsule import canonical_bytes, validate_capsule
from migrate_legacy import migrate

def main():
    cases=[("Phase_0_2/capsule.json","phase0_migrated.json"),
           ("Phase_0_2/capsule_phase02.json","phase02_migrated.json")]
    results=[]
    for source,fixture in cases:
        raw=(REPO/source).read_bytes()
        migrated=migrate(json.loads(raw.decode("utf-8")))
        expected_obj=json.loads((ROOT/"fixtures"/fixture).read_text(encoding="utf-8"))
        expected=canonical_bytes(expected_obj)
        actual=canonical_bytes(migrated)
        if actual!=expected: raise RuntimeError(f"migration vector mismatch: {source}")
        results.append({"source":source,"source_sha256":hashlib.sha256(raw).hexdigest(),
          "fixture":f"fixtures/{fixture}","fixture_sha256":hashlib.sha256(expected).hexdigest(),
          "validation":validate_capsule(migrated)})
    report={"phase":"0.3S","status":"PASS","classification":"STRUCTURAL_VALIDITY_ONLY",
      "migration_vectors":results,"canonical_repeatability":True,
      "semantic_inference":"none; legacy qualifiers and underspecified semantics preserved as unknown/untyped"}
    out=ROOT/"output"/"phase03s_report.json";out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2))
if __name__=="__main__": main()
