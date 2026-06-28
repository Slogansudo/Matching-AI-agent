import logging
import random
from datetime import timedelta

from sqlalchemy.orm import Session

from app.config import settings
from app.models.models import Zapros, utcnow

logger = logging.getLogger("zapros_generator")

LOCATIONS = [
    ("Toshkent", 41.2995, 69.2401),
    ("Samarqand", 39.6542, 66.9597),
    ("Buxoro", 39.7747, 64.4286),
    ("Andijon", 40.7821, 72.3442),
    ("Farg'ona", 40.3864, 71.7864),
    ("Namangan", 40.9983, 71.6726),
    ("Qarshi", 38.8597, 65.7892),
    ("Nukus", 42.4531, 59.6103),
    ("Jizzax", 40.1158, 67.8422),
    ("Termiz", 37.2242, 67.2783),
    ("Guliston", 40.4897, 68.7842),
    ("Navoiy", 40.1031, 65.3686),
]

YUK_TURLARI = ["umumiy", "sovutgich", "og_ir", "xavfli", "qurilish"]

YUK_VAZNI_DIAPAZON = {
    "umumiy": (0.5, 10.0),
    "sovutgich": (0.2, 5.0),
    "og_ir": (5.0, 30.0),
    "xavfli": (0.5, 8.0),
    "qurilish": (2.0, 25.0),
}

YUK_HAJMI_DIAPAZON = {
    "umumiy": (1.0, 40.0),
    "sovutgich": (0.5, 20.0),
    "og_ir": (2.0, 60.0),
    "xavfli": (0.5, 15.0),
    "qurilish": (3.0, 80.0),
}


def _random_nearby_point(lat: float, lng: float, max_km: float = 15.0) -> tuple[float, float]:
    delta_lat = random.uniform(-max_km, max_km) / 111.0
    delta_lng = random.uniform(-max_km, max_km) / 111.0
    return lat + delta_lat, lng + delta_lng


def create_random_zapros(db: Session) -> Zapros:
    ortish_shahar, ortish_lat0, ortish_lng0 = random.choice(LOCATIONS)
    tushirish_shahar, tushirish_lat0, tushirish_lng0 = random.choice(LOCATIONS)

    ortish_lat, ortish_lng = _random_nearby_point(ortish_lat0, ortish_lng0)
    tushirish_lat, tushirish_lng = _random_nearby_point(tushirish_lat0, tushirish_lng0)

    yuk_turi = random.choice(YUK_TURLARI)
    vazn_min, vazn_max = YUK_VAZNI_DIAPAZON[yuk_turi]
    yuk_vazni = round(random.uniform(vazn_min, vazn_max), 2)

    hajm_min, hajm_max = YUK_HAJMI_DIAPAZON[yuk_turi]
    yuk_hajmi = round(random.uniform(hajm_min, hajm_max), 2)

    zapros = Zapros(
        yuk_ortish_joyi=f"{ortish_shahar}, {ortish_lat:.5f},{ortish_lng:.5f}",
        yuk_ortish_joyi_lat=ortish_lat,
        yuk_ortish_joyi_lng=ortish_lng,
        yuk_tushirish_joyi=f"{tushirish_shahar}, {tushirish_lat:.5f},{tushirish_lng:.5f}",
        yuk_tushirish_joyi_lat=tushirish_lat,
        yuk_tushirish_joyi_lng=tushirish_lng,
        yuklash_sanasi=utcnow() + timedelta(hours=random.randint(2, 48)),
        yuk_vazni_tonna=yuk_vazni,
        yuk_hajmi_m3=yuk_hajmi,
        yuk_turi=yuk_turi,
    )
    db.add(zapros)
    db.commit()
    db.refresh(zapros)

    logger.info(
        "Yangi zapros: id=%s, %s -> %s, %s, %.1ft, %.1fm3",
        zapros.id, ortish_shahar, tushirish_shahar, yuk_turi, yuk_vazni, yuk_hajmi,
    )
    return zapros


def pick_next_interval_seconds() -> int:
    min_s, max_s = settings.min_interval_seconds, settings.max_interval_seconds
    target_avg_seconds = (24 * 60 * 60) / settings.daily_target_requests
    target_avg_seconds = max(min_s, min(target_avg_seconds, max_s))

    mid = (min_s + max_s) / 2
    short_avg = (min_s + mid) / 2
    long_avg = (mid + max_s) / 2

    if long_avg == short_avg:
        p_short = 0.5
    else:
        p_short = (long_avg - target_avg_seconds) / (long_avg - short_avg)
    p_short = max(0.0, min(1.0, p_short))

    if random.random() < p_short:
        return int(random.uniform(min_s, mid))
    return int(random.uniform(mid, max_s))
