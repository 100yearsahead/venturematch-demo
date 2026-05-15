#!/usr/bin/env python3
"""
resume_vc_llm_enricher.py

Add this file to:

    scripts/resume_vc_llm_enricher.py

Purpose:
    Resume local LLM enrichment from a partially completed candidates CSV.

Why this exists:
    scripts/local_vc_llm_enricher.py saves partial progress after each row.
    If your computer restarts at 228/471, your output file probably contains:

        rows 1-228   = enriched
        rows 229-471 = original / not enriched yet

    This script detects which rows are already enriched and only processes the rest.

Recommended use after restart:

    python scripts/resume_vc_llm_enricher.py --input data/vc_profiles_approved_472_clean.csv --checkpoint data/vc_profiles_candidates.csv --output data/vc_profiles_candidates.csv

Then validate:

    python scripts/validate_vc_profiles_v2.py --input data/vc_profiles_candidates.csv
"""

from __future__ import annotations

import argparse
import csv
import shutil
import time
from pathlib import Path
from typing import Any, Dict, List

# Import functions from your existing enricher.
# This avoids duplicating the full Ollama extraction logic.
from local_vc_llm_enricher import (
    OUTPUT_FIELDS,
    ollama_extract_vc_profile,
    merge_llm_with_original,
    write_csv,
)


def read_csv(path: Path) -> List[Dict[str, Any]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def firm_key(row: Dict[str, Any]) -> str:
    """
    Stable key for matching rows between original input and checkpoint.
    """
    website = str(row.get("website", "") or "").strip().lower()
    website = website.replace("https://", "").replace("http://", "").replace("www.", "").rstrip("/")
    name = str(row.get("firm_name", "") or "").strip().lower()
    return website or name


def looks_enriched(row: Dict[str, Any]) -> bool:
    """
    Detect whether a row has likely already been processed by local_vc_llm_enricher.py.

    The current enricher writes:
        thesis_summary + "Original evidence snippet:"
    when the LLM succeeds.

    It may also improve confidence/data fields, but this marker is the cleanest signal.
    """
    thesis = str(row.get("thesis_text", "") or "")
    data_gaps = str(row.get("data_gaps", "") or "").lower()

    if "Original evidence snippet:" in thesis:
        return True

    # If you later add this marker manually, it will also count.
    if "llm_enriched" in data_gaps:
        return True

    return False


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/vc_profiles_approved_472_clean.csv", help="Original full input CSV.")
    parser.add_argument("--checkpoint", default="data/vc_profiles_candidates.csv", help="Partially enriched CSV.")
    parser.add_argument("--output", default="data/vc_profiles_candidates.csv", help="Output CSV to update.")
    parser.add_argument("--sleep", type=float, default=0.2, help="Delay between model calls.")
    parser.add_argument("--max-rows", type=int, default=None, help="Optional cap for testing.")
    args = parser.parse_args()

    input_path = Path(args.input)
    checkpoint_path = Path(args.checkpoint)
    output_path = Path(args.output)

    if not input_path.exists():
        raise FileNotFoundError(f"Original input CSV not found: {input_path}")

    if not checkpoint_path.exists():
        raise FileNotFoundError(
            f"Checkpoint CSV not found: {checkpoint_path}\n"
            "Use local_vc_llm_enricher.py first, or set --checkpoint to the partial output file."
        )

    original_rows = read_csv(input_path)
    checkpoint_rows = read_csv(checkpoint_path)

    checkpoint_by_key = {firm_key(row): row for row in checkpoint_rows if firm_key(row)}

    # Build the working output in the original row order.
    working_rows: List[Dict[str, Any]] = []
    remaining_indices: List[int] = []

    for idx, original_row in enumerate(original_rows):
        key = firm_key(original_row)
        checkpoint_row = checkpoint_by_key.get(key)

        if checkpoint_row and looks_enriched(checkpoint_row):
            working_rows.append({field: checkpoint_row.get(field, "") for field in OUTPUT_FIELDS})
        else:
            working_rows.append({field: original_row.get(field, "") for field in OUTPUT_FIELDS})
            remaining_indices.append(idx)

    if args.max_rows is not None:
        remaining_indices = remaining_indices[: args.max_rows]

    print(f"Original rows: {len(original_rows)}")
    print(f"Already enriched rows detected: {sum(1 for row in working_rows if looks_enriched(row))}")
    print(f"Rows left to enrich this run: {len(remaining_indices)}")
    print(f"Output: {output_path}")

    # Backup checkpoint before modifying it.
    backup_path = checkpoint_path.with_suffix(checkpoint_path.suffix + ".resume_backup")
    if checkpoint_path.exists():
        shutil.copy2(checkpoint_path, backup_path)
        print(f"Backed up checkpoint to: {backup_path}")

    total_remaining = len(remaining_indices)

    for count, idx in enumerate(remaining_indices, start=1):
        original_row = original_rows[idx]
        firm = original_row.get("firm_name", f"row {idx + 1}")

        print(f"[resume {count}/{total_remaining}] Enriching original row {idx + 1}: {firm}")

        extracted = ollama_extract_vc_profile(original_row)
        enriched = merge_llm_with_original(original_row, extracted)

        working_rows[idx] = {field: enriched.get(field, "") for field in OUTPUT_FIELDS}

        # Save after every row.
        write_csv(output_path, working_rows)

        time.sleep(args.sleep)

    write_csv(output_path, working_rows)
    print(f"Resume complete. Saved: {output_path}")


if __name__ == "__main__":
    main()
