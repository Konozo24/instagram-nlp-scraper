import logging

from app.services.instagram_session_service import InstagramSessionService


class FakeRepo:
    def __init__(self, session=None):
        self._session = session
        self.saved = []

    def get_session(self):
        return self._session

    def save_session(self, settings):
        self.saved.append(settings)


class FakeClient:
    def __init__(self, login_side_effects=None):
        self.delay_range = None
        self.login_calls = []
        self.set_settings_calls = []
        self._settings = {"device_id": "abc"}
        self._effects = list(login_side_effects or [])

    def set_settings(self, settings):
        self.set_settings_calls.append(settings)

    def login(self, username, password):
        self.login_calls.append((username, password))
        if self._effects:
            effect = self._effects.pop(0)
            if isinstance(effect, Exception):
                raise effect

    def get_settings(self):
        return self._settings


def test_warm_start_success(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://x")
    monkeypatch.setenv("IG_USERNAME", "user")
    monkeypatch.setenv("IG_PASSWORD", "pass")
    monkeypatch.setattr("app.services.instagram_session_service.Client", lambda: FakeClient())

    repo = FakeRepo(session={"cached": True})
    service = InstagramSessionService(app_config_repo=repo)
    client = service.build_authenticated_client()

    assert client.set_settings_calls == [{"cached": True}]
    assert len(client.login_calls) == 1
    assert repo.saved == []


def test_warm_start_expired_then_cold_start_success(monkeypatch, caplog):
    monkeypatch.setenv("DATABASE_URL", "postgresql://x")
    monkeypatch.setenv("IG_USERNAME", "user")
    monkeypatch.setenv("IG_PASSWORD", "pass")
    monkeypatch.setattr(
        "app.services.instagram_session_service.Client",
        lambda: FakeClient(login_side_effects=[RuntimeError("expired"), None]),
    )
    caplog.set_level(logging.WARNING)

    repo = FakeRepo(session={"cached": True})
    service = InstagramSessionService(app_config_repo=repo)
    service.build_authenticated_client()

    assert len(repo.saved) == 1
    assert "Cached session expired" in caplog.text


def test_no_cached_session_uses_cold_start(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://x")
    monkeypatch.setenv("IG_USERNAME", "user")
    monkeypatch.setenv("IG_PASSWORD", "pass")
    monkeypatch.setattr("app.services.instagram_session_service.Client", lambda: FakeClient())

    repo = FakeRepo(session=None)
    service = InstagramSessionService(app_config_repo=repo)
    client = service.build_authenticated_client()

    assert client.set_settings_calls == []
    assert len(client.login_calls) == 1
    assert len(repo.saved) == 1
