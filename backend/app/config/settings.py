from pydantic import BaseModel
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[3]

class Settings(BaseModel):
    database_url: str
    n8n_webhook_url: str
    metrics_path: str

settings = Settings(
    database_url=os.environ["DATABASE_URL"],
    n8n_webhook_url=os.environ["N8N_WEBHOOK_URL"],
    metrics_path=os.environ["METRICS_PATH"],
)   
