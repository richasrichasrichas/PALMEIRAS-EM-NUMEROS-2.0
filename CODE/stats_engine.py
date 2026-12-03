"""
Motor de geração de texto para os tweets.

Dois modos:
 - build_non_matchday_post(): estatística curiosa de temporada, quando não há jogo.
 - build_matchday_post(fixture): preview/contexto do jogo do dia.

Cada "candidato" tem uma chave (stat_key) usada para não repetir o mesmo
tipo de post em sequência (ver state.py).
"""
import random
from datetime import datetime
from typing import Optional

EMOJI_VERDE = "🟢⚪"


def _fmt_pct(made, attempted):
    if not attempted:
        return "0%"
    return f"{round((made / attempted) * 100)}%"


def _safe(value, default="-"):
    return value if value not in (None, "") else default


# ------------------------------------------------------------------
# NÃO HÁ JOGO HOJE: estatísticas de temporada
# ------------------------------------------------------------------

def _candidates_from_team_stats(team_stats: dict) -> list:
    """Gera uma lista de (stat_key, texto) a partir de teams/statistics."""
    candidates = []
    if not team_stats:
        return candidates

    fixtures = team_stats.get("fixtures", {})
    goals = team_stats.get("goals", {})
    clean_sheet = team_stats.get("clean_sheet", {})
    biggest = team_stats.get("biggest", {})
    form = team_stats.get("form", "")

    played = fixtures.get("played", {}).get("total")
    wins = fixtures.get("wins", {}).get("total")
    draws = fixtures.get("draws", {}).get("total")
    loses = fixtures.get("loses", {}).get("total")
    gf = goals.get("for", {}).get("total", {}).get("total")
    ga = goals.get("against", {}).get("total", {}).get("total")

    if played and wins is not None:
        win_pct = _fmt_pct(wins, played)
        candidates.append((
            "season_record",
            f"📊 Palmeiras na temporada: {wins}V {draws}E {loses}D em {played} jogos "
            f"({win_pct} de aproveitamento). {EMOJI_VERDE}",
        ))

    if gf is not None and ga is not None and played:
        candidates.append((
            "season_goals",
            f"⚽ {gf} gols marcados e {ga} sofridos em {played} jogos nesta temporada. "
            f"Saldo: {gf - ga:+d}. {EMOJI_VERDE}",
        ))

    cs_total = clean_sheet.get("total")
    if cs_total is not None and played:
        candidates.append((
            "season_clean_sheets",
            f"🧱 {cs_total} jogos sem levar gol em {played} partidas na temporada "
            f"({_fmt_pct(cs_total, played)}). {EMOJI_VERDE}",
        ))

    biggest_win = biggest.get("wins", {})
    bw_home = biggest_win.get("home")
    bw_away = biggest_win.get("away")
    if bw_home or bw_away:
        candidates.append((
            "season_biggest_win",
            f"🔥 Maior goleada do Palmeiras na temporada: {_safe(bw_home)} em casa / "
            f"{_safe(bw_away)} fora. {EMOJI_VERDE}",
        ))

    if form:
        last5 = form[-5:]
        candidates.append((
            "season_form",
            f"📈 Últimos resultados do Palmeiras: {' '.join(last5)} "
            f"(V=vitória, E=empate, D=derrota). {EMOJI_VERDE}",
        ))

    return candidates


def _candidates_from_top_scorers(top_scorers: list) -> list:
    candidates = []
    if not top_scorers:
        return candidates
    player = top_scorers[0]
    name = player.get("player", {}).get("name")
    stats = player.get("statistics", [{}])[0]
    goals = stats.get("goals", {}).get("total")
    if name and goals:
        candidates.append((
            "top_scorer_league",
            f"🎯 {name} é artilheiro do Palmeiras no Brasileirão nesta temporada, "
            f"com {goals} gols. {EMOJI_VERDE}",
        ))
    return candidates


def _candidates_from_top_assists(top_assists: list) -> list:
    candidates = []
    if not top_assists:
        return candidates
    player = top_assists[0]
    name = player.get("player", {}).get("name")
    stats = player.get("statistics", [{}])[0]
    assists = stats.get("goals", {}).get("assists")
    if name and assists:
        candidates.append((
            "top_assists_league",
            f"🅰️ {name} lidera o Palmeiras em assistências no Brasileirão "
            f"nesta temporada, com {assists}. {EMOJI_VERDE}",
        ))
    return candidates


def _candidates_from_standings(standings_row: dict) -> list:
    candidates = []
    if not standings_row:
        return candidates
    rank = standings_row.get("rank")
    points = standings_row.get("points")
    if rank and points is not None:
        candidates.append((
            "league_position",
            f"🏆 O Palmeiras está na {rank}ª posição do Brasileirão, com {points} pontos. "
            f"{EMOJI_VERDE}",
        ))
    return candidates


def build_non_matchday_post(team_stats: Optional[dict] = None, top_scorers: Optional[list] = None,
                             top_assists: Optional[list] = None,
                             standings_row: Optional[dict] = None, exclude_keys=None) -> tuple:
    """
    Monta um post de 'dia sem jogo' escolhendo aleatoriamente entre os
    stats disponíveis, evitando repetir chaves recentes (exclude_keys).
    Retorna (stat_key, texto) ou (None, None) se nada disponível.
    """
    exclude_keys = exclude_keys or set()

    candidates = []
    candidates += _candidates_from_team_stats(team_stats)
    candidates += _candidates_from_top_scorers(top_scorers)
    candidates += _candidates_from_top_assists(top_assists)
    candidates += _candidates_from_standings(standings_row)

    fresh = [c for c in candidates if c[0] not in exclude_keys]
    pool = fresh if fresh else candidates
    if not pool:
        return None, None

    return random.choice(pool)


# ------------------------------------------------------------------
# DIA DE JOGO: preview do confronto
# ------------------------------------------------------------------

def build_matchday_post(fixture: dict, h2h: Optional[list] = None) -> str:
    teams = fixture.get("teams", {})
    home = teams.get("home", {}).get("name", "?")
    away = teams.get("away", {}).get("name", "?")
    league = fixture.get("league", {})
    league_name = league.get("name", "Campeonato")
    round_name = league.get("round", "")
    venue = fixture.get("fixture", {}).get("venue", {}).get("name")
    date_iso = fixture.get("fixture", {}).get("date")

    try:
        kickoff = datetime.fromisoformat(date_iso).strftime("%H:%M")
    except Exception:
        kickoff = "a definir"

    lines = [
        f"🟢⚪ DIA DE PALMEIRAS!",
        f"{home} x {away}",
        f"🏆 {league_name}{f' - {round_name}' if round_name else ''}",
        f"🕒 {kickoff} (horário de Brasília)" + (f" | 📍 {venue}" if venue else ""),
    ]

    if h2h:
        last_results = []
        for match in h2h[:5]:
            score = match.get("score", {}).get("fulltime", {})
            h = match.get("teams", {}).get("home", {}).get("name", "")
            a = match.get("teams", {}).get("away", {}).get("name", "")
            last_results.append(f"{h} {score.get('home', '?')}x{score.get('away', '?')} {a}")
        if last_results:
            lines.append("🔁 Últimos confrontos: " + " | ".join(last_results[:3]))

    return "\n".join(lines)
