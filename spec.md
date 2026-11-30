# Service Specification — version 4

Course: Distributed & Cloud Computing, Lab 5
Student: Musagaliev Rahat   Group: ...

> Version history: v1–v3 from Labs 2–4 (REST API, queue, Docker). v4 adds MongoDB records, 3 replicas, nginx.
> NOTE: keep your own R1.. from Lab 2 if they differ; just keep the numbers in test_report.md consistent with this file.

## Endpoints

| Method | Path | Description | Success | Errors |
|---|---|---|---|---|
| GET | /time | current UTC time + replica name | 200 `{time, served_by}` | — |
| POST | /records | create record `{ "text": "..." }` | 201 `{id, text, served_by}` | 400 bad body, 503 DB unavailable |
| GET | /records/{id} | read record by id | 200 `{id, text, served_by}` | 404 not found, 503 DB unavailable |
| GET | /health | liveness check | 200 | — |

## Requirements

| # | Requirement |
|---|---|
| R1 | GET /time returns 200 and a `served_by` field with the replica hostname. |
| R2 | POST /records with `{"text": <string>}` stores the record in MongoDB (write concern `majority`) and returns 201 with a unique `id`. Long and non-ASCII (kk/ru) text must be stored unchanged. |
| R3 | POST /records with a missing/non-string `text` or a non-JSON body returns 400. |
| R4 | GET /records/{id} returns the stored record (200) with the same `text`. |
| R5 | GET /records/{id} for an unknown id returns 404. |
| R6 | Requests through nginx are distributed across at least 2 of 3 replicas. |
| R7 | If one replica is stopped, clients get no errors (nginx retries on another replica) and the stopped replica receives no requests. |
| R8 | If the database is unavailable (e.g. primary election, ~10–15 s), the service returns 503 within 6 s instead of hanging or crashing, and recovers automatically when a new primary is elected. |
| R9 | Performance target (through nginx, 50 users): p95 ≤ 500 ms and error rate ≤ 1 %. |
| R10 | The service is stateless: all data is in MongoDB, so any replica can serve any request. |
