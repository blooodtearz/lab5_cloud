#!/usr/bin/env bash
# Lab 5: runs EVERYTHING and saves all logs. Usage: bash run_all.sh
# Pauses 4 times so you can take the REQUIRED screenshots (Enter to continue).
cd "$(dirname "$0")"
mkdir -p logs screenshots
SUM=logs/SUMMARY.txt; : > "$SUM"
pause() { echo; echo ">>> 📸 СКРИНШОТ СЕЙЧАС: $1  (потом нажми Enter)"; read -r _; }
banner() { echo; echo "=================== $1 ==================="; }
primary() { docker compose exec -T mongo2 mongosh --quiet --eval "db.hello().primary" | tr -d '\r' | cut -d: -f1; }
rs_state() { docker compose exec -T mongo2 mongosh --quiet --eval "rs.status().members.map(m => m.name + ' ' + m.stateStr)"; }
distr() { for i in $(seq 30); do curl -s http://127.0.0.1:8080/time; echo; done | grep -o "api[0-9]" | sort | uniq -c; }

banner "A: MongoDB cluster"
docker compose up -d mongo1 mongo2 mongo3
until docker compose exec -T mongo1 mongosh --quiet --eval "db.adminCommand('ping').ok" 2>/dev/null | grep -q 1; do sleep 2; done
docker compose exec -T mongo1 mongosh --quiet /scripts/init-replica.js || true
until rs_state 2>/dev/null | grep -q PRIMARY; do sleep 2; done
sleep 8
rs_state | tee logs/replica_set.txt
pause "01_replica_set.png - 1 PRIMARY и 2 SECONDARY (вывод выше)"

banner "B: service + nginx"
docker compose up -d --build
until curl -sf http://127.0.0.1:8080/time >/dev/null; do sleep 2; done
sleep 5
docker compose ps | tee logs/compose_ps.txt
pause "02_compose_ps.png - все 7 контейнеров Up"
banner "served_by distribution (30 requests)"
distr | tee logs/distribution.txt
pause "03_served_by_distribution.png - распределение по api1/api2/api3"

banner "C1: pytest"
python -m pytest tests/test_api.py -v 2>&1 | tee logs/pytest_output.txt

banner "C2: load tests (3 x 60 s)"
for u in 10 50 100; do
  r=5; [ $u -eq 50 ] && r=10; [ $u -eq 100 ] && r=20
  python -m locust -f tests/locustfile.py --headless -u $u -r $r -t 60s --host http://127.0.0.1:8080 --csv logs/locust_$u 2>&1 | tee logs/locust_${u}_console.txt
done
python tests/load_summary.py | tee logs/load_table.md
pause "05_locust_final_100users.png - прокрути вверх до итоговой таблицы Locust (100 users) или открой logs/locust_100_console.txt"

banner "C3 Scenario 1: stop api2"
python -u tests/probe.py > logs/probe_api_down.txt 2>&1 & PROBE=$!
sleep 8
echo "api2 stop: $(date +%T)" | tee -a "$SUM"
docker compose stop api2
sleep 3
echo "distribution while api2 is stopped:" | tee -a "$SUM"
distr | tee -a "$SUM" | tee logs/distribution_api2_down.txt
sleep 17
docker compose start api2
sleep 15
kill $PROBE 2>/dev/null; wait $PROBE 2>/dev/null
echo "probe_api_down: total=$(grep -c . logs/probe_api_down.txt) non-201=$(grep -vc ' 201$' logs/probe_api_down.txt)" | tee -a "$SUM"

banner "C3 Scenario 2: stop DB primary"
P=$(primary); echo "primary before failure: $P" | tee -a "$SUM"
python -u tests/probe.py > logs/probe_primary_down.txt 2>&1 & PROBE=$!
sleep 10
echo "node stopped ($P): $(date +%T)" | tee -a "$SUM"
docker compose stop "$P"
sleep 35
docker compose start "$P"
sleep 20
kill $PROBE 2>/dev/null; wait $PROBE 2>/dev/null
python tests/analyze_probe.py logs/probe_primary_down.txt | tee -a "$SUM"
echo "new replica set state:" | tee -a "$SUM"
rs_state | tee -a "$SUM"

banner "DONE"
echo "Все числа для отчёта: logs/SUMMARY.txt, logs/load_table.md, logs/pytest_output.txt"
echo "Осталось: заполнить <fill> в test_report.md, положить скриншоты в screenshots/, собрать ZIP."
