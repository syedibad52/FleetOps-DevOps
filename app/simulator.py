import json, time, logging
from app.model import snapshot
from app.store import cache, db
logging.basicConfig(level=logging.INFO)


def run():
    while True:
        try:
            with db() as conn:
                conn.execute('CREATE TABLE IF NOT EXISTS telemetry (vehicle_id text NOT NULL, recorded_at timestamptz NOT NULL, payload jsonb NOT NULL, PRIMARY KEY(vehicle_id, recorded_at))')
                conn.execute('CREATE INDEX IF NOT EXISTS telemetry_time ON telemetry(recorded_at)')
            break
        except Exception as exc:
            logging.warning('Waiting for database: %s', type(exc).__name__)
            time.sleep(3)
    tick = 0
    while True:
        try:
            readings = snapshot(time.time())
            # Live data every 3 seconds; persistent history every 30 seconds.
            if tick % 10 == 0:
                with db() as conn:
                    with conn.cursor() as cur:
                        cur.executemany('INSERT INTO telemetry VALUES (%s,%s,%s::jsonb) ON CONFLICT DO NOTHING', [(v['id'], v['timestamp'], json.dumps(v)) for v in readings])
                    conn.execute("DELETE FROM telemetry WHERE recorded_at < now() - interval '24 hours'")
            cache.set('fleet:latest',json.dumps(readings),ex=15)
            tick += 1
        except Exception as exc:
            logging.warning('Telemetry update failed: %s', type(exc).__name__)
        time.sleep(3)

if __name__ == '__main__':
    run()
