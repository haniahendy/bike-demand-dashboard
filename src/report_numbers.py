"""Print every number quoted in the README, straight from data/hourly.csv."""
import csv
import json
import os
from collections import defaultdict
import statistics

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "hourly.csv"))))
summary = json.load(open(os.path.join(ROOT, "data", "summary.json")))

for r in rows:
    r["total"] = int(r["total"]); r["registered"] = int(r["registered"])
    r["casual"] = int(r["casual"]); r["hour"] = int(r["hour"])
    r["workingday"] = int(r["workingday"]); r["temp_c"] = float(r["temp_c"]); r["year"] = int(r["year"])

print("rows:", summary["rows"], "dates:", summary["first_date"], "to", summary["last_date"])
print("total rides:", summary["total_rides"], "registered:", summary["registered_rides"],
      f"({summary['registered_rides']/summary['total_rides']:.1%})",
      "casual:", summary["casual_rides"], f"({summary['casual_rides']/summary['total_rides']:.1%})")
print("mean rides per hour:", round(statistics.mean(r["total"] for r in rows), 1))

# peak hours
by_hour = defaultdict(list)
for r in rows:
    by_hour[r["hour"]].append(r["total"])
means = {h: statistics.mean(v) for h, v in by_hour.items()}
top = sorted(means.items(), key=lambda kv: -kv[1])[:3]
print("busiest hours (mean rides):", [(h, round(v, 1)) for h, v in top])

# working-day commute peaks
wd = [r for r in rows if r["workingday"] == 1]
we = [r for r in rows if r["workingday"] == 0]
for name, grp in (("working day", wd), ("weekend/holiday", we)):
    m = defaultdict(list)
    for r in grp:
        m[r["hour"]].append(r["total"])
    peak = max(m.items(), key=lambda kv: statistics.mean(kv[1]))
    print(f"{name}: peak hour {peak[0]}:00 mean {statistics.mean(peak[1]):.1f}, n_hours={len(grp)}")

# growth 2011 -> 2012 at the same hour
y11 = [r["total"] for r in rows if r["year"] == 2011]
y12 = [r["total"] for r in rows if r["year"] == 2012]
print("2011 mean:", round(statistics.mean(y11), 1), "2012 mean:", round(statistics.mean(y12), 1),
      f"growth {statistics.mean(y12)/statistics.mean(y11)-1:+.1%}")

# weather effect at matched hour and day type
clear = defaultdict(list); wet = defaultdict(list)
for r in rows:
    key = (r["hour"], r["workingday"])
    if r["weather"] == "clear":
        clear[key].append(r["total"])
    elif r["weather"] in ("light rain or snow", "heavy rain or snow"):
        wet[key].append(r["total"])
num = den = 0.0
strata = []
for key, cvals in clear.items():
    if key in wet:
        ratio = statistics.mean(wet[key]) / statistics.mean(cvals)
        strata.append((key, ratio, len(cvals), len(wet[key])))
        num += ratio * len(cvals); den += len(cvals)
print(f"rain vs clear at matched hour+day type: {num/den:.3f} of the rides "
      f"({(num/den-1):+.1%}) across {len(strata)} strata")

# same for mist
mist = defaultdict(list)
for r in rows:
    if r["weather"] == "mist or cloud":
        mist[(r["hour"], r["workingday"])].append(r["total"])
num2 = den2 = 0.0
for key, cvals in clear.items():
    if key in mist:
        num2 += (statistics.mean(mist[key]) / statistics.mean(cvals)) * len(cvals); den2 += len(cvals)
print(f"mist vs clear: {num2/den2:.3f} ({num2/den2-1:+.1%}) across {den2 and len(clear)} strata")

# temperature
warm = [r["total"] for r in rows if r["temp_c"] >= 25]
cool = [r["total"] for r in rows if r["temp_c"] <= 5]
print("mean rides warm (>=25C):", round(statistics.mean(warm), 1), "cool (<=5C):", round(statistics.mean(cool), 1))

# casual vs registered by hour
for h in (8, 17, 13):
    reg = [r["registered"] for r in rows if r["hour"] == h]
    cas = [r["casual"] for r in rows if r["hour"] == h]
    print(f"hour {h}: registered mean {statistics.mean(reg):.1f}, casual mean {statistics.mean(cas):.1f}, casual share {statistics.mean(cas)/(statistics.mean(reg)+statistics.mean(cas)):.1%}")
