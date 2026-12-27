"""Reproduce the hotel case study using only Python's standard library."""
import argparse
import calendar
import csv
import hashlib
import json
import sqlite3
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "hotels.csv"
SOURCE = "https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2020/2020-02-11/hotels.csv"
SOURCE_SHA256 = "7c2ae42a7353905ea136e5c2287f17c92c5435826598bfbb8491c6f0c7b1fc06"
MONTHS = {name: i for i, name in enumerate(calendar.month_name) if name}
EXPORTS = {
    "hotel_summary": "SELECT * FROM kpi_by_hotel ORDER BY hotel",
    "market_segments": "SELECT * FROM kpi_by_segment ORDER BY hotel, bookings DESC, market_segment",
    "monthly": "SELECT * FROM kpi_by_month ORDER BY hotel, arrival_month",
    "lead_time": "SELECT * FROM kpi_by_lead_time ORDER BY hotel, bucket_order",
}

def download_data(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(SOURCE, timeout=60) as response:
        payload = response.read()
    if hashlib.sha256(payload).hexdigest() != SOURCE_SHA256:
        raise ValueError("Source file changed; review it before proceeding.")
    path.write_bytes(payload)

def load_database(path):
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("""CREATE TABLE raw_bookings (
        hotel TEXT NOT NULL, is_canceled INTEGER NOT NULL CHECK (is_canceled IN (0,1)),
        lead_time INTEGER NOT NULL CHECK (lead_time >= 0), arrival_month TEXT NOT NULL,
        market_segment TEXT NOT NULL, nights INTEGER NOT NULL CHECK (nights >= 0),
        adr REAL NOT NULL, reservation_status TEXT NOT NULL
    )""")
    with path.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        rows = (
            (r["hotel"], int(r["is_canceled"]), int(r["lead_time"]),
             f'{int(r["arrival_date_year"]):04d}-{MONTHS[r["arrival_date_month"]]:02d}',
             r["market_segment"], int(r["stays_in_weekend_nights"])+int(r["stays_in_week_nights"]),
             float(r["adr"]), r["reservation_status"])
            for r in reader
        )
        conn.executemany("INSERT INTO raw_bookings VALUES (?,?,?,?,?,?,?,?)", rows)
    conn.executescript((ROOT / "sql" / "analysis.sql").read_text())
    return conn

def analyze(path, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    with load_database(path) as conn:
        for name, query in EXPORTS.items():
            cursor = conn.execute(query)
            with (output_dir / f"{name}.csv").open("w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file, lineterminator="\n")
                writer.writerow([c[0] for c in cursor.description])
                writer.writerows(cursor)
        quality = dict(conn.execute("""SELECT COUNT(*) AS total_bookings,
          SUM(is_canceled) AS canceled_including_no_shows,
          SUM(nights=0) AS zero_night_bookings,
          SUM(adr<0) AS negative_adr,
          SUM(reservation_status='Check-Out' AND is_canceled=0) AS completed_bookings,
          SUM(eligible) AS eligible_completed_bookings,
          SUM(reservation_status='Check-Out' AND is_canceled=0 AND eligible=0) AS completed_excluded_from_rate
          FROM bookings""").fetchone())
        quality["source_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    (output_dir / "data_quality.json").write_text(json.dumps(quality, indent=2)+"\n")
    return quality

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--output", type=Path, default=ROOT / "outputs")
    parser.add_argument("--download", action="store_true", help="Download and verify the public source CSV.")
    args = parser.parse_args()
    if args.download:
        download_data(args.data)
    if not args.data.is_file():
        parser.error("Dataset missing: run with --download or supply --data.")
    print(json.dumps(analyze(args.data, args.output), indent=2))
