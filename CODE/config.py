"""
Configuração central do bot Palmeiras em Números 2.0.
Lê tudo de variáveis de ambiente (arquivo .env na raiz do projeto).
"""
import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _get(name: str, default: Optional[str] = None, required: bool = False) -> str:
    value = os.getenv(name, str(default) if default is not None else None)
    if required and not value:
        raise RuntimeError(
            f"Variável de ambiente obrigatória '{name}' não definida. "
            f"Confira o arquivo .env (veja .env.example)."
        )
    return value or ""


# --- API-Football ---
API_FOOTBALL_KEY = _get("API_FOOTBALL_KEY", required=True)
API_FOOTBALL_HOST = _get("API_FOOTBALL_HOST", "v3.football.api-sports.io")
API_FOOTBALL_BASE_URL = f"https://{API_FOOTBALL_HOST}"

# Palmeiras no Brasileirão Série A (confirmados em dez/2026)
TEAM_ID = int(_get("TEAM_ID", "121"))
LEAGUE_ID = int(_get("LEAGUE_ID", "71"))
SEASON = int(_get("SEASON", "2026"))

# --- X (Twitter) API v2 — OAuth1 user context (necessário p/ postar com tier free) ---
X_API_KEY = _get("X_API_KEY", required=True)
X_API_SECRET = _get("X_API_SECRET", required=True)
X_ACCESS_TOKEN = _get("X_ACCESS_TOKEN", required=True)
X_ACCESS_SECRET = _get("X_ACCESS_SECRET", required=True)

# --- Geral ---
TIMEZONE = _get("TIMEZONE", "America/Sao_Paulo")
STATE_FILE = BASE_DIR / "data" / "state.json"
LOG_FILE = BASE_DIR / "data" / "bot.log"
