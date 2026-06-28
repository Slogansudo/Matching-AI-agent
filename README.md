# Yuk Tashish — Avtomatik Matching Tizimi

Hybrid AI agent: Rule-based filtr + scikit-learn ML yordamida har bir yangi yuk so'rovi uchun eng mos transport vositasini avtomatik tavsiya qiladi. Tashqi AI API ishlatilmaydi — barcha hisob-kitob lokal.

**Yagona tashqi talab**: PostgreSQL.

---

## Qanday ishlaydi

Yangi zapros yaratilganda PostgreSQL trigger yonadi → listener agent ni chaqiradi → agent 4 bosqichda eng mos mashinalarni tanlaydi:

1. **Rule filter** — faqat bo'sh mashinalar, bir hududdagilarga bonus ball
2. **Distance score** — Haversine masofa asosida reyting (`100 / (1 + km)`)
3. **Capacity & tur filter** — yukni ko'tara oladigan va mos turdagi mashinalar ustunlik oladi
4. **ML score** — `GradientBoosting` modeli "mashina bu taklifni qabul qilishi ehtimoli"ni bashorat qiladi

Yakuniy ball = `distance_score + ml_score×100 + rule_bonus + capacity_score`

---

## O'rnatish va ishga tushirish

```powershell
# 1. Muhit
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# 2. PostgreSQL da baza yarating
psql -U postgres -c "CREATE DATABASE load_matching;"

# 3. .env faylini sozlang
copy .env.example .env
# DATABASE_URL ni o'z parolingizga moslang

# 4. Migratsiyalar (4 ta: jadvallar + trigger + yangi ustunlar)
alembic upgrade head

# 5. Demo mashinalar qo'shish (~150 ta, turli turdagi)
python scripts\seed_malumotlar.py

# 6. ML modelni o'qitish (ixtiyoriy — bo'lmasa avto-o'qitiladi)
python -m app.services.ml.train_model

# 7. Ishga tushirish
uvicorn app.main:app --reload --port 8000
```

Bitta buyruq bilan: HTTP API + zapros generatori + PostgreSQL listener — hammasi bitta process ichida ishlaydi.

Swagger UI: `http://localhost:8000/docs`

---

## Ma'lumot modeli

**Zapros** (yuk so'rovi): ortish/tushirish joyi (GPS), yuklash sanasi, `yuk_vazni_tonna`, `yuk_hajmi_m3`, `yuk_turi` (`umumiy / sovutgich / og_ir / xavfli / qurilish`)

**Malumot** (mashina): davlat raqami, joriy GPS joylashuv, `sig_im_tonna`, `hajm_m3`, `mashina_turi` (`yuk_mashinasi / refrizherator / kran / tanker / mikroavtobus`)

**AgentTaklif**: har bir tavsiya uchun barcha oraliq ballar va latency log qilinadi (`masofa_km`, `distance_score`, `capacity_ratio`, `tur_mos`, `ml_score`, `final_score`)

---

## Asosiy API endpointlar

| Method | Path | Tavsif |
|--------|------|--------|
| POST | `/zaproslar` | Yangi zapros qo'shish |
| POST | `/zaproslar/{id}/match` | Matching qo'lda ishga tushirish |
| GET | `/zaproslar/{id}/takliflar` | Zapros uchun tavsiyalar |
| POST | `/malumotlar` | Yangi mashina qo'shish |
| PATCH | `/malumotlar/{id}/holati` | Holatni `bo_sh`/`band` ga o'zgartirish |
| GET | `/analitika` | Latency va matching statistikasi |

---

## Sozlamalar (`.env`)

| Parametr | Default | Tavsif |
|----------|---------|--------|
| `SEARCH_RADIUS_KM` | 50 | Boshlang'ich qidiruv radiusi |
| `MAX_SEARCH_RADIUS_KM` | 500 | Maksimal radius |
| `SAME_REGION_BONUS` | 20 | Bir hududdagi mashina uchun bonus ball |
| `ML_CANDIDATE_COUNT` | 5 | ML ga uzatiladigan eng yaqin nomzodlar soni |
| `DAILY_TARGET_REQUESTS` | 420 | Kunlik maqsadli zaproslar soni |
| `ML_MODEL_PATH` | `app/services/ml/model.pkl` | Model fayli yo'li |