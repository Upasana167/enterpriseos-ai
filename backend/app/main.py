
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.investigations import router as investigation_router

app = FastAPI(
    title="EnterpriseOS AI",
    description="Autonomous Enterprise AI Agent Platform",
    version="0.1.0"
)

# Allow the local React development server.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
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
