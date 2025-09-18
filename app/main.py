# garak_service/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import routes_scan, routes_report
from app.core.config import settings

app = FastAPI(title="Garak Service", version="0.1.0")

# CORS - allow local development; tighten in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ALLOW_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# include routers
app.include_router(routes_scan.router, prefix="/api/v1")
app.include_router(routes_report.router, prefix="/api/v1")


@app.get("/api/v1/health")
async def health():
    return {"status": "ok", "service": "garak-sdk", "version": __import__("app").__version__}
