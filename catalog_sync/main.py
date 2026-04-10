import os, uvicorn
from fastapi import FastAPI
app = FastAPI(title="Catalog Sync", version="0.2.0")

@app.get("/health")
def health(): return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8000)))
