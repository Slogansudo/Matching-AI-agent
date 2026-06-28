from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base

def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)

class Zapros(Base):
    __tablename__ = "zaproslar"

    id = Column(Integer, primary_key=True, autoincrement=True)

    yuk_ortish_joyi = Column(String(255), nullable=False)
    yuk_ortish_joyi_lat = Column(Float, nullable=False)
    yuk_ortish_joyi_lng = Column(Float, nullable=False)

    yuk_tushirish_joyi = Column(String(255), nullable=False)
    yuk_tushirish_joyi_lat = Column(Float, nullable=True)
    yuk_tushirish_joyi_lng = Column(Float, nullable=True)

    yuklash_sanasi = Column(DateTime, nullable=False)

    yuk_vazni_tonna = Column(Float, nullable=False, default=1.0)
    yuk_hajmi_m3 = Column(Float, nullable=True)
    yuk_turi = Column(String(50), nullable=False, default="umumiy")

    created_at = Column(DateTime, default=utcnow, nullable=False)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    takliflar = relationship("AgentTaklif", back_populates="zapros")

class Malumot(Base):
    __tablename__ = "malumotlar"

    id = Column(Integer, primary_key=True, autoincrement=True)

    mashina_raqami = Column(String(20), nullable=False, unique=True, index=True)
    joriy_lokatsiya = Column(String(255), nullable=False)
    lat = Column(Float, nullable=False, index=True)
    lng = Column(Float, nullable=False, index=True)

    holati = Column(String(50), default="bo_sh", nullable=False)

    sig_im_tonna = Column(Float, nullable=False, default=5.0)
    hajm_m3 = Column(Float, nullable=True)
    mashina_turi = Column(String(50), nullable=False, default="yuk_mashinasi")

    created_at = Column(DateTime, default=utcnow, nullable=False)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    takliflar = relationship("AgentTaklif", back_populates="mashina")

class AgentTaklif(Base):
    __tablename__ = "agent_takliflari"

    id = Column(Integer, primary_key=True, autoincrement=True)

    zapros_id = Column(Integer, ForeignKey("zaproslar.id"), nullable=False, index=True)
    mashina_id = Column(Integer, ForeignKey("malumotlar.id"), nullable=False, index=True)

    zapros_yaratilgan_vaqti = Column(DateTime, nullable=False)
    agent_taklif_bergan_vaqti = Column(DateTime, nullable=False)

    masofa_km = Column(Float, nullable=True)
    distance_score = Column(Float, nullable=True)
    same_region = Column(Integer, nullable=True)
    capacity_ratio = Column(Float, nullable=True)
    capacity_score = Column(Float, nullable=True)
    tur_mos = Column(Integer, nullable=True)
    ml_score = Column(Float, nullable=True)
    final_score = Column(Float, nullable=True)
    reyting_orni = Column(Integer, nullable=True)

    created_at = Column(DateTime, default=utcnow, nullable=False)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    zapros = relationship("Zapros", back_populates="takliflar")
    mashina = relationship("Malumot", back_populates="takliflar")