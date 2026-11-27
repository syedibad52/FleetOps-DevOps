import asyncio, json
from pathlib import Path
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, Response
from prometheus_client import Gauge, Counter, generate_latest, CONTENT_TYPE_LATEST
from app.store import cache, db

app = FastAPI(title='FleetOps', version='1.0.0')
REQUESTS = Counter('fleetops_http_requests_total','HTTP requests',['method','status'])
VEHICLES = Gauge('fleetops_vehicles','Vehicles in latest snapshot')
ALERTS = Gauge('fleetops_alerts','Vehicles with alerts')


def latest():
    try:
        return json.loads(cache.get('fleet:latest') or '[]')
    except Exception:
        raise HTTPException(503,'Telemetry store unavailable')

@app.middleware('http')
async def metrics(request, call_next):
    response = await call_next(request)
    REQUESTS.labels(request.method, str(response.status_code)).inc()
    return response

@app.get('/')
def home():
    return FileResponse(Path(__file__).parent / 'static' / 'index.html')

@app.get('/healthz')
def health():
    return {'status':'ok'}

@app.get('/readyz')
def ready():
    try:
        cache.ping()
        with db() as conn:
            conn.execute('SELECT 1')
    except Exception:
        raise HTTPException(503,'Dependencies unavailable')
    return {'status':'ready'}

@app.get('/api/vehicles')
def vehicles():
    return latest()

@app.get('/api/history/{vehicle_id}')
def history(vehicle_id: str):
    try:
        with db() as conn:
            rows = conn.execute('SELECT payload FROM telemetry WHERE vehicle_id=%s ORDER BY recorded_at DESC LIMIT 120',(vehicle_id,)).fetchall()
        return [r[0] for r in rows]
    except Exception:
        raise HTTPException(503,'History unavailable')

@app.get('/metrics')
def prometheus():
    try:
        data = latest()
        VEHICLES.set(len(data))
        ALERTS.set(sum(v['alert'] != 'OK' for v in data))
    except HTTPException:
        VEHICLES.set(0)
        ALERTS.set(0)
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.websocket('/ws')
async def ws(socket: WebSocket):
    await socket.accept()
    try:
        while True:
            try:
                await socket.send_json(await asyncio.to_thread(latest))
            except HTTPException:
                await socket.close(code=1013)
                return
            await asyncio.sleep(3)
    except (WebSocketDisconnect, RuntimeError):
        pass
