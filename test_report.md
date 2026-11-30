# Test Report - Lab 5

Student: Musagaliev Rahat   Group: ...

Tested service: REST API (Flask + gunicorn) with records in MongoDB, spec.md v4
Environment: Docker Compose (3 service replicas, nginx, MongoDB replica set of 3 nodes). Host: <CPU / RAM / OS>

## 1. Test cases

Run: `pytest tests/test_api.py -v` (all 9 passed: <paste result>)

| # | Requirement (spec.md) | Type | Input | Expected | Actual | Pass/Fail |
|---|---|---|---|---|---|---|
| 1 | R1 | Functional | GET /time | 200, field `served_by` | <fill> | <fill> |
| 2 | R2 | Functional | POST /records `{"text":"hello"}` | 201, `id`, text = hello | <fill> | <fill> |
| 3 | R3 | Negative | POST /records `{}` | 400 | <fill> | <fill> |
| 4 | R3 | Negative | POST /records, body `not json` | 400 | <fill> | <fill> |
| 5 | R4 | Functional | POST then GET /records/{id} | 200, same text | <fill> | <fill> |
| 6 | R5 | Negative | GET /records/does-not-exist | 404 | <fill> | <fill> |
| 7 | R2 | Edge | POST 12 000 chars of kk/ru text, then GET | 201, text unchanged | <fill> | <fill> |
| 8 | R6 | Load balancing | 30 × GET /time | >= 2 different `served_by` | <fill> | <fill> |
| 9 | R7 | Failure scenario | stop api2, 30 × GET /time | all 200, no `api2`; api2 started again | <fill> | <fill> |

## 2. Load tests

Tool and command (Locust, 60 s per level, through nginx, mix: 3 × GET /time : 1 × POST /records):

```
locust -f tests/locustfile.py --headless -u 10  -r 5  -t 60s --host http://127.0.0.1:8080 --csv logs/locust_10
locust -f tests/locustfile.py --headless -u 50  -r 10 -t 60s --host http://127.0.0.1:8080 --csv logs/locust_50
locust -f tests/locustfile.py --headless -u 100 -r 20 -t 60s --host http://127.0.0.1:8080 --csv logs/locust_100
```

(rows below: `python tests/load_summary.py`)

| Users | Duration | RPS | Median, ms | p95, ms | Errors, % | Target from spec.md | Pass/Fail |
|---|---|---|---|---|---|---|---|
| 10 | 60 s | <fill> | <fill> | <fill> | <fill> | R9: p95 <= 500 ms, errors <= 1 % | <fill> |
| 50 | 60 s | <fill> | <fill> | <fill> | <fill> | R9: p95 <= 500 ms, errors <= 1 % | <fill> |
| 100 | 60 s | <fill> | <fill> | <fill> | <fill> | R9: p95 <= 500 ms, errors <= 1 % | <fill> |

Saturation point: RPS grows from <X> (10 users) to <Y> (50 users), but at 100 users RPS is <Z> while p95 rises to <W> ms
=> the system saturates at about <N> users. <fill with your real numbers>

## 3. Fault tolerance & load balancing

- Distribution of served_by across replicas (30 requests): api1 = <n>, api2 = <n>, api3 = <n>  (screenshots/distribution.png)
- Scenario 1 (a replica stopped): `docker compose stop api2`, 20 s, `docker compose start api2`.
  Probe output (logs/probe_api_down.txt): <N> errors out of <M> requests. While api2 was stopped, served_by never contained api2
  (nginx got "connection refused", marked it failed for fail_timeout=5s and retried on another replica via proxy_next_upstream).
  After start, api2 returned to the distribution. <adjust to what you saw>
- Scenario 2 (the database primary stopped): primary was `<mongoX>`; `python tests/analyze_probe.py logs/probe_primary_down.txt`

| Event | Time |
|---|---|
| Node stopped | <HH:MM:SS> |
| First 503 error | <HH:MM:SS> |
| Number of errors | <N> (codes: 503) |
| First successful response after the failure | <HH:MM:SS> (≈ <N> s after the first error) |

- Explanation through CAP: MongoDB chose **consistency (CP)**. When the primary stopped, the remaining 2 nodes held an election
  (~10–15 s); in that time there is no primary, so writes are refused rather than accepted on a node that could diverge.
  In logs/probe_primary_down.txt this is visible as a block of 503 responses (not 201) followed by 201 again after the election;
  the service did not crash or hang (answered within the 3 s serverSelectionTimeout). Write concern `majority` also guarantees
  that a confirmed write is on at least 2 nodes, so it survives the loss of one node. Availability for writes was sacrificed for a short time.

## 4. Conclusions & recommendations

- Bottleneck and its cause: <e.g. p95 grows from X ms (10 users) to Y ms (100 users) while RPS stays ~Z: every POST waits for
  a majority-acknowledged write (w=majority) on a single primary, and each replica runs only 2 gunicorn workers × 4 threads; all 3 replicas
  and 3 Mongo nodes share the same laptop CPU/RAM>. <fill after looking at your numbers>
- Recommendation 1 (expected impact): <e.g. increase gunicorn workers/threads and add a connection pool tuning -> higher RPS, lower p95 at 100 users>
- Recommendation 2 (expected impact): <e.g. read from secondaries (readPreference=secondaryPreferred) for GET /records, or add retry with backoff for 503 on the client -> fewer visible errors during election>
- What to re-test after the improvements: the 50- and 100-user load levels (RPS, p95, errors), and Scenario 2 (error count and recovery time).
