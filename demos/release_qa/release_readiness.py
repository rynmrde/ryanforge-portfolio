#!/usr/bin/env python3
"""Run lightweight, reproducible release-readiness checks on a local manifest.

This independent demonstration checks required files, required metadata, and
simple secret-marker patterns in a local fixture. It does not inspect external
repositories, services, or credentials.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, asdict
from pathlib import Path

FORBIDDEN_MARKERS = ("API_KEY=", "SECRET=", "PRIVATE KEY", "BEGIN PRIVATE KEY")


@dataclass
class CheckResult:
    name: str
    passed: bool
    detail: str


def run_checks(manifest_path: Path) -> list[CheckResult]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    project_root = manifest_path.parent
    results: list[CheckResult] = []

    for field in ("project_name", "version", "required_files"):
        value = manifest.get(field)
        results.append(CheckResult(
            name=f"metadata:{field}",
            passed=bool(value),
            detail="present" if value else "missing",
        ))

    for relative_path in manifest.get("required_files", []):
        target = project_root / relative_path
        results.append(CheckResult(
            name=f"required_file:{relative_path}",
            passed=target.is_file(),
            detail="found" if target.is_file() else "missing",
        ))

    for relative_path in manifest.get("text_files_to_scan", []):
        target = project_root / relative_path
        if not target.is_file():
            results.append(CheckResult(f"secret_scan:{relative_path}", False, "file missing"))
            continue
        text = target.read_text(encoding="utf-8")
        found = [marker for marker in FORBIDDEN_MARKERS if marker in text]
        results.append(CheckResult(
            name=f"secret_scan:{relative_path}",
            passed=not found,
            detail="no demo secret markers found" if not found else "found: " + ", ".join(found),
        ))
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Run local release-readiness checks from a JSON manifest.")
    parser.add_argument("manifest", help="Path to local release manifest JSON.")
    parser.add_argument("--output", default="release_readiness_report.json", help="Path for the JSON report.")
    args = parser.parse_args()

    results = run_checks(Path(args.manifest))
    passed = all(item.passed for item in results)
    report = {"passed": passed, "check_count": len(results), "checks": [asdict(item) for item in results]}
    Path(args.output).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, sort_keys=True))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
