import json
import logging

from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL

logger = logging.getLogger(__name__)

_client = None


def _get_client() -> Groq:
    global _client
    if not GROQ_API_KEY:
        raise RuntimeError(
            "No se encontró GROQ_API_KEY. Copia .env.example como .env "
            "y añade tu clave (gratis en https://console.groq.com/keys)."
        )
    if _client is None:
        _client = Groq(api_key=GROQ_API_KEY)
    return _client


def analyze_match(match_dataset: dict, pre_reglas: list[dict] | None = None) -> str:
    """
    Envía el partido (+ reglas heurísticas ya detectadas) al modelo
    y devuelve un análisis en texto con las "reglas" tipo apuesta de valor.
    """
    client = _get_client()

    pre_reglas = pre_reglas or []
    stats_summary = json.dumps(match_dataset.get("statistics", {}), ensure_ascii=False)[:4000]

    prompt = f"""
Eres un analista deportivo experto en fútbol. Analiza este partido y detecta
posibles "apuestas de valor" (value bets) basadas SOLO en los datos dados.
No inventes datos que no estén presentes. Si no hay evidencia suficiente,
dilo explícitamente.

Partido: {match_dataset.get('home')} vs {match_dataset.get('away')}
Competición: {match_dataset.get('tournament')}

Reglas heurísticas ya detectadas automáticamente:
{json.dumps(pre_reglas, ensure_ascii=False, indent=2)}

Estadísticas crudas (resumidas):
{stats_summary}

Analiza especialmente:
- Duelos de altura en balón parado (si hay datos de alineación)
- Historial de tarjetas
- Remates esperados vs reales
- Duelos en bandas
- Patrones del historial H2H

Responde en español, en formato de lista, con cada regla detectada,
el razonamiento y tu nivel de confianza (alta/media/baja). Si no hay
suficientes datos para una categoría, indícalo brevemente en vez de inventar.
"""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4,
        max_tokens=800,
    )
    return response.choices[0].message.content
