from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    
    APP_NAME : str
    APP_VERSION : str
    OPENAI_API_KEY : str  
    FILE_ALLOWED_TYPES : list
    FILE_MAX_SIZE : int
    FILE_DEFAULT_CHUNK_SIZE : int
    MONGODB_URI : str
    MONGODB_DATABASE : str
    
    EMBEDDING_BACKEND : str
    GENRATION_BACKEND : str
    
    COHERE_API_KEY : str = None
    OPENAI_API_URL : str = None
    OPENAI_API_KEY : str = None
    
    EMBEDDING_MODEL_SIZE : str = None
    EMBEDDING_MODEL_ID : str = None
    GENRATION_MODEL_ID : str = None
    
    DEFAULT_INPUT_MAX_CHARACTERS : int = None
    GENERATION_DEFAULT_MAX_OUTPUT_TOKENS : int = None
    GENERATION_DEFAULT_TEMPERATURE : float = None
    
    VECTOR_DB_BACKEND : str
    VECTOR_DB_PATH : str
    VECTOR_DB_DISTANCE_METHOD : str = None
    
    
    class Config:
        env_file = ".env"

def get_settings():
    return Settings()
    