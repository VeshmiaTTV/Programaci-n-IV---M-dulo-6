import os


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "cambia-esta-clave-en-produccion")
    KEYDB_URL = os.getenv("KEYDB_URL", "redis://localhost:6379/0")
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"
