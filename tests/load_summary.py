"""Usage (from project root): python tests/load_summary.py
Prints ready table rows for test_report.md section 2 (fill the last two columns by hand)."""
import csv, glob, re

for path in sorted(glob.glob("logs/locust_*_stats.csv"),
                   key=lambda p: int(re.search(r"locust_(\d+)_", p).group(1))):
    users = re.search(r"locust_(\d+)_", path).group(1)
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["Name"] == "Aggregated":
                req, fail = int(row["Request Count"]), int(row["Failure Count"])
                err = 100 * fail / req if req else 0
                print(f"| {users} | 60 s | {float(row['Requests/s']):.1f} | "
                      f"{row['Median Response Time']} | {row['95%']} | {err:.2f} | ... | ... |")
