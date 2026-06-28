from datetime import datetime

from pydantic import BaseModel, ConfigDict

class ZaprosCreate(BaseModel):
    yuk_ortish_joyi: str
    yuk_ortish_joyi_lat: float
    yuk_ortish_joyi_lng: float
    yuk_tushirish_joyi: str
    yuk_tushirish_joyi_lat: float | None = None
    yuk_tushirish_joyi_lng: float | None = None
    yuklash_sanasi: datetime
    yuk_vazni_tonna: float = 1.0
    yuk_hajmi_m3: float | None = None
    yuk_turi: str = "umumiy"

class ZaprosOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    yuk_ortish_joyi: str
    yuk_tushirish_joyi: str
    yuklash_sanasi: datetime
    yuk_vazni_tonna: float
    yuk_hajmi_m3: float | None
    yuk_turi: str
    created_at: datetime

class MalumotCreate(BaseModel):
    mashina_raqami: str
    joriy_lokatsiya: str
    lat: float
    lng: float
    holati: str = "bo_sh"
    sig_im_tonna: float = 5.0
    hajm_m3: float | None = None
    mashina_turi: str = "yuk_mashinasi"

class MalumotOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    mashina_raqami: str
    joriy_lokatsiya: str
    lat: float
    lng: float
    holati: str
    sig_im_tonna: float
    hajm_m3: float | None
    mashina_turi: str

class AgentTaklifOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    zapros_id: int
    mashina_id: int
    zapros_yaratilgan_vaqti: datetime
    agent_taklif_bergan_vaqti: datetime
    masofa_km: float | None
    distance_score: float | None
    same_region: int | None
    capacity_ratio: float | None
    capacity_score: float | None
    tur_mos: int | None
    ml_score: float | None
    final_score: float | None
    reyting_orni: int | None

class AnalyticsOut(BaseModel):
    jami_zaproslar: int
    jami_takliflar: int
    ortacha_latency_soniya: float
    eng_uzoq_latency_soniya: float
    eng_qisqa_latency_soniya: float
    mos_topilmagan_zaproslar: int
    ortacha_ml_score: float