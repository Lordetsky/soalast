import os
import requests
import time
from datetime import date, timedelta

AGGREGATOR_URL = os.getenv("AGGREGATOR_URL", "http://localhost:8001")

def wait_for_aggregator():
    deadline = time.time() + 60
    while time.time() < deadline:
        try:
            r = requests.get(f"{AGGREGATOR_URL}/health", timeout=3)
            if r.status_code == 200:
                return
        except Exception:
            pass
        time.sleep(2)
    raise RuntimeError("aggregator not ready within 60s")

def test_aggregation_endpoint():
    wait_for_aggregator()
    target_date = str(date.today() - timedelta(days=1))
    
    resp = requests.post(f"{AGGREGATOR_URL}/aggregate?target_date={target_date}")
    assert resp.status_code == 200, f"Aggregator returned {resp.status_code}: {resp.text}"
    
    data = resp.json()
    assert "records" in data
    assert "elapsed_sec" in data
    assert data["date"] == target_date
