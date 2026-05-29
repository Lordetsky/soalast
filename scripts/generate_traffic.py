import os
import requests
import time
import random
import uuid
from datetime import date, timedelta

PRODUCER_URL = os.getenv("PRODUCER_URL", "http://localhost:8000/events")
AGGREGATOR_URL = os.getenv("AGGREGATOR_URL", "http://localhost:8001/aggregate")

EVENT_TYPES = ["VIEW_STARTED", "VIEW_PAUSED", "VIEW_RESUMED", "VIEW_FINISHED", "LIKED", "SEARCHED"]
DEVICE_TYPES = ["DESKTOP", "MOBILE", "TV", "TABLET"]

# Веса событий — VIEW_STARTED встречается чаще всего, LIKED — реже
EVENT_WEIGHTS = [40, 15, 15, 15, 10, 5]


def send_event():
    payload = {
        "event_id": str(uuid.uuid4()),
        "user_id": f"user_{random.randint(1, 200)}",
        "movie_id": f"movie_{random.randint(1, 50)}",
        "event_type": random.choices(EVENT_TYPES, weights=EVENT_WEIGHTS, k=1)[0],
        "device_type": random.choice(DEVICE_TYPES),
        "session_id": str(uuid.uuid4()),
        "progress_seconds": random.randint(0, 7200)
    }
    requests.post(PRODUCER_URL, json=payload, timeout=3)


def trigger_aggregator():
    # Агрегируем за вчера — там точно есть данные от backfill
    yesterday = str(date.today() - timedelta(days=1))
    try:
        resp = requests.post(f"{AGGREGATOR_URL}?target_date={yesterday}", timeout=10)
        print(f"  [AGG] {resp.status_code} — {resp.json()}")
    except Exception as e:
        print(f"  [AGG] Ошибка: {e}")


def generate():
    print("=== Traffic Generator started ===")
    print(f"Producer: {PRODUCER_URL}")
    print(f"Aggregator: {AGGREGATOR_URL}")
    print("Waiting 15s for services to become ready...")
    time.sleep(15)

    count = 0
    agg_counter = 0

    while True:
        try:
            # Симулируем случайные "всплески" трафика:
            # каждые ~30 секунд меняем интенсивность
            burst = random.choice([
                (0.05, 0.15),   # нормальная нагрузка ~8-20 rps
                (0.02, 0.08),   # пик ~12-50 rps
                (0.2, 0.5),     # затишье ~2-5 rps
            ])
            batch_size = random.randint(1, 5)  # иногда шлем несколько запросов подряд
            for _ in range(batch_size):
                send_event()
                count += 1

            agg_counter += batch_size

            # Вызываем агрегатор каждые ~100 событий
            if agg_counter >= 100:
                print(f"[{count} events sent] Triggering aggregator...")
                trigger_aggregator()
                agg_counter = 0

            time.sleep(random.uniform(*burst))

        except requests.exceptions.ConnectionError:
            print("Services not ready, retrying in 5s...")
            time.sleep(5)
        except requests.exceptions.RequestException as e:
            print(f"Request error: {e}")
            time.sleep(2)
        except KeyboardInterrupt:
            print(f"\nStopped. Total events sent: {count}")
            break


if __name__ == "__main__":
    generate()
