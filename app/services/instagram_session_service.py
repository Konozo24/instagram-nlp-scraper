import logging

from instagrapi import Client

from app.core.config import get_settings
from app.db.repositories.app_config_repo import AppConfigRepository

logger = logging.getLogger(__name__)


class InstagramSessionService:
    """Manages Instagram client session restore and refresh."""

    def __init__(self, app_config_repo: AppConfigRepository | None = None):
        self.settings = get_settings()
        self.app_config_repo = app_config_repo or AppConfigRepository()

    def build_authenticated_client(self) -> Client:
        client = Client()
        client.delay_range = [2, 5]

        try:
            logger.info("Warm start attempt: loading cached IG session")
            saved_settings = self.app_config_repo.get_session()
            if saved_settings:
                client.set_settings(saved_settings)
                client.login(self.settings.ig_username, self.settings.ig_password)
                logger.info("Warm start success: cached session is alive")
                return client
        except Exception:
            logger.warning("Cached session expired", exc_info=True)

        try:
            logger.info("Cold start attempt: performing fresh IG login")
            client.login(self.settings.ig_username, self.settings.ig_password)
            new_settings = client.get_settings()
            self.app_config_repo.save_session(new_settings)
            logger.info("Session saved: fresh IG session persisted")
            return client
        except Exception:
            logger.error("Instagram authentication failed after warm/cold attempts", exc_info=True)
            raise
