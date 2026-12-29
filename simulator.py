"""Generate synthetic timestamped energy readings and flag missing values. Standard library only."""
import argparse, csv, random
from datetime import datetime, timedelta
from pathlib import Path

FIELDS = ["timestamp", "sensor_id", "watts", "voltage", "status"]
LIMITS = {"watts": (0, 500), "voltage": (0, 12)}
TIME = "%Y-%m-%dT%H:%M:%SZ"

def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError("input file has no records")
    return rows

def flag(row):
    """Describe problems in a row. Values are never filled in or changed."""
    missing = [f for f in FIELDS if not str(row.get(f) or "").strip()]
    problems = ["MISSING:" + f for f in missing]
    for field, (low, high) in LIMITS.items():
        if field not in missing:
            try:
                if not low <= float(row[field]) <= high:
                    problems.append("OUT_OF_RANGE:" + field)
            except ValueError:
                problems.append("NOT_A_NUMBER:" + field)
    return ";".join(problems) or "OK"

def simulate(baseline, count=160, missing_rate=0.05, seed=42):
    """Sensor names and value ranges come from the baseline file."""
    rng = random.Random(seed)
    sensors = sorted({r["sensor_id"] for r in baseline if r["sensor_id"]})
    states = sorted({r["status"] for r in baseline if r["status"]})
    numbers = {f: [float(r[f]) for r in baseline if r[f]] for f in LIMITS}
    start = max(datetime.strptime(r["timestamp"], TIME) for r in baseline if r["timestamp"])
    rows = []
    for i in range(count):
        row = {
            "timestamp": (start + timedelta(hours=i + 1)).strftime(TIME),
            "sensor_id": sensors[i % len(sensors)],
            "watts": round(rng.uniform(min(numbers["watts"]), max(numbers["watts"])), 1),
            "voltage": round(rng.uniform(min(numbers["voltage"]), max(numbers["voltage"])), 1),
            "status": rng.choice(states),
        }
        if rng.random() < missing_rate:  # deliberately drop one value
            row[rng.choice(["watts", "voltage", "status"])] = ""
        rows.append(row)
    return rows

def save(rows, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    flagged = [{**{k: r.get(k) for k in FIELDS}, "quality_flag": flag(r)} for r in rows]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, FIELDS + ["quality_flag"])
        writer.writeheader()
        writer.writerows(flagged)
    return flagged

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=160)
    ap.add_argument("--missing-rate", type=float, default=0.05)
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    out = save(simulate(read("input/practice-data.csv"), a.count, a.missing_rate, a.seed),
               "output/simulated-readings.csv")
    ok = sum(r["quality_flag"] == "OK" for r in out)
    print(f"Generated: {len(out)}  OK: {ok}  Flagged: {len(out) - ok}")
