"""
Estado persistente simples em JSON, para:
 - não postar o mesmo stat repetidamente em sequência
 - não postar duas vezes sobre o mesmo jogo
"""
import json
import datetime
from pathlib import Path
from typing import Optional

import config

DEFAULT_STATE = {
    "last_post_date": None,
    "last_post_type": None,
    "recent_stat_keys": [],      # últimas chaves de stat usadas (evita repetição)
    "posted_fixture_ids": [],    # fixtures sobre os quais já postamos
}

MAX_RECENT_KEYS = 15
MAX_FIXTURE_HISTORY = 50


def load() -> dict:
    config.STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not config.STATE_FILE.exists():
        return dict(DEFAULT_STATE)
    try:
        with open(config.STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        merged = dict(DEFAULT_STATE)
        merged.update(data)
        return merged
    except (json.JSONDecodeError, OSError):
        return dict(DEFAULT_STATE)


def save(state: dict) -> None:
    config.STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(config.STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def register_post(
    state: dict,
    post_type: str,
    stat_key: Optional[str] = None,
    fixture_id: Optional[int] = None,
) -> dict:
    state["last_post_date"] = datetime.date.today().isoformat()
    state["last_post_type"] = post_type

    if stat_key:
        keys = state.get("recent_stat_keys", [])
        keys.append(stat_key)
        state["recent_stat_keys"] = keys[-MAX_RECENT_KEYS:]

    if fixture_id:
        ids = state.get("posted_fixture_ids", [])
        ids.append(fixture_id)
        state["posted_fixture_ids"] = ids[-MAX_FIXTURE_HISTORY:]

    return state


def already_posted_fixture(state: dict, fixture_id: int) -> bool:
    return fixture_id in state.get("posted_fixture_ids", [])


def was_recently_used(state: dict, stat_key: str) -> bool:
    return stat_key in state.get("recent_stat_keys", [])
