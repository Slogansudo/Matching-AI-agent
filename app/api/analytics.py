from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import AgentTaklif, Zapros
from app.schemas import AnalyticsOut

router = APIRouter()

@router.get("/analitika", response_model=AnalyticsOut)
def get_analytics(db: Session = Depends(get_db)):
    jami_zaproslar = db.query(func.count(Zapros.id)).scalar() or 0
    jami_takliflar = db.query(func.count(AgentTaklif.id)).scalar() or 0

    latency_expr = func.extract(
        "epoch",
        AgentTaklif.agent_taklif_bergan_vaqti - AgentTaklif.zapros_yaratilgan_vaqti,
    )

    stats = db.query(
        func.avg(latency_expr),
        func.max(latency_expr),
        func.min(latency_expr),
    ).first()

    ortacha, eng_uzoq, eng_qisqa = stats if stats else (0, 0, 0)

    mos_topilmagan = (
        db.query(func.count(Zapros.id))
        .outerjoin(AgentTaklif, AgentTaklif.zapros_id == Zapros.id)
        .filter(AgentTaklif.id.is_(None))
        .scalar()
        or 0
    )

    ortacha_ml_score = (
        db.query(func.avg(AgentTaklif.ml_score))
        .filter(AgentTaklif.reyting_orni == 1)
        .scalar()
        or 0
    )

    return AnalyticsOut(
        jami_zaproslar=jami_zaproslar,
        jami_takliflar=jami_takliflar,
        ortacha_latency_soniya=round(ortacha or 0, 2),
        eng_uzoq_latency_soniya=round(eng_uzoq or 0, 2),
        eng_qisqa_latency_soniya=round(eng_qisqa or 0, 2),
        mos_topilmagan_zaproslar=mos_topilmagan,
        ortacha_ml_score=round(ortacha_ml_score, 4),
    )
