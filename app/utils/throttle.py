import random
import time
from typing import Callable


def get_delay_seconds(min_seconds: int, max_seconds: int) -> float:
    return random.uniform(min_seconds, max_seconds)


def sleep_with_jitter(min_seconds: int, max_seconds: int, sleep_fn: Callable[[float], None] = time.sleep) -> float:
    delay = get_delay_seconds(min_seconds, max_seconds)
    sleep_fn(delay)
    return delay
