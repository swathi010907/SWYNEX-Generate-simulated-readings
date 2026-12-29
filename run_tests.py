import csv
from simulator import read, save, simulate

results = []
def record(tid, name, expected, observed, evidence):
    result = "PASS" if expected == observed else "FAIL"
    results.append([tid, name, expected, observed, result, evidence])
    print(tid, name, "|", observed, "|", result)

base = read("input/practice-data.csv")
rows = save(simulate(base, 160, 0), "output/T01.csv")
record("T01", "Normal: no missing values", "rows=160 flagged=0",
       f"rows={len(rows)} flagged={sum(r['quality_flag'] != 'OK' for r in rows)}", "output/T01.csv")
row = save(read("tests/missing.csv"), "output/T02.csv")[0]
record("T02", "Missing watts", "MISSING:watts value=''",
       f"{row['quality_flag']} value='{row['watts']}'", "output/T02.csv")
row = save(read("tests/violation.csv"), "output/T03.csv")[0]
record("T03", "Watts above limit", "OUT_OF_RANGE:watts", row["quality_flag"], "output/T03.csv")
try:
    read("tests/empty.csv")
    message = "accepted"
except ValueError as e:
    message = str(e)
record("T04", "Empty input file", "input file has no records", message, "output/test-log.txt")

with open("output/validation-results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
    w.writerows(results)
