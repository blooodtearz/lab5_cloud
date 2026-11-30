# EASY MODE: `bash run_all.sh` does everything below automatically (pauses 4x for screenshots).

# Lab 5 — run order

```
pip install -r tests/requirements.txt

# A. cluster
docker compose up -d mongo1 mongo2 mongo3
docker compose exec mongo1 mongosh --quiet /scripts/init-replica.js
docker compose exec mongo1 mongosh --quiet --eval "rs.status().members.map(m => m.name + ' ' + m.stateStr)"   # screenshots/replica_set.png

# B. everything
docker compose up -d --build
docker compose ps                                                                                             # screenshots/compose_ps.png
# distribution (PowerShell):
1..30 | ForEach-Object { (Invoke-RestMethod http://127.0.0.1:8080/time).served_by } | Group-Object | Select-Object Name, Count   # screenshots/distribution.png

# C1. tests
pytest tests/test_api.py -v > logs/pytest_output.txt

# C2. load (3 commands from test_report.md), then:
python tests/load_summary.py                                                                                  # screenshot of the last locust run -> screenshots/locust_final.png

# C3. failures (probe in a separate terminal)
python tests/probe.py | Tee-Object logs/probe_api_down.txt          # Linux/macOS: | tee
docker compose stop api2 ; (wait 20 s) ; docker compose start api2  # Ctrl+C the probe afterwards

docker compose exec mongo1 mongosh --quiet --eval "db.hello().primary"
python tests/probe.py | Tee-Object logs/probe_primary_down.txt
docker compose stop <primary>  ; (note the time) ; wait ~30 s ; docker compose start <primary> ; Ctrl+C
python tests/analyze_probe.py logs/probe_primary_down.txt

# cleanup
docker compose down -v
```
Tip: if `mongo1` is the primary, `docker compose exec mongo1 ...` stops working while it is down — use `mongo2` for commands then.
