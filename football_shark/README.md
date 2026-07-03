# Football Shark

Proyecto de análisis de partidos de fútbol: obtiene datos de SofaScore,
detecta patrones estadísticos y usa un LLM (Groq/Llama) para generar
un análisis en texto tipo "reglas de valor".

## Requisitos
- Python 3.10+
- Cuenta gratuita en https://console.groq.com/keys

## Instalación

```bash
cd football_shark
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edita .env y pon tu GROQ_API_KEY
```

## Uso

```bash
python main.py
```

Esto:
1. Busca los partidos programados para hoy en SofaScore.
2. Descarga estadísticas, H2H y alineaciones de cada uno.
3. Aplica reglas heurísticas simples (analysis/pattern_detector.py).
4. Envía el resumen al modelo de IA para un análisis más completo.
5. Guarda todo en `data/database.db` (SQLite).

## Notas importantes

- Los endpoints de SofaScore usados aquí **no son una API pública
  documentada**; pueden cambiar sin aviso. Usa el proyecto con
  moderación y para uso personal.
- Nada de esto es asesoramiento financiero ni garantiza resultados en
  apuestas. Las cuotas y mercados de apuestas implican riesgo real de
  pérdida de dinero.
- Puedes ajustar `MAX_MATCHES_PER_RUN` en `.env` para limitar cuántos
  partidos se analizan por ejecución (útil si usas el plan gratuito
  de Groq).

## Próximos pasos posibles
- Programar la ejecución diaria con `schedule` o un cron job.
- Añadir más reglas heurísticas en `pattern_detector.py`.
- Exportar los análisis a un dashboard (por ejemplo con Streamlit).
