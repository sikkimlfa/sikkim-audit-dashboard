#!/usr/bin/env python3
"""Sanity-check the dashboard site and its data inputs (stdlib only).

Verifies that:
- index.html exists at the repo root;
- every local fetch()/src/href target referenced by index.html exists
  (external CDN URLs are skipped);
- the processed JSON datasets parse and are non-empty lists
  (financial_statements.json / audit_discrepancies.json) and the raw
  whitelist (annual_audit_plan_2026.json) parses as a list.
Minimum counts are env-parameterised: CHECK_MIN_RECORDS (default 1).

Usage: python3 scripts/check_site.py [repo-root]
Exit code 0 = all checks passed, 1 = at least one check failed.
"""

import json
import os
import re
import sys
from pathlib import Path

DATASETS = [
    ("data/processed/financial_statements.json", "CHECK_MIN_RECORDS"),
    ("data/processed/audit_discrepancies.json", "CHECK_MIN_RECORDS"),
    ("data/raw/annual_audit_plan_2026.json", "CHECK_MIN_RECORDS"),
]


def main() -> int:
    if len(sys.argv) > 1:
        root = Path(sys.argv[1])
    else:
        root = Path(__file__).resolve().parent.parent
    failures = []

    index = root / "index.html"
    if not index.is_file():
        failures.append("missing index.html at repo root")
    else:
        html = index.read_text(encoding="utf-8", errors="replace")
        refs = set()
        refs.update(re.findall(r"fetch\(\s*['\"]([^'\"]+)['\"]", html))
        refs.update(re.findall(r'(?:src|href)="([^"]+)"', html))
        for ref in sorted(refs):
            if ref.startswith(("http://", "https://", "//", "#", "mailto:", "data:")):
                continue
            target = (root / ref.split("#")[0].split("?")[0])
            if not target.exists():
                failures.append(f"index.html references missing local file: {ref}")

    min_records = int(os.environ.get("CHECK_MIN_RECORDS", "1"))
    for rel, _env in DATASETS:
        path = root / rel
        if not path.is_file():
            failures.append(f"missing dataset: {rel}")
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            failures.append(f"{rel} is not valid JSON: {exc}")
            continue
        if not isinstance(data, list):
            failures.append(f"{rel} must be a JSON list, got {type(data).__name__}")
        elif len(data) < min_records:
            failures.append(f"{rel} has {len(data)} records, expected >= {min_records}")
        else:
            print(f"OK: {rel} ({len(data)} records)")

    if failures:
        print("SITE CHECK FAILED:")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("OK: dashboard site passed all checks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
