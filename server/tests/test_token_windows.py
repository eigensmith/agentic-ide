"""Exercise the router's rolling limits with a deterministic clock."""

from agentzero.agent.providers import RateLimits
from agentzero.agent.router import MINUTE_MS, RateBucket


def test_wait_until_enough_tokens_expire():
    bucket = RateBucket("p", RateLimits(tokens_per_minute=100))
    bucket.record(20, now=1_000)
    bucket.record(30, now=4_000)
    bucket.record(50, now=8_000)

    # A 50-token call needs both of the first two records to expire.
    ready = 4_000 + MINUTE_MS
    assert bucket.wait_ms(50, now=9_000) == ready - 9_000
    assert bucket.wait_ms(50, now=ready - 1) == 1
    assert bucket.wait_ms(50, now=ready) == 0


def test_request_limit_can_outlast_token_limit():
    limits = RateLimits(requests_per_minute=2, tokens_per_minute=100)
    bucket = RateBucket("p", limits)
    bucket.record(20, now=1_000)
    bucket.record(20, now=2_000)

    # Even an exact fit in the token budget needs a request slot.
    assert bucket.wait_ms(60, now=3_000) == MINUTE_MS - 2_000
    assert bucket.wait_ms(60, now=1_000 + MINUTE_MS) == 0
