#!/usr/bin/env python3
"""Perform dependency-free structural checks on an evidence ledger JSON file."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file")
    args = p.parse_args()
    try:
        data = json.loads(Path(args.file).read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    errors: list[str] = []
    identity = data.get("identity", {})
    anchors = identity.get("anchors", [])
    if not identity.get("input_name"):
        errors.append("identity.input_name is required")
    if not identity.get("input_institution"):
        errors.append("identity.input_institution is required")
    if not isinstance(anchors, list) or len(anchors) < 2:
        errors.append("identity.anchors must contain at least two anchors")
    try:
        date.fromisoformat(data.get("accessed_on", ""))
    except ValueError:
        errors.append("accessed_on must be YYYY-MM-DD")

    facts = data.get("facts")
    if not isinstance(facts, list) or not facts:
        errors.append("facts must be a non-empty array")
    else:
        for i, fact in enumerate(facts):
            prefix = f"facts[{i}]"
            for key in ("field", "value", "url", "source_grade", "evidence_type"):
                if not fact.get(key):
                    errors.append(f"{prefix}.{key} is required")
            if fact.get("source_grade") not in {"A", "B", "C", "D"}:
                errors.append(f"{prefix}.source_grade must be A/B/C/D")
            if fact.get("evidence_type") not in {"direct", "corroborating", "conflicting"}:
                errors.append(f"{prefix}.evidence_type is invalid")
            parsed = urlparse(fact.get("url", ""))
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                errors.append(f"{prefix}.url must be an http(s) URL")

    if errors:
        print("ERROR:", file=sys.stderr)
        for item in errors:
            print(f"- {item}", file=sys.stderr)
        return 3
    print(f"OK: {len(facts)} evidence facts; {len(anchors)} identity anchors")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
