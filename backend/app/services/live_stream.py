import json
import logging
from typing import Any
import redis
from app.config import settings

log = logging.getLogger(__name__)
CHANNEL = "acis.events"

def publish_event(message: dict[str, Any]) -> None:
    """Best-effort Redis fanout for dashboards/workers; persistence never depends on Redis."""
    try:
        client = redis.from_url(settings.redis_url, socket_connect_timeout=0.5, socket_timeout=0.5)
        client.publish(CHANNEL, json.dumps(message, default=str))
    except Exception as exc:  # non-fatal telemetry fanout failure
        log.debug("redis publish skipped: %s", exc)
