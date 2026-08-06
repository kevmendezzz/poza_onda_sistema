import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "clave-secreta-comandas-utm-2025")

    DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
    DB_PORT = int(os.environ.get("DB_PORT", 3306))
    
    DB_USER = os.environ.get("DB_USER", "root")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
    
    DB_NAME = os.environ.get("DB_NAME", "sistema_gestion")

    COCINA_POLL_SEGUNDOS = 5