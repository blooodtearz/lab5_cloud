"""Run: pytest tests/test_api.py -v   (stack must be up: docker compose up -d --build)"""
import os
import subprocess
import time
from collections import Counter

import requests

BASE = "http://127.0.0.1:8080"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _create(text):
    return requests.post(f"{BASE}/records", json={"text": text}, timeout=10)


# TC1 - R1 functional
def test_time_contains_served_by():
    r = requests.get(f"{BASE}/time", timeout=10)
    assert r.status_code == 200
    assert "served_by" in r.json()


# TC2 - R2 functional
def test_create_record_returns_201_and_id():
    r = _create("hello")
    assert r.status_code == 201
    body = r.json()
    assert body["text"] == "hello" and body["id"]


# TC3 - R3 negative (missing field)
def test_create_record_without_text_returns_400():
    r = requests.post(f"{BASE}/records", json={}, timeout=10)
    assert r.status_code == 400


# TC4 - R3 negative (body is not JSON)
def test_create_record_invalid_json_returns_400():
    r = requests.post(f"{BASE}/records", data="not json",
                      headers={"Content-Type": "application/json"}, timeout=10)
    assert r.status_code == 400


# TC5 - R4 functional (write then read)
def test_read_record_by_id():
    rec = _create("read me").json()
    r = requests.get(f"{BASE}/records/{rec['id']}", timeout=10)
    assert r.status_code == 200
    assert r.json()["text"] == "read me"


# TC6 - R5 negative (unknown id)
def test_read_unknown_record_returns_404():
    r = requests.get(f"{BASE}/records/does-not-exist", timeout=10)
    assert r.status_code == 404


# TC7 - R2 edge case (long unicode text: kk/ru, ~12 000 chars)
def test_edge_long_unicode_text_roundtrip():
    text = "Сәлем, Алматы! Привет! " * 500
    rec = _create(text)
    assert rec.status_code == 201
    r = requests.get(f"{BASE}/records/{rec.json()['id']}", timeout=10)
    assert r.json()["text"] == text


# TC8 - R6 load balancing: at least 2 different replicas answer
def test_requests_are_distributed_between_replicas():
    c = Counter(requests.get(f"{BASE}/time", timeout=10).json()["served_by"]
                for _ in range(30))
    print(dict(c))
    assert len(c) >= 2


# TC9 - R7 failure scenario (repeatable): stopped replica is skipped, no errors
def test_failure_stopped_replica_does_not_break_service():
    subprocess.run(["docker", "compose", "stop", "api2"], cwd=ROOT, check=True)
    try:
        time.sleep(2)
        codes, hosts = [], set()
        for _ in range(30):
            r = requests.get(f"{BASE}/time", timeout=10)
            codes.append(r.status_code)
            hosts.add(r.json()["served_by"])
        assert all(c == 200 for c in codes)
        assert "api2" not in hosts
    finally:
        subprocess.run(["docker", "compose", "start", "api2"], cwd=ROOT, check=True)
        time.sleep(5)
