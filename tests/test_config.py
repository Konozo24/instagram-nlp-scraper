import pytest

from app.core.config import get_settings


def test_missing_instagram_credentials_raises(monkeypatch):
    get_settings.cache_clear()
    monkeypatch.setenv("DATABASE_URL", "postgresql://x")
    monkeypatch.delenv("IG_USERNAME", raising=False)
    monkeypatch.delenv("IG_PASSWORD", raising=False)

    with pytest.raises(RuntimeError, match="IG_USERNAME and IG_PASSWORD are required"):
        get_settings()
