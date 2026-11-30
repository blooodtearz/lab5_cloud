"""Usage: python tests/analyze_probe.py logs/probe_primary_down.txt
Prints: number of errors, first error time, first success after the failure, outage length."""
import sys
from datetime import datetime

rows = []
for line in open(sys.argv[1], encoding="utf-8-sig", errors="ignore"):
    p = line.split()
    if len(p) >= 2 and p[0].count(":") == 2:
        rows.append((p[0], p[1]))

bad = lambda code: code != "201"
first_err = next((i for i, (_, c) in enumerate(rows) if bad(c)), None)
if first_err is None:
    print("No errors in the log"); sys.exit()
last_err = max(i for i, (_, c) in enumerate(rows) if bad(c))
rec = next((i for i in range(first_err, len(rows)) if not bad(rows[i][1])), None)
n_err = sum(1 for _, c in rows if bad(c))
codes = sorted({c for _, c in rows if bad(c)})
print("Total probes:          ", len(rows))
print("Errors (non-201):      ", n_err, "codes:", codes)
print("First error:           ", rows[first_err][0])
print("Last error:            ", rows[last_err][0])
if rec is not None:
    print("First success after:   ", rows[rec][0])
    f = lambda s: datetime.strptime(s, "%H:%M:%S")
    print("Outage (first err -> first success):", int((f(rows[rec][0]) - f(rows[first_err][0])).total_seconds()), "s")
