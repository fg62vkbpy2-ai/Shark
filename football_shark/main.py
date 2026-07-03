import logging
from tqdm import tqdm

from config import MAX_MATCHES_PER_RUN
from scrapers.sofascore import get_upcoming_matches, build_match_dataset
from analysis.pattern_detector import detect_patterns
from ai.analyzer import analyze_match
from data.database import init_db, save_match, save_analysis, get_recent_analyses

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    init_db()

    print("🔍 Buscando partidos del día...")
    matches = get_upcoming_matches()[:MAX_MATCHES_PER_RUN]

    if not matches:
        print("No se encontraron partidos (revisa tu conexión o el endpoint de SofaScore).")
        return

    for match in tqdm(matches, desc="Analizando partidos"):
        print(f"\n📊 {match['home']} vs {match['away']} ({match['tournament']})")

        dataset = build_match_dataset(match)
        save_match(match)

        reglas = detect_patterns(dataset)

        try:
            analysis_text = analyze_match(dataset, pre_reglas=reglas)
        except RuntimeError as e:
            print(f"⚠️  {e}")
            continue

        print(analysis_text)
        save_analysis(match["id"], analysis_text)

    print("\n✅ Listo. Últimos análisis guardados:")
    for row in get_recent_analyses(limit=5):
        print(f" - {row['home']} vs {row['away']} ({row['created_at']})")


if __name__ == "__main__":
    main()
