"""
Scraper básico contra la API pública de SofaScore.

AVISO: los endpoints de SofaScore no son una API oficial/documentada.
Pueden cambiar sin aviso y su uso masivo puede violar los términos de
servicio del sitio. Úsalo con moderación (pocas peticiones, con pausas)
y para uso personal.
"""

import requests
import logging
from datetime import datetime, timezone

from config import HEADERS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_URL = "https://api.sofascore.com/api/v1"


def get_upcoming_matches(date: str | None = None) -> list[dict]:
    """
    Devuelve los partidos programados para una fecha (formato YYYY-MM-DD).
    Si no se indica fecha, usa la de hoy.
    """
    if date is None:
        date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    url = f"{BASE_URL}/sport/football/scheduled-events/{date}"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
    except requests.RequestException as e:
        logger.error(f"Error obteniendo partidos: {e}")
        return []

    data = resp.json()
    matches = []
    for event in data.get("events", []):
        try:
            matches.append({
                "id": event["id"],
                "home": event["homeTeam"]["name"],
                "away": event["awayTeam"]["name"],
                "tournament": event.get("tournament", {}).get("name", ""),
                "start_timestamp": event.get("startTimestamp"),
            })
        except KeyError:
            continue
    return matches


def get_match_statistics(match_id: int) -> dict:
    """Estadísticas del partido (remates, posesión, tarjetas, córners...)."""
    url = f"{BASE_URL}/event/{match_id}/statistics"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as e:
        logger.warning(f"Sin estadísticas para el partido {match_id}: {e}")
        return {}


def get_h2h(match_id: int) -> dict:
    """Historial de enfrentamientos directos entre los dos equipos."""
    url = f"{BASE_URL}/event/{match_id}/h2h/events"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as e:
        logger.warning(f"Sin H2H para el partido {match_id}: {e}")
        return {}


def get_lineups(match_id: int) -> dict:
    """Alineaciones (útil para detectar duelos de altura en balón parado)."""
    url = f"{BASE_URL}/event/{match_id}/lineups"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as e:
        logger.warning(f"Sin alineaciones para el partido {match_id}: {e}")
        return {}


def build_match_dataset(match: dict) -> dict:
    """Combina estadísticas, H2H y alineaciones en un único diccionario."""
    match_id = match["id"]
    return {
        **match,
        "statistics": get_match_statistics(match_id),
        "h2h": get_h2h(match_id),
        "lineups": get_lineups(match_id),
    }
