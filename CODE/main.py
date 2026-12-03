"""
Palmeiras em Números 2.0 — bot do X (Twitter).

Fluxo diário:
 1. Verifica se há jogo do Palmeiras hoje (API-Football).
 2. Se houver: posta preview/stats daquele jogo.
 3. Se não houver: posta uma estatística curiosa da temporada,
    evitando repetir o mesmo tipo usado recentemente.

Uso:
    python main.py              # roda normalmente e posta no X
    python main.py --dry-run    # gera o texto e só imprime, não publica
"""
import argparse
import datetime
import logging
import sys
from zoneinfo import ZoneInfo

import api_client
import config
import state
import stats_engine
import twitter_client

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(config.LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("palmeiras_bot.main")


def today_str() -> str:
    tz = ZoneInfo(config.TIMEZONE)
    return datetime.datetime.now(tz).strftime("%Y-%m-%d")


def run_matchday(fixture: dict, bot_state: dict, dry_run: bool) -> bool:
    fixture_id = fixture.get("fixture", {}).get("id")

    if fixture_id and state.already_posted_fixture(bot_state, fixture_id):
        logger.info("Já postamos sobre o fixture %s hoje, pulando.", fixture_id)
        return False

    home_id = fixture.get("teams", {}).get("home", {}).get("id")
    away_id = fixture.get("teams", {}).get("away", {}).get("id")
    h2h = []
    try:
        if home_id and away_id:
            h2h = api_client.get_head_to_head(home_id, away_id, last=5)
    except Exception:
        logger.warning("Falha ao buscar head-to-head, seguindo sem ele.", exc_info=True)

    text = stats_engine.build_matchday_post(fixture, h2h)
    logger.info("Post de dia de jogo gerado:\n%s", text)

    twitter_client.post_tweet(text, dry_run=dry_run)
    state.register_post(bot_state, post_type="matchday", fixture_id=fixture_id)
    return True


def run_non_matchday(bot_state: dict, dry_run: bool) -> bool:
    team_stats = None
    top_scorers = None
    top_assists = None
    standings_row = None

    try:
        team_stats = api_client.get_team_statistics()
    except Exception:
        logger.warning("Falha ao buscar teams/statistics.", exc_info=True)

    try:
        top_scorers = api_client.get_top_scorers()
    except Exception:
        logger.warning("Falha ao buscar top scorers.", exc_info=True)

    try:
        top_assists = api_client.get_top_assists()
    except Exception:
        logger.warning("Falha ao buscar top assists.", exc_info=True)

    try:
        standings = api_client.get_standings()
        standings_row = next(
            (row for row in standings if row.get("team", {}).get("id") == config.TEAM_ID),
            None,
        )
    except Exception:
        logger.warning("Falha ao buscar standings.", exc_info=True)

    exclude_keys = set(bot_state.get("recent_stat_keys", []))
    stat_key, text = stats_engine.build_non_matchday_post(
        team_stats=team_stats,
        top_scorers=top_scorers,
        top_assists=top_assists,
        standings_row=standings_row,
        exclude_keys=exclude_keys,
    )

    if not text:
        logger.warning("Nenhum stat disponível para postar hoje (API pode ter falhado em tudo).")
        return False

    logger.info("Post de dia sem jogo gerado (%s):\n%s", stat_key, text)
    twitter_client.post_tweet(text, dry_run=dry_run)
    state.register_post(bot_state, post_type="non_matchday", stat_key=stat_key)
    return True


def main():
    parser = argparse.ArgumentParser(description="Bot Palmeiras em Números 2.0")
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Gera o texto do tweet e apenas imprime/loga, sem publicar no X.",
    )
    args = parser.parse_args()

    logger.info("=== Execução iniciada (dry_run=%s) ===", args.dry_run)

    bot_state = state.load()
    date_today = today_str()

    try:
        fixtures_today = api_client.get_fixtures_by_date(date_today)
    except Exception:
        logger.error("Falha ao consultar fixtures de hoje na API-Football.", exc_info=True)
        fixtures_today = []

    posted = False
    if fixtures_today:
        logger.info("Há %d jogo(s) do Palmeiras hoje.", len(fixtures_today))
        posted = run_matchday(fixtures_today[0], bot_state, args.dry_run)
    else:
        logger.info("Nenhum jogo do Palmeiras hoje. Postando estatística de temporada.")
        posted = run_non_matchday(bot_state, args.dry_run)

    if posted or args.dry_run:
        state.save(bot_state)

    logger.info("=== Execução finalizada (posted=%s) ===", posted)


if __name__ == "__main__":
    main()
