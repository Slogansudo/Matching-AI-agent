import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.analytics import router as analytics_router
from app.api.routes import router as api_router
from app.scheduler import start_background_tasks, stop_background_tasks

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("matching_agent.main")

app = FastAPI(
    title="Yuk tashish AI matching agent",
    description=(
        "Hybrid (Rule-based + ML) AI agent: zaproslarni avtomatik "
        "generatsiya qilish va eng mos transport vositasini Haversine "
        "masofa + scikit-learn modeli yordamida tavsiya qilish"
    ),
    version="2.0.0",
)

app.include_router(api_router, tags=["asosiy"])
app.include_router(analytics_router, tags=["analitika"])

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    logger.info("Background thread'lar ishga tushirilmoqda...")
    start_background_tasks()

@app.on_event("shutdown")
def on_shutdown():
    logger.info("Background thread'lar to'xtatilmoqda...")
    stop_background_tasks()

@app.get("/health")
def health():
    return {"status": "ok"}
