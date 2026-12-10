from fastapi import FastAPI

from app.api.routes.investigations import router as investigation_router

app = FastAPI(
    title="EnterpriseOS AI",
    description="Autonomous Enterprise AI Agent Platform",
    version="0.1.0"
)

app.include_router(investigation_router)


@app.get("/")
async def root():
    return {
        "application": "EnterpriseOS AI",
        "status": "running",
        "version": "0.1.0"
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}
