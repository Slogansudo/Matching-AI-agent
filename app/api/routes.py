import logging

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import AgentTaklif, Malumot, Zapros
from app.schemas import (
    AgentTaklifOut,
    MalumotCreate,
    MalumotOut,
    ZaprosCreate,
    ZaprosOut,
)
from app.services.cache import invalidate_bo_sh_mashinalar_cache
from app.services.matching_agent import process_zapros

logger = logging.getLogger("matching_agent.api")

router = APIRouter()

class MalumotHolatiUpdate(BaseModel):
    holati: str

@router.post("/zaproslar", response_model=ZaprosOut)
def create_zapros(payload: ZaprosCreate, db: Session = Depends(get_db)):
    zapros = Zapros(**payload.model_dump())
    db.add(zapros)
    db.commit()
    db.refresh(zapros)
    return zapros

@router.get("/zaproslar", response_model=list[ZaprosOut])
def list_zaproslar(limit: int = 100, db: Session = Depends(get_db)):
    return db.query(Zapros).order_by(Zapros.created_at.desc()).limit(limit).all()

@router.get("/zaproslar/{zapros_id}", response_model=ZaprosOut)
def get_zapros(zapros_id: int, db: Session = Depends(get_db)):
    zapros = db.query(Zapros).filter(Zapros.id == zapros_id).first()
    if zapros is None:
        raise HTTPException(status_code=404, detail="Zapros topilmadi")
    return zapros

@router.get("/agent_takliflari", response_model=list[AgentTaklifOut])
def list_recent_takliflar(limit: int = 50, db: Session = Depends(get_db)):
    return db.query(AgentTaklif).order_by(AgentTaklif.created_at.desc()).limit(limit).all()

@router.post("/zaproslar/{zapros_id}/match", response_model=list[AgentTaklifOut])
def trigger_match(zapros_id: int, db: Session = Depends(get_db)):
    zapros = db.query(Zapros).filter(Zapros.id == zapros_id).first()
    if zapros is None:
        raise HTTPException(status_code=404, detail="Zapros topilmadi")
    return process_zapros(db, zapros_id)

@router.get("/zaproslar/{zapros_id}/takliflar", response_model=list[AgentTaklifOut])
def get_takliflar(zapros_id: int, db: Session = Depends(get_db)):
    return (
        db.query(AgentTaklif)
        .filter(AgentTaklif.zapros_id == zapros_id)
        .order_by(AgentTaklif.reyting_orni)
        .all()
    )

@router.post("/malumotlar", response_model=MalumotOut)
def create_malumot(payload: MalumotCreate, db: Session = Depends(get_db)):
    mashina = Malumot(**payload.model_dump())
    db.add(mashina)
    db.commit()
    db.refresh(mashina)
    invalidate_bo_sh_mashinalar_cache()
    return mashina

@router.get("/malumotlar", response_model=list[MalumotOut])
def list_malumotlar(db: Session = Depends(get_db)):
    return db.query(Malumot).all()

@router.patch("/malumotlar/{malumot_id}/holati", response_model=MalumotOut)
def update_malumot_holati(
    malumot_id: int, payload: MalumotHolatiUpdate, db: Session = Depends(get_db)
):
    mashina = db.query(Malumot).filter(Malumot.id == malumot_id).first()
    if mashina is None:
        raise HTTPException(status_code=404, detail="Mashina topilmadi")

    mashina.holati = payload.holati
    db.commit()
    db.refresh(mashina)
    invalidate_bo_sh_mashinalar_cache()
    return mashina
