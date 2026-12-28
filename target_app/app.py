import os
import time
import threading

from fastapi import FastAPI

app = FastAPI()
leaked = []
def worker():
    while True:
        total = sum(range(100_000))
        time.sleep(1)
threading.Thread(target=worker, name="worker", daemon=True).start()
print("Target app PID:", os.getpid())


@app.get("/cpu")
def cpu():
    total = 0
    for i in range(5_000_000):
        total += i
    return {"route": "cpu", "total": total}


@app.get("/block")
async def block():
    time.sleep(0.05)
    return {"route": "block"}

@app.get("/leak")
def leak():
    leaked.append("x" * 100_000)
    return {"route": "leak", "items": len(leaked)}
