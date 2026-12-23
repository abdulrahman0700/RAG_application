from pydantic_settings import BaseSettings , SettingsConfigDict


class Sittings(BaseSettings):

    APP_NAME : str
    APP_VERSION : str
    FILE_ALLOWED_TYPES : list
    FILE_MAX_SIZE : int
    FILE_DEFAULT_CHUNK_SIZE:int

    MANGO_URL: str 
    MANGO_DATABASE : str

    class Config:
        env_file = ".env"

def get_sittings():
    return Sittings()