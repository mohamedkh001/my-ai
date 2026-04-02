from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "FaceMatch Secure"
    db_url: str = "sqlite:///./data/facematch.db"
    embedding_dim: int = 512
    faiss_index_path: str = "./data/embeddings.faiss"
    faiss_ids_path: str = "./data/faiss_ids.npy"

    encryption_key: str = "replace-with-32-byte-urlsafe-base64-key"

    jwt_secret: str = "replace-with-long-random-secret"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    insightface_model: str = "buffalo_l"
    insightface_det_size: int = 640

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
