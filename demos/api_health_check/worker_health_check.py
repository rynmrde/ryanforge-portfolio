#!/usr/bin/env python3
"""Classify non-sensitive API health outcomes and write safe status reports.

This independent demonstration uses supplied sample outcomes. It makes no network
requests and never accepts, reads, or writes credentials.
"""

from __future__ import annotations

import argparse
import csv
import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional


@dataclass(frozen=True)
class HealthRecord:
    worker_id: str
    http_status: Optional[int]
    error_kind: Optional[str]
    state: str
    timestamp_utc: str


def classify_status(http_status: Optional[int], error_kind: Optional[str] = None) -> str:
    """Map an observed status or transport error to a bounded operational state."""
    if error_kind == "timeout":
        return "temporary_failure"
    if http_status in {401, 403}:
        return "authentication_related"
    if http_status == 429:
        return "cooldown"
    if http_status is not None and 200 <= http_status < 300:
        return "ready"
    if http_status is not None and 500 <= http_status < 600:
        return "temporary_failure"
    return "unknown_failure"


def build_record(worker_id: str, http_status: Optional[int], error_kind: Optional[str]) -> HealthRecord:
    return HealthRecord(
        worker_id=worker_id,
        http_status=http_status,
        error_kind=error_kind,
        state=classify_status(http_status, error_kind),
        timestamp_utc=datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
    )


def write_reports(record: HealthRecord, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "worker_status.json"
    csv_path = output_dir / "worker_status.csv"

    json_path.write_text(json.dumps(asdict(record), indent=2) + "\n", encoding="utf-8")
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(asdict(record).keys()))
        writer.writeheader()
        writer.writerow(asdict(record))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create a safe sample API worker health report.")
    parser.add_argument("--worker-id", default="demo-worker", help="Non-sensitive worker label.")
    parser.add_argument(
        "--scenario",
        choices=["success", "timeout", "auth-error", "rate-limit", "server-error"],
        default="success",
        help="Observed sample outcome to classify.",
    )
    parser.add_argument("--output-dir", default="output", help="Directory for CSV and JSON reports.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    scenarios = {
        "success": (200, None),
        "timeout": (None, "timeout"),
        "auth-error": (401, None),
        "rate-limit": (429, None),
        "server-error": (503, None),
    }
    status, error_kind = scenarios[args.scenario]
    record = build_record(args.worker_id, status, error_kind)
    write_reports(record, Path(args.output_dir))
    print(json.dumps(asdict(record), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
