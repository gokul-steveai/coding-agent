from fastapi import FastAPI

from api.routes import router

app = FastAPI(
    title="Multi-Agent Graph Orchestrator",
    description="Decoupled Multi-Agent Core Optimized for Resiliency & Non-Blocking Async Threads",
    version="2.0.0",
)

# Connect modular route endpoints
app.include_router(router)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
