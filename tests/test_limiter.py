from limiter import RateLimiter


def test_blocks_after_max_calls():
    rl = RateLimiter(max_calls=2, period=10)
    assert rl.allow(1, now=0)
    assert rl.allow(1, now=1)
    assert not rl.allow(1, now=2)


def test_window_slides():
    rl = RateLimiter(max_calls=2, period=10)
    rl.allow(1, now=0)
    rl.allow(1, now=1)
    assert rl.allow(1, now=10)  # birinchi chaqiruv oynadan chiqdi


def test_users_independent():
    rl = RateLimiter(max_calls=1, period=10)
    assert rl.allow(1, now=0)
    assert rl.allow(2, now=0)
    assert not rl.allow(1, now=1)


def test_retry_after():
    rl = RateLimiter(max_calls=1, period=10)
    rl.allow(1, now=0)
    assert rl.retry_after(1, now=4) == 6
    assert rl.retry_after(2, now=4) == 0
