#!/usr/bin/env python3
"""Validate a small CSV dataset against explicit column and value rules.

This independent demonstration processes only a local sample file. It writes a
machine-readable validation report and a cleaned CSV without using external data.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from dataclasses import dataclass, asdict
from pathlib import Path

REQUIRED_COLUMNS = ("id", "email", "country")
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass
class ValidationIssue:
    row_number: int
    field: str
    reason: str
    value: str


def validate_row(row_number: int, row: dict[str, str]) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    for column in REQUIRED_COLUMNS:
        if not (row.get(column) or "").strip():
            issues.append(ValidationIssue(row_number, column, "required value is missing", row.get(column, "")))
    email = (row.get("email") or "").strip()
    if email and not EMAIL_PATTERN.fullmatch(email):
        issues.append(ValidationIssue(row_number, "email", "invalid email format", email))
    return issues


def validate_csv(input_path: Path, output_dir: Path) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    issues: list[ValidationIssue] = []
    valid_rows: list[dict[str, str]] = []

    with input_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        actual_columns = tuple(reader.fieldnames or ())
        missing_columns = [column for column in REQUIRED_COLUMNS if column not in actual_columns]
        if missing_columns:
            raise ValueError("missing required columns: " + ", ".join(missing_columns))
        for row_number, row in enumerate(reader, start=2):
            row_issues = validate_row(row_number, row)
            issues.extend(row_issues)
            if not row_issues:
                valid_rows.append({column: (row.get(column) or "").strip() for column in REQUIRED_COLUMNS})

    cleaned_path = output_dir / "cleaned_contacts.csv"
    with cleaned_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=REQUIRED_COLUMNS)
        writer.writeheader()
        writer.writerows(valid_rows)

    report = {
        "input_file": input_path.name,
        "required_columns": list(REQUIRED_COLUMNS),
        "valid_row_count": len(valid_rows),
        "issue_count": len(issues),
        "issues": [asdict(issue) for issue in issues],
        "cleaned_output": cleaned_path.name,
    }
    (output_dir / "validation_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a local contacts CSV.")
    parser.add_argument("input_csv", help="CSV containing id, email, and country columns.")
    parser.add_argument("--output-dir", default="output", help="Directory for validation outputs.")
    args = parser.parse_args()
    report = validate_csv(Path(args.input_csv), Path(args.output_dir))
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
