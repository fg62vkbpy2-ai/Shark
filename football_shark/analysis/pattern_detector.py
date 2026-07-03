"""
Reglas heurísticas simples que no dependen de IA, sobre las estadísticas
crudas devueltas por SofaScore. Sirven como pre-filtro antes de pasarle
el partido al analizador con IA (ai/analyzer.py).
"""

import pandas as pd


def _get_stat(groups: list[dict], group_name: str, stat_name: str):
    """Busca un valor concreto dentro del JSON de estadísticas de SofaScore."""
    for group in groups:
        if group.get("groupName") != group_name:
            continue
        for item in group.get("statisticsItems", []):
            if item.get("name") == stat_name:
                return item
    return None


def detect_patterns(match_dataset: dict) -> list[dict]:
    """
    Devuelve una lista de "reglas" detectadas, cada una con:
    {"regla": str, "razon": str, "confianza": "alta"/"media"/"baja"}
    """
    reglas = []
    stats = match_dataset.get("statistics", {})
    periods = stats.get("statistics", [])
    all_groups = []
    for period in periods:
        if period.get("period") == "ALL":
            all_groups = period.get("groups", [])
            break

    # Ejemplo: exceso de córners vs remates a puerta -> posible mercado de córners
    corners = _get_stat(all_groups, "Match overview", "Corner kicks")
    shots_on_target = _get_stat(all_groups, "Shots", "Shots on target")

    if corners and shots_on_target:
        try:
            home_corners = int(corners.get("home", 0))
            away_corners = int(corners.get("away", 0))
            total_corners = home_corners + away_corners
            if total_corners >= 10:
                reglas.append({
                    "regla": "Alto volumen de córners",
                    "razon": f"Total combinado de {total_corners} córners en el partido.",
                    "confianza": "media",
                })
        except (TypeError, ValueError):
            pass

    # Ejemplo: tarjetas -> posible mercado de tarjetas
    cards = _get_stat(all_groups, "Match overview", "Yellow cards")
    if cards:
        try:
            total_cards = int(cards.get("home", 0)) + int(cards.get("away", 0))
            if total_cards >= 5:
                reglas.append({
                    "regla": "Partido con muchas tarjetas",
                    "razon": f"{total_cards} tarjetas amarillas combinadas.",
                    "confianza": "media",
                })
        except (TypeError, ValueError):
            pass

    return reglas


def matches_to_dataframe(matches: list[dict]) -> pd.DataFrame:
    """Convierte una lista de partidos en un DataFrame para análisis rápido."""
    return pd.DataFrame(matches)
