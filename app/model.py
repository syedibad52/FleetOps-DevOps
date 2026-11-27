import math
from datetime import datetime, timezone


def snapshot(t: float, count: int = 50) -> list[dict]:
    result = []
    for i in range(count):
        phase = t / 65 + i * 0.71
        fuel = round(5 + 94 * (0.5 + 0.5 * math.sin(t / 720 + i)), 1)
        temp = round(82 + 25 * (0.5 + 0.5 * math.sin(t / 100 + i * 1.9)), 1)
        speed = round(22 + 30 * (0.5 + 0.5 * math.cos(phase)), 1)
        alert = 'Engine hot' if temp > 103 else 'Low fuel' if fuel < 15 else 'OK'
        result.append({'id': f'VH-{i+1:03}', 'lat': 12.9716 + (0.015 + (i%5)*0.004)*math.sin(phase), 'lon': 77.5946 + (0.018 + (i%5)*0.004)*math.cos(phase), 'speed':speed, 'fuel':fuel, 'temperature':temp, 'alert':alert, 'timestamp':datetime.fromtimestamp(t,timezone.utc).isoformat()})
    return result
