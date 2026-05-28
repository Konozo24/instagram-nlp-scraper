from app.utils.throttle import get_delay_seconds, sleep_with_jitter


def test_get_delay_seconds_within_bounds() -> None:
    for _ in range(100):
        value = get_delay_seconds(5, 12)
        assert 5 <= value <= 12


def test_sleep_with_jitter_uses_provided_sleep() -> None:
    calls: list[float] = []

    def fake_sleep(value: float) -> None:
        calls.append(value)

    delay = sleep_with_jitter(5, 12, sleep_fn=fake_sleep)
    assert len(calls) == 1
    assert calls[0] == delay
