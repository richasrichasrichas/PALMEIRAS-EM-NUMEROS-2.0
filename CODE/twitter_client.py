"""
Cliente de publicação no X (Twitter) via API v2, usando tweepy com
autenticação OAuth1 de usuário (necessária para create_tweet no tier free).
"""
import logging
from typing import Optional

import tweepy

import config

logger = logging.getLogger("palmeiras_bot.twitter")


def get_client() -> tweepy.Client:
    return tweepy.Client(
        consumer_key=config.X_API_KEY,
        consumer_secret=config.X_API_SECRET,
        access_token=config.X_ACCESS_TOKEN,
        access_token_secret=config.X_ACCESS_SECRET,
    )


def post_tweet(text: str, dry_run: bool = False) -> Optional[str]:
    """Publica o tweet. Em dry_run apenas loga/imprime, não publica de fato."""
    if dry_run:
        logger.info("[DRY-RUN] Tweet que seria postado:\n%s", text)
        print("[DRY-RUN] Tweet que seria postado:\n" + text)
        return None

    client = get_client()
    response = client.create_tweet(text=text)
    tweet_id = response.data.get("id") if response and response.data else None
    logger.info("Tweet publicado com sucesso. id=%s", tweet_id)
    return tweet_id
