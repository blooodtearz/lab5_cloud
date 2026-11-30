import time, datetime, requests

URL = "http://127.0.0.1:8080/records"

while True:
    t = datetime.datetime.now().strftime("%H:%M:%S")
    try:
        r = requests.post(URL, json={"text": "probe"}, timeout=6)
        print(t, r.status_code, flush=True)
    except requests.RequestException as e:
        print(t, "ERROR", type(e).__name__, flush=True)
    time.sleep(0.5)
