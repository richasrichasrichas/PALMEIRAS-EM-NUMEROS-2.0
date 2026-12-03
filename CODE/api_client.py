"""
Cliente para a API-Football (api-football.com / v3.football.api-sports.io).
Plano free: 100 requisições/dia — este bot usa poucas por execução.
"""
import logging
from typing import Optional

import requests

import config

logger = logging.getLogger("palmeiras_bot.api")

HEADERS = {
    "x-apisports-key": config.API_FOOTBALL_KEY,
}


class ApiFootballError(RuntimeError):
    pass


def _get(endpoint: str, params: dict) -> list:
    url = f"{config.API_FOOTBALL_BASE_URL}/{endpoint}"
    resp = requests.get(url, headers=HEADERS, params=params, timeout=20)
    resp.raise_for_status()
    payload = resp.json()
    errors = payload.get("errors")
    if errors:
        raise ApiFootballError(f"API-Football retornou erro em {endpoint}: {errors}")
    return payload.get("response", [])


def get_fixtures_by_date(date_str: str) -> list:
    """Jogos do Palmeiras numa data (YYYY-MM-DD), em qualquer competição."""
    return _get("fixtures", {"team": config.TEAM_ID, "date": date_str})


def get_next_fixture() -> Optional[dict]:
    results = _get("fixtures", {"team": config.TEAM_ID, "next": 1})
    return results[0] if results else None


def get_last_fixture() -> Optional[dict]:
    results = _get("fixtures", {"team": config.TEAM_ID, "last": 1})
    return results[0] if results else None


def get_fixture_statistics(fixture_id: int) -> list:
    return _get("fixtures/statistics", {"fixture": fixture_id})


def get_head_to_head(team_a: int, team_b: int, last: int = 10) -> list:
    return _get("fixtures/headtohead", {"h2h": f"{team_a}-{team_b}", "last": last})


def get_team_statistics(season: Optional[int] = None, league_id: Optional[int] = None) -> Optional[dict]:
    season = season or config.SEASON
    league_id = league_id or config.LEAGUE_ID
    results = _get(
        "teams/statistics",
        {"team": config.TEAM_ID, "league": league_id, "season": season},
    )
    # Este endpoint devolve um único objeto, não uma lista
    if isinstance(results, dict):
        return results
    return results[0] if results else None


def get_top_scorers(season: Optional[int] = None, league_id: Optional[int] = None) -> list:
    season = season or config.SEASON
    league_id = league_id or config.LEAGUE_ID
    return _get("players/topscorers", {"league": league_id, "season": season})


def get_top_assists(season: Optional[int] = None, league_id: Optional[int] = None) -> list:
    season = season or config.SEASON
    league_id = league_id or config.LEAGUE_ID
    return _get("players/topassists", {"league": league_id, "season": season})


def get_standings(season: Optional[int] = None, league_id: Optional[int] = None) -> list:
    season = season or config.SEASON
    league_id = league_id or config.LEAGUE_ID
    results = _get("standings", {"league": league_id, "season": season})
    if not results:
        return []
    return results[0]["league"]["standings"][0]


def get_players_season_stats(season: Optional[int] = None) -> list:
    """Estatísticas de todos os jogadores do Palmeiras na temporada (paginado)."""
    season = season or config.SEASON
    page = 1
    all_players = []
    while True:
        results = _get(
            "players",
            {"team": config.TEAM_ID, "season": season, "page": page},
        )
        if not results:
            break
        all_players.extend(results)
        # A API-Football devolve paging dentro da resposta completa; como _get só
        # retorna "response", paramos quando a página vier vazia ou pequena.
        if len(results) < 20:
            break
        page += 1
    return all_players
