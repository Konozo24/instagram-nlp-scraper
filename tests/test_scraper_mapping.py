from datetime import datetime
from types import SimpleNamespace

from app.services.instagram_scraper_service import InstagramScraperService


def test_map_post_shape() -> None:
    media = SimpleNamespace(
        pk=123,
        media_type=1,
        code="ABC123",
        caption_text="hello world",
        taken_at=datetime(2024, 1, 1),
        like_count=8,
        comment_count=2,
        view_count=None,
        user=SimpleNamespace(pk=777, username="tester"),
    )
    mapped = InstagramScraperService.map_post(media)
    assert mapped["post_id"] == "123"
    assert mapped["url"] == "https://www.instagram.com/p/ABC123/"
    assert mapped["metrics"]["likes_count"] == 8
    assert mapped["owner"]["username"] == "tester"


def test_map_comment_shape() -> None:
    comment = SimpleNamespace(
        pk=99,
        text="nice",
        created_at_utc=1714521600,
        like_count=3,
        child_comment_count=0,
        user=SimpleNamespace(pk=42, username="reader"),
    )
    mapped = InstagramScraperService.map_comment(comment, "post-1")
    assert mapped["comment_id"] == "99"
    assert mapped["post_id"] == "post-1"
    assert mapped["metrics"]["likes_count"] == 3
    assert mapped["owner"]["id"] == "42"
