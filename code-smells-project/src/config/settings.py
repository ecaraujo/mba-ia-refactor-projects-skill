import os
import secrets
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_urlsafe(32)
DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"
DATABASE_PATH = os.getenv("DATABASE_PATH", str(PROJECT_ROOT / "loja.db"))
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN")
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "5000"))
