import asyncio, json, os
from contextlib import suppress
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from kafka import KafkaConsumer
import uvicorn

app = FastAPI()

class Manager:
    def __init__(self):
        self.connections = []

    async def connect(self, ws):
        await ws.accept()
        self.connections.append(ws)

    def disconnect(self, ws):
        with suppress(ValueError):
            self.connections.remove(ws)

    async def broadcast(self, payload):
        dead = []
        for ws in self.connections:
            try:
                await ws.send_json(payload)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws)

manager = Manager()

def build_consumer():
    return KafkaConsumer(
        os.getenv("KAFKA_TOPIC", "raw-data"),
        bootstrap_servers=os.getenv("KAFKA_BROKER", "kafka:9092"),
        group_id=os.getenv("KAFKA_GROUP_ID", "broadcast-group"),
        auto_offset_reset="earliest",
        enable_auto_commit=True,
        value_deserializer=lambda value: json.loads(value.decode("utf-8")),
    )

async def kafka_loop():
    while True:
        try:
            consumer = await asyncio.to_thread(build_consumer)
            while True:
                message = await asyncio.to_thread(next, consumer)
                await manager.broadcast(message.value)
        except Exception as exc:
            print(f"[api] consumer restart after error: {exc}")
            await asyncio.sleep(3)

@app.on_event("startup")
async def startup():
    app.state.task = asyncio.create_task(kafka_loop())

@app.on_event("shutdown")
async def shutdown():
    task = getattr(app.state, "task", None)
    if task:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task

@app.get("/health")
async def health():
    return {"status": "ok", "clients": len(manager.connections)}

@app.websocket("/ws/stream")
async def stream(ws: WebSocket):
    await manager.connect(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(ws)
    except Exception:
        manager.disconnect(ws)

if __name__ == "__main__":
    uvicorn.run("app:app", host=os.getenv("API_HOST", "0.0.0.0"), port=int(os.getenv("API_PORT", "8000")))
