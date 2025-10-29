from pathlib import Path
from pydantic_settings import BaseSettings

import logging

BASE_DIR = Path(__file__).resolve().parent.parent

# Settings class
class Settings(BaseSettings):
    APP_NAME: str = "CGB Bot"

    TELEGRAM_TOKEN: str = ""

    class Config:
        env_file = BASE_DIR / ".env"
        case_sensitive = True

settings = Settings()

#Log configuration
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
