from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/load_matching"

    ml_model_path: str = "app/services/ml/model.pkl"

    search_radius_km: float = 50.0
    search_radius_step_km: float = 50.0
    max_search_radius_km: float = 500.0

    same_region_bonus: float = 20.0
    same_region_radius_km: float = 30.0

    ml_candidate_count: int = 5

    min_interval_seconds: int = 60
    max_interval_seconds: int = 600
    daily_target_requests: int = 420

settings = Settings()