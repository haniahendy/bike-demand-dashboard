"""Turn the UCI hourly file into one tidy table plus a summary of coverage."""
import csv
import json
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
WEATHER = {1: "clear", 2: "mist or cloud", 3: "light rain or snow", 4: "heavy rain or snow"}
SEASON = {1: "winter", 2: "spring", 3: "summer", 4: "autumn"}
WEEKDAY = {0: "Sun", 1: "Mon", 2: "Tue", 3: "Wed", 4: "Thu", 5: "Fri", 6: "Sat"}


def main():
    rows = []
    with open(os.path.join(DATA, "hour.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            rows.append({
                "instant": int(r["instant"]),
                "date": r["dteday"],
                "year": 2011 + int(r["yr"]),
                "month": int(r["mnth"]),
                "hour": int(r["hr"]),
                "season": SEASON[int(r["season"])],
                "holiday": int(r["holiday"]),
                "weekday": WEEKDAY[int(r["weekday"])],
                "workingday": int(r["workingday"]),
                "weather": WEATHER[int(r["weathersit"])],
                "temp_c": round(float(r["temp"]) * 41, 2),
                "feels_c": round(float(r["atemp"]) * 50, 2),
                "humidity_pct": round(float(r["hum"]) * 100, 1),
                "wind_kph": round(float(r["windspeed"]) * 67, 2),
                "casual": int(r["casual"]),
                "registered": int(r["registered"]),
                "total": int(r["cnt"]),
            })
    fields = list(rows[0].keys())
    with open(os.path.join(DATA, "hourly.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    summary = {
        "rows": len(rows),
        "first_date": min(r["date"] for r in rows),
        "last_date": max(r["date"] for r in rows),
        "years": sorted({r["year"] for r in rows}),
        "total_rides": sum(r["total"] for r in rows),
        "registered_rides": sum(r["registered"] for r in rows),
        "casual_rides": sum(r["casual"] for r in rows),
        "weather_counts": dict(sorted(defaultdict(int, {w: sum(1 for r in rows if r["weather"] == w) for w in set(r["weather"] for r in rows)}).items())),
        "rows_with_heavy_rain": sum(1 for r in rows if r["weather"] == "heavy rain or snow"),
    }
    with open(os.path.join(DATA, "summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
