import logging

from sqlalchemy.orm import Session

from app.config import settings
from app.models.models import AgentTaklif, Malumot, Zapros, utcnow
from app.services.cache import get_cached_bo_sh_mashinalar, set_cached_bo_sh_mashinalar
from app.services.geo import bounding_box, haversine_km, is_same_region
from app.services.ml.dataset import tur_mos_mi
from app.services.ml.predict import predict_acceptance_probability

logger = logging.getLogger("matching_agent")

def _get_bo_sh_mashinalar(db: Session) -> list[dict]:
    cached = get_cached_bo_sh_mashinalar()
    if cached is not None:
        return cached

    rows = db.query(Malumot).filter(Malumot.holati == "bo_sh").all()
    mashinalar = [
        {
            "id": row.id,
            "mashina_raqami": row.mashina_raqami,
            "lat": row.lat,
            "lng": row.lng,
            "holati": row.holati,
            "sig_im_tonna": row.sig_im_tonna,
            "hajm_m3": row.hajm_m3,
            "mashina_turi": row.mashina_turi,
        }
        for row in rows
    ]
    set_cached_bo_sh_mashinalar(mashinalar)
    return mashinalar

def _capacity_score(capacity_ratio: float) -> float:
    if capacity_ratio <= 1.0:
        return 20.0 * (1.0 - capacity_ratio * 0.3)
    penalty = min((capacity_ratio - 1.0) * 30.0, 40.0)
    return max(0.0, 20.0 - penalty)

def find_nearby_candidates(
    db: Session,
    lat: float,
    lng: float,
    yuk_vazni_tonna: float,
    yuk_hajmi_m3: float | None,
    yuk_turi: str,
) -> list[dict]:
    bo_sh_mashinalar = _get_bo_sh_mashinalar(db)
    radius = settings.search_radius_km

    while radius <= settings.max_search_radius_km:
        min_lat, max_lat, min_lng, max_lng = bounding_box(lat, lng, radius)

        candidates = []
        for row in bo_sh_mashinalar:
            if not (min_lat <= row["lat"] <= max_lat and min_lng <= row["lng"] <= max_lng):
                continue

            d = haversine_km(lat, lng, row["lat"], row["lng"])
            if d > radius:
                continue

            same_region = is_same_region(d, settings.same_region_radius_km)

            sig_im = row["sig_im_tonna"] or 5.0
            capacity_ratio = yuk_vazni_tonna / sig_im

            hajm_m3_mashina = row["hajm_m3"]
            if yuk_hajmi_m3 and hajm_m3_mashina:
                volume_ratio = yuk_hajmi_m3 / hajm_m3_mashina
            else:
                volume_ratio = 0.5

            tur_mos = tur_mos_mi(yuk_turi, row["mashina_turi"])

            cap_score = _capacity_score(capacity_ratio)

            candidates.append({
                "id": row["id"],
                "mashina_raqami": row["mashina_raqami"],
                "lat": row["lat"],
                "lng": row["lng"],
                "holati": row["holati"],
                "sig_im_tonna": sig_im,
                "hajm_m3": hajm_m3_mashina,
                "mashina_turi": row["mashina_turi"],
                "masofa_km": d,
                "same_region": same_region,
                "distance_score": 100.0 / (1.0 + d),
                "rule_bonus": settings.same_region_bonus if same_region else 0.0,
                "capacity_ratio": capacity_ratio,
                "volume_ratio": volume_ratio,
                "tur_mos": tur_mos,
                "capacity_score": cap_score,
            })

        if candidates:
            candidates.sort(key=lambda c: c["masofa_km"])
            return candidates

        radius += settings.search_radius_step_km

    return []

def score_candidates_with_ml(candidates: list[dict], delay_minutes: float) -> list[dict]:
    ml_inputs = [
        {
            "distance_km": c["masofa_km"],
            "same_region": int(c["same_region"]),
            "delay_minutes": delay_minutes,
            "capacity_ratio": c["capacity_ratio"],
            "volume_ratio": c["volume_ratio"],
            "tur_mos": c["tur_mos"],
        }
        for c in candidates
    ]

    ml_scores = predict_acceptance_probability(ml_inputs)

    for candidate, ml_score in zip(candidates, ml_scores):
        candidate["ml_score"] = ml_score
        candidate["final_score"] = (
            candidate["distance_score"]
            + ml_score * 100.0
            + candidate["rule_bonus"]
            + candidate["capacity_score"]
        )

    candidates.sort(key=lambda c: c["final_score"], reverse=True)
    return candidates

def process_zapros(db: Session, zapros_id: int) -> list[AgentTaklif]:
    zapros = db.query(Zapros).filter(Zapros.id == zapros_id).first()
    if zapros is None:
        logger.warning("Zapros topilmadi: id=%s", zapros_id)
        return []

    start_processing = utcnow()

    candidates = find_nearby_candidates(
        db,
        zapros.yuk_ortish_joyi_lat,
        zapros.yuk_ortish_joyi_lng,
        zapros.yuk_vazni_tonna,
        zapros.yuk_hajmi_m3,
        zapros.yuk_turi,
    )

    if not candidates:
        logger.info("Zapros id=%s uchun mos mashina topilmadi", zapros_id)
        return []

    top_candidates = candidates[: settings.ml_candidate_count]
    delay_minutes = (start_processing - zapros.created_at).total_seconds() / 60.0
    ranked = score_candidates_with_ml(top_candidates, delay_minutes)

    taklif_vaqti = utcnow()

    saved: list[AgentTaklif] = []
    for orin, candidate in enumerate(ranked, start=1):
        taklif = AgentTaklif(
            zapros_id=zapros.id,
            mashina_id=candidate["id"],
            zapros_yaratilgan_vaqti=zapros.created_at,
            agent_taklif_bergan_vaqti=taklif_vaqti,
            masofa_km=candidate["masofa_km"],
            distance_score=candidate["distance_score"],
            same_region=candidate["same_region"],
            capacity_ratio=candidate["capacity_ratio"],
            capacity_score=candidate["capacity_score"],
            tur_mos=candidate["tur_mos"],
            ml_score=candidate["ml_score"],
            final_score=candidate["final_score"],
            reyting_orni=orin,
        )
        db.add(taklif)
        saved.append(taklif)

    db.commit()

    latency = (taklif_vaqti - zapros.created_at).total_seconds()
    logger.info(
        "Zapros id=%s -> %s ta tavsiya, latency=%.2fs, eng_yaxshi=%s (score=%.1f, tur_mos=%s)",
        zapros_id,
        len(saved),
        latency,
        ranked[0]["mashina_raqami"],
        ranked[0]["final_score"],
        bool(ranked[0]["tur_mos"]),
    )

    return saved
