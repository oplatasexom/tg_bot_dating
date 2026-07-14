from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
  
    BOT_TOKEN: str 
    DATABASE_URL: str 
    REDIS_URL: str 


    S3_ENDPOINT: str 
    S3_ACCESS_KEY: str 
    S3_SECRET_KEY: str
    S3_BUCKET_NAME: str 
    S3_PUBLIC_URL: str 
    ADMIN_SECRET_KEY: str
    ADMIN_USERNAME: str 
    ADMIN_PASSWORD: str



    class Config:
        env_file = ".env"  
        env_file_encoding = "utf-8"
        extra = "ignore"

settings = Settings()
