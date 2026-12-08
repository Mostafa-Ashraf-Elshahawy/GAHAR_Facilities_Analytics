"""Fetch all registered healthcare facilities from the GAHAR public API.

Saves both the raw JSON response and a flattened UTF-8-SIG CSV snapshot
into `data/raw/` for reproducible downstream analysis.
"""

from __future__ import annotations

import csv
import json
import ssl
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API_URL = "https://admin.gahar.gov.eg/api/Facilities?page=1&pageSize=2000"
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
RAW_JSON_PATH = RAW_DIR / "gahar_facilities_raw.json"
RAW_CSV_PATH = RAW_DIR / "gahar_facilities_raw.csv"


def fetch_facilities(api_url: str = API_URL) -> dict:
    """Download the paginated facilities payload from the GAHAR API."""
    ctx = ssl.create_default_context()
    req = urllib.request.Request(
        api_url,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30, context=ctx) as resp:
        return json.loads(resp.read().decode("utf-8"))


def save_outputs(payload: dict) -> None:
    """Persist raw JSON payload and flattened CSV file to data/raw/."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    items = payload.get("items", [])

    enriched_payload = {
        "fetchedAtUtc": datetime.now(timezone.utc).isoformat(),
        "sourceUrl": API_URL,
        **payload,
    }
    RAW_JSON_PATH.write_text(
        json.dumps(enriched_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # Collect union of all keys across items in stable first-seen order
    fieldnames: list[str] = []
    seen: set[str] = set()
    for item in items:
        for key in item.keys():
            if key not in seen:
                seen.add(key)
                fieldnames.append(key)

    with RAW_CSV_PATH.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for item in items:
            writer.writerow(item)

    print(f"Fetched {len(items)} facilities (API totalCount={payload.get('totalCount')}).")
    print(f"Saved JSON -> {RAW_JSON_PATH}")
    print(f"Saved CSV  -> {RAW_CSV_PATH}")


if __name__ == "__main__":
    data = fetch_facilities()
    save_outputs(data)
