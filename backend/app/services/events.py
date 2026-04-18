import logging
from collections.abc import Mapping

logger = logging.getLogger(__name__)


def publish_event(event_name: str, payload: Mapping[str, object]) -> None:
    """Placeholder hook for future notification integrations."""
    logger.info("Domain event emitted: %s | %s", event_name, dict(payload))
