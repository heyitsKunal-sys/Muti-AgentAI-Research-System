import asyncio
import time

from backend.services import auth_service
from backend.services import redis_service


def test_password_verification_does_not_block_event_loop(monkeypatch):
    verification_finished_at = []
    timer_fired_at = []
    loop = asyncio.new_event_loop()

    def slow_verification(password, password_hash):
        time.sleep(0.05)
        verification_finished_at.append(loop.time())
        return password == "correct-password"

    monkeypatch.setattr(
        auth_service,
        "verify_password",
        slow_verification,
    )

    async def verify_and_wait_for_timer():
        loop.call_later(
            0.01,
            lambda: timer_fired_at.append(loop.time()),
        )

        assert await auth_service.verify_login_password(
            "correct-password",
            "bcrypt-hash",
        )

    try:
        loop.run_until_complete(verify_and_wait_for_timer())
    finally:
        loop.close()

    assert timer_fired_at[0] < verification_finished_at[0]


def test_login_rate_limit_uses_redis_and_returns_remaining_window(
    monkeypatch,
):
    class FakeRedis:
        async def eval(self, script, number_of_keys, key, window_seconds):
            assert number_of_keys == 1
            assert key.startswith("auth:login:")
            assert "192.0.2.10" not in key
            assert window_seconds == redis_service.LOGIN_RATE_WINDOW_SECONDS
            return [redis_service.LOGIN_RATE_LIMIT + 1, 23]

    monkeypatch.setattr(
        redis_service,
        "REDIS_URL",
        "redis://localhost:6379/0",
    )
    monkeypatch.setattr(
        redis_service,
        "redis_client",
        FakeRedis(),
    )

    retry_after = asyncio.run(
        redis_service.login_rate_limit_retry_after("192.0.2.10")
    )

    assert retry_after == 23


def test_login_rate_limit_is_disabled_without_redis(monkeypatch):
    monkeypatch.setattr(redis_service, "REDIS_URL", None)
    monkeypatch.setattr(redis_service, "redis_client", None)

    assert asyncio.run(
        redis_service.login_rate_limit_retry_after("192.0.2.10")
    ) is None
