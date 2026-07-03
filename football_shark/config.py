import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "database.db")

# Cuántos partidos analizar por ejecución (para no saturar la API gratuita)
MAX_MATCHES_PER_RUN = int(os.getenv("MAX_MATCHES_PER_RUN", 8))

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    )
}
