from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic_settings import BaseSettings
from .routers.agent1 import router as agent1_router
from .routers.agent2 import router as agent2_router


class Settings(BaseSettings):
    # Allow common Vite ports by default; can be overridden via env ALLOWED_ORIGINS or set to '*'
    allowed_origins: str = (
        "http://localhost:5173,http://127.0.0.1:5173,"
        "http://localhost:5174,http://127.0.0.1:5174"
    )

    class Config:
        env_prefix = ""
        env_file = ".env"
        case_sensitive = False


settings = Settings()

app = FastAPI(title="BeamMetrics AI Agents API", version="0.1.0")

origins_raw = [o.strip() for o in settings.allowed_origins.split(",") if o.strip()]
allow_all = len(origins_raw) == 1 and origins_raw[0] == "*"
origins = ["*"] if allow_all else origins_raw

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False if allow_all else True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(agent1_router, prefix="/api/agent1", tags=["agent1"]) 
app.include_router(agent2_router, prefix="/api/agent2", tags=["agent2"]) 


@app.get("/api/health")
async def health():
    return {"status": "ok"} 