import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import SessionLocal
from app.models.models import Malumot
from app.services.zapros_generator import LOCATIONS, _random_nearby_point

REGION_CODES = ["01", "10", "30", "40", "50", "60", "70", "75", "85", "90"]

MASHINA_TURLARI_CONFIG = [
    ("yuk_mashinasi",   (2.0, 20.0),  (10.0, 60.0),  0.40),
    ("refrizherator",   (1.0, 10.0),  (5.0,  30.0),  0.20),
    ("kran",            (5.0, 40.0),  None,            0.10),
    ("tanker",          (5.0, 30.0),  (10.0, 60.0),  0.15),
    ("mikroavtobus",    (0.5,  3.0),  (3.0,  15.0),  0.15),
]


def random_plate() -> str:
    region = random.choice(REGION_CODES)
    letters = "".join(random.choices("ABCDEFGHJKLMNPQRSTUVXYZ", k=1))
    digits = "".join(random.choices("0123456789", k=3))
    letters2 = "".join(random.choices("ABCDEFGHJKLMNPQRSTUVXYZ", k=2))
    return f"{region}{letters}{digits}{letters2}"


def random_mashina_turi():
    turlari = [t[0] for t in MASHINA_TURLARI_CONFIG]
    ehtimollar = [t[3] for t in MASHINA_TURLARI_CONFIG]
    return random.choices(turlari, weights=ehtimollar, k=1)[0]


def mashina_params(mashina_turi: str) -> tuple[float, float | None]:
    for tur, sig_diapazon, hajm_diapazon, _ in MASHINA_TURLARI_CONFIG:
        if tur == mashina_turi:
            sig_im = round(random.uniform(*sig_diapazon), 1)
            hajm = round(random.uniform(*hajm_diapazon), 1) if hajm_diapazon else None
            return sig_im, hajm
    return 5.0, None


def seed(n: int = 150):
    db = SessionLocal()
    try:
        created = 0
        for _ in range(n):
            shahar, lat0, lng0 = random.choice(LOCATIONS)
            lat, lng = _random_nearby_point(lat0, lng0, max_km=25.0)
            plate = random_plate()

            exists = db.query(Malumot).filter(Malumot.mashina_raqami == plate).first()
            if exists:
                continue

            mashina_turi = random_mashina_turi()
            sig_im_tonna, hajm_m3 = mashina_params(mashina_turi)

            mashina = Malumot(
                mashina_raqami=plate,
                joriy_lokatsiya=f"{shahar}, {lat:.5f},{lng:.5f}",
                lat=lat,
                lng=lng,
                holati=random.choices(["bo_sh", "band"], weights=[0.75, 0.25], k=1)[0],
                sig_im_tonna=sig_im_tonna,
                hajm_m3=hajm_m3,
                mashina_turi=mashina_turi,
            )
            db.add(mashina)
            created += 1

        db.commit()
        print(f"{created} ta mashina qo'shildi.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
