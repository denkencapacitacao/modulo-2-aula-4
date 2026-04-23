import asyncio, json, os
import websockets

async def main():
    url = os.getenv("WS_URL", "ws://api:8000/ws/stream")
    while True:
        try:
            print(f"[client] connecting to {url}")
            async with websockets.connect(url, ping_interval=20, ping_timeout=20) as ws:
                print("[client] connected")
                while True:
                    await ws.send("ready")
                    msg = await ws.recv()
                    try:
                        print(json.dumps(json.loads(msg), indent=2))
                    except Exception:
                        print(msg)
        except Exception as exc:
            print(f"[client] connection unavailable: {exc}")
            await asyncio.sleep(3)

if __name__ == "__main__":
    asyncio.run(main())
