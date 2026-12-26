from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from pydantic import SecretStr
class Settings(BaseSettings):
    APP_NAME: str
    APP_VERSION: str
    # ✅ تصحيح: شلنا OPENAI_API_KEY من هنا لأنه متعرف تاني تحت في LLM Config (تعريف مكرر)
    FILE_ALLOWED_TYPES: list
    FILE_MAX_SIZE: int
    FILE_DEFAULT_CHUNK_SIZE: int
    #========================Vector Database Config=====================
    VECTORDATABASE_BACKEND: str
    VECTORDATABASE_DISTANCE_METHOD: str
    VECTORDATABASE_QDRANT_DB_PATH: Path
    # ✅ تصحيح: غيرنا العنوان وشلنا متغيرات MONGODB لأن المشروع بقى على Postgres
    #========================PostgreSQL Config=====================
    POSTGRES_USERNAME: str
    POSTGRES_PASSWORD: str
    POSTGRES_HOST: str
    POSTGRES_PORT: int
    POSTGRES_MAIN_DATABASE: str
    #========================LLM Config=====================
    GENERATION_BACKEND:str
    EMBEDDING_BACKEND:str

    OPENAI_API_KEY:str=None
    OPENAI_BASE_URL:str=None
    CHOHERE_API_KEY:str=None

    GENERATION_MODEL_ID:str=None
    EMBEDDING_MODEL_ID:str=None
    EMBEDDING_MODEL_SIZE:int=None
    #========================Input Config=====================
    INPUT_DEFAULT_MAX_CHARACTERS:int=None
    GENERATION_DEFAULT_MAX_TOKENS:int=None
    GENERATION_DEFAULT_TEMPRATURE:float=None
    
    #========================Template Config=====================
    DEFAULT_LANGUAGE:str="en"   
        
    class Config:
        env_file = ".env"

def get_settings():
    return Settings()