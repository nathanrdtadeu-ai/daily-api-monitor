#!/usr/bin/env python3
"""
Daily API Monitor — USD/BRL rate + Sao Paulo weather, with alerts
================================================================

A second portfolio demo for freelance API data-collection work.
It shows the Premium gig tier: scheduled daily collection from
more than one API, an append-only history file (so nothing is
lost when it runs again), and a simple alert rule.

What it collects (both free public APIs, no key required):
  - USD -> BRL exchange rate, latest day (Frankfurter API)
  - Current temperature in Sao Paulo (Open-Meteo API)

What it does:
  - Appends one row per source to data/history.csv (never overwrites
    past days; re-running on the same day does not duplicate rows)
  - Prints a short summary, including the latest USD -> BRL rate
  - Prints an ALERT when USD -> BRL is above ALERT_THRESHOLD
    (default 5.80) — the same pattern a client would use for
    "email me when the rate passes X"

Usage:
    python3 main.py
    python3 main.py --threshold 6.0   # alert above 6.00 instead

Output:
    data/history.csv  — columns: date,source,metric,value,unit
"""

import argparse
import csv
import json
import sys
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

FRANKFURTER_URL = "https://api.frankfurter.dev/v1/latest?base=USD&symbols=BRL"
OPEN_METEO_URL = (
    "https://api.open-meteo.com/v1/forecast"
    "?latitude=-23.55&longitude=-46.63"
    "&current=temperature_2m&timezone=America%2FSao_Paulo"
)
TIMEOUT_SECONDS = 15
DEFAULT_THRESHOLD = 5.80

OUTPUT_DIR = Path(__file__).resolve().parent / "data"
OUTPUT_FILE = OUTPUT_DIR / "history.csv"
FIELDNAMES = ["date", "source", "metric", "value", "unit"]


def fetch_json(url):
    """Fetch JSON from a URL, with a timeout and clear errors."""
    request = urllib.request.Request(url, headers={"User-Agent": "daily-api-monitor/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"API returned HTTP {exc.code} for {url}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error while calling {url}: {exc.reason}") from exc
    except TimeoutError as exc:
        raise RuntimeError(f"Request timed out after {TIMEOUT_SECONDS}s: {url}") from exc


def collect_rows():
    """Collect one row per source for today. Raises RuntimeError on failure."""
    today = date.today().isoformat()
    rows = []

    fx = fetch_json(FRANKFURTER_URL)
    brl = fx.get("rates", {}).get("BRL")
    if brl is None:
        raise RuntimeError("Frankfurter API returned no BRL rate.")
    rows.append({
        "date": fx.get("date", today), "source": "frankfurter",
        "metric": "USD_BRL", "value": brl, "unit": "BRL per USD",
    })

    weather = fetch_json(OPEN_METEO_URL)
    temp = weather.get("current", {}).get("temperature_2m")
    if temp is None:
        raise RuntimeError("Open-Meteo API returned no temperature.")
    rows.append({
        "date": today, "source": "open-meteo",
        "metric": "temperature_sao_paulo", "value": temp, "unit": "celsius",
    })
    return rows


def load_existing_keys():
    """Return the set of (date, source, metric) already in history.csv."""
    if not OUTPUT_FILE.exists():
        return set()
    with OUTPUT_FILE.open(newline="", encoding="utf-8") as file:
        return {
            (row["date"], row["source"], row["metric"])
            for row in csv.DictReader(file)
        }


def append_rows(rows):
    """Append only rows not already present. Returns (added, skipped)."""
    existing = load_existing_keys()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    new_file = not OUTPUT_FILE.exists()
    added = skipped = 0
    with OUTPUT_FILE.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        if new_file:
            writer.writeheader()
        for row in rows:
            key = (row["date"], row["source"], row["metric"])
            if key in existing:
                skipped += 1
                continue
            writer.writerow(row)
            existing.add(key)
            added += 1
    return added, skipped


def main():
    parser = argparse.ArgumentParser(description="Daily API monitor (USD/BRL + weather).")
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD,
                        help=f"Alert when USD/BRL is above this value (default {DEFAULT_THRESHOLD}).")
    args = parser.parse_args()
    try:
        rows = collect_rows()
        added, skipped = append_rows(rows)
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    rate_row = next(r for r in rows if r["metric"] == "USD_BRL")
    rate = rate_row["value"]
    temp = next(r["value"] for r in rows if r["metric"] == "temperature_sao_paulo")
    print(f"Run date: {date.today().isoformat()} (rate date: {rate_row['date']})")
    print(f"USD -> BRL: {rate}")
    print(f"Sao Paulo temperature: {temp} C")
    print(f"Rows added: {added}, skipped (already saved): {skipped} -> {OUTPUT_FILE}")
    if rate > args.threshold:
        print(f"ALERT: USD/BRL {rate} is above the threshold {args.threshold}.")
    else:
        print(f"No alert: USD/BRL {rate} is at or below the threshold {args.threshold}.")


if __name__ == "__main__":
    main()
