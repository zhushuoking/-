#!/usr/bin/env python3
"""E01 design-stage integrity checks (Python stdlib only; not engine tests).

S01 has not created npm scripts yet. This validator checks that the committed
design vectors are valid JSON and that the Markdown design has unique case IDs,
required coverage anchors, and only known feedback decisions.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
DESIGN = BASE / "E01_TEST_DESIGN.md"
FEEDBACK = BASE / "E01_DESIGN_FEEDBACK.md"
VECTORS = BASE / "fixtures" / "E01_VECTORS.json"

ALLOWED_STATUSES = {
    "deterministic-design",
    "golden-pending-S01",
    "baseline-pending-decision",
}
REQUIRED_ANCHORS = {
    "ROLE-01",
    "ROLE-03",
    "HERO-02",
    "HERO-03",
    "HERO-06",
    "RNG-01",
    "RNG-04",
    "DECK-01",
    "DECK-07",
    "DECK-08",
    "DECK-09",
    "DECK-11",
    "TURN-02",
    "TURN-03",
    "TURN-07",
    "ORDER-01",
    "ORDER-02",
    "ORDER-03",
    "ORDER-04",
    "DISCARD-01",
    "DISCARD-05",
    "VIEW-01",
    "VIEW-03",
}


def main() -> int:
    errors: list[str] = []
    for path in (DESIGN, FEEDBACK, VECTORS):
        if not path.is_file():
            errors.append(f"missing file: {path.relative_to(BASE)}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1

    design = DESIGN.read_text(encoding="utf-8")
    feedback = FEEDBACK.read_text(encoding="utf-8")
    fixtures = json.loads(VECTORS.read_text(encoding="utf-8"))

    vectors = fixtures.get("vectors", [])
    vector_ids = [vector.get("id") for vector in vectors]
    duplicates = [key for key, count in Counter(vector_ids).items() if count > 1 or not key]
    if duplicates:
        errors.append(f"invalid/duplicate vector ids: {duplicates}")
    for vector in vectors:
        status = vector.get("status")
        if status not in ALLOWED_STATUSES:
            errors.append(f"{vector.get('id')}: unknown status {status!r}")
        if not vector.get("categories"):
            errors.append(f"{vector.get('id')}: categories missing")
        if not any(key in vector for key in ("input", "invalidInputs", "cases", "sequence", "precondition")):
            errors.append(f"{vector.get('id')}: no input/construction description")

    case_ids = re.findall(
        r"^\| ((?:ROLE|HERO|RNG|DECK|TURN|ORDER|DISCARD|VIEW|ERR)-\d+) \|",
        design,
        re.MULTILINE,
    )
    duplicated_cases = [key for key, count in Counter(case_ids).items() if count > 1]
    if duplicated_cases:
        errors.append(f"duplicate design case ids: {duplicated_cases}")
    missing_anchors = sorted(REQUIRED_ANCHORS - set(case_ids))
    if missing_anchors:
        errors.append(f"missing required coverage anchors: {missing_anchors}")

    # Every JSON vector's base case id should exist in the Markdown case matrix.
    case_set = set(case_ids)
    for vector_id in vector_ids:
        match = re.match(r"((?:ROLE|HERO|RNG|DECK|TURN|ORDER|DISCARD|VIEW|ERR)-\d+)", str(vector_id))
        base = match.group(1) if match else ""
        if base not in case_set:
            errors.append(f"vector {vector_id} has no matching Markdown case id")

    defined_decisions = set(re.findall(r"^### (D\d{2})\b", feedback, re.MULTILINE))
    referenced = set(re.findall(r"\bD\d{2}\b", design + "\n" + json.dumps(fixtures, ensure_ascii=False)))
    unknown = sorted(referenced - defined_decisions)
    if unknown:
        errors.append(f"design references undefined decisions: {unknown}")

    if errors:
        print("E01 design validation FAILED:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    sections = Counter(case.split("-", 1)[0] for case in case_ids)
    print(f"E01 design validation PASS")
    print(f"Markdown case rows: {len(case_ids)} unique")
    print("Cases by section: " + ", ".join(f"{key}={sections[key]}" for key in sorted(sections)))
    print(f"Machine-readable vectors: {len(vector_ids)} unique")

    statuses = Counter(vector["status"] for vector in vectors)
    print("Vector status: " + ", ".join(f"{key}={statuses[key]}" for key in sorted(statuses)))
    print(f"Decision records: {len(defined_decisions)} ({', '.join(sorted(defined_decisions))})")
    print("Scope: design integrity only; engine Vitest/typecheck/build are not run before S01.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
