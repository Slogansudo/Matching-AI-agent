import logging
import select
import threading

import psycopg

from app.config import settings
from app.database import SessionLocal
from app.services.matching_agent import process_zapros
from app.services.zapros_generator import create_random_zapros, pick_next_interval_seconds

logger = logging.getLogger("matching_agent.scheduler")

_stop_event = threading.Event()

def _generator_loop() -> None:
    logger.info("Zapros generatori ishga tushdi.")
    while not _stop_event.is_set():
        db = SessionLocal()
        try:
            zapros = create_random_zapros(db)
            logger.info("Yangi zapros yaratildi (id=%s)", zapros.id)
        except Exception:
            logger.exception("Zapros yaratishda xatolik")
        finally:
            db.close()

        next_interval = pick_next_interval_seconds()
        logger.info("Keyingi zapros %ss dan keyin", next_interval)
        _stop_event.wait(timeout=next_interval)

def _listener_loop() -> None:
    dsn = settings.database_url.replace("postgresql+psycopg://", "postgresql://")

    conn = psycopg.connect(dsn, autocommit=True)
    conn.execute("LISTEN yangi_zapros;")
    logger.info("yangi_zapros kanaliga obuna bo'lindi, kutilmoqda...")

    try:
        while not _stop_event.is_set():

            if select.select([conn], [], [], 2) == ([], [], []):
                continue

            for notify in conn.notifies():
                zapros_id = int(notify.payload)
                logger.info("Yangi zapros signali keldi: id=%s", zapros_id)

                db = SessionLocal()
                try:
                    process_zapros(db, zapros_id)
                except Exception:
                    logger.exception(
                        "Zapros id=%s ni qayta ishlashda xatolik", zapros_id
                    )
                    db.rollback()
                finally:
                    db.close()
    finally:
        conn.close()
        logger.info("Listener to'xtatildi.")

def start_background_tasks() -> None:
    threading.Thread(target=_generator_loop, name="zapros-generator", daemon=True).start()
    threading.Thread(target=_listener_loop, name="pg-listener", daemon=True).start()

def stop_background_tasks() -> None:
    _stop_event.set()