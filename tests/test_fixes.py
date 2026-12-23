import asyncio

import pytest
from flask import Flask

from singularity_payments import MpesaClient
from singularity_payments.core.mpesa.utils.errors import MpesaRateLimitError, MpesaTimeoutError
from singularity_payments.core.mpesa.utils.retry import retryWithBackoff
from singularity_payments.flask import create_mpesa_flask

CONFIG = {"consumerKey": "k", "consumerSecret": "s", "environment": "sandbox"}
SAFARICOM = {"REMOTE_ADDR": "196.201.214.200"}
STK = {"Body": {"stkCallback": {"MerchantRequestID": "a", "CheckoutRequestID": "b",
                                "ResultCode": 0, "ResultDesc": "ok"}}}


@pytest.mark.parametrize("error", [MpesaTimeoutError("t"), MpesaRateLimitError("r", 0)])
def test_retry_handles_timeout_and_rate_limit(error):
    calls = []

    async def fail():
        calls.append(1)
        raise error

    with pytest.raises(type(error)):
        asyncio.run(retryWithBackoff(fail, {"initialDelayMs": 1, "maxDelayMs": 1}))
    assert len(calls) == 4


def test_rate_limiter_can_be_built_without_event_loop():
    MpesaClient(CONFIG, {"rateLimitOptions": {"enabled": True}})


def test_flask_callback_runs_handler_and_checks_ip():
    seen = []
    app = Flask(__name__)
    create_mpesa_flask(app, CONFIG, {"callbackOptions": {"on_success": seen.append}})
    web = app.test_client()
    assert web.post("/api/mpesa/callback/", json=STK).status_code == 403
    assert web.post("/api/mpesa/b2c-result/", json={}).status_code == 403
    assert web.post("/api/mpesa/callback/", json=STK, environ_base=SAFARICOM).status_code == 200
    assert len(seen) == 1


def test_flask_money_routes_need_authorization():
    closed = Flask(__name__)
    create_mpesa_flask(closed, CONFIG)
    assert closed.test_client().post("/api/mpesa/b2c/", json={}).status_code == 404

    denied = Flask(__name__)
    create_mpesa_flask(denied, CONFIG, authorize=lambda: False)
    assert denied.test_client().post("/api/mpesa/b2c/", json={}).status_code == 403


@pytest.mark.parametrize("method,expected", [("b2c", 1), ("query", 4)])
def test_only_safe_requests_are_retried(monkeypatch, method, expected):
    client = MpesaClient(CONFIG, {"retryOptions": {"initialDelayMs": 1, "maxDelayMs": 1}})
    calls = []

    async def token():
        calls.append(1)
        raise MpesaTimeoutError("t")

    monkeypatch.setattr(client.auth, "getAccessToken", token)
    with pytest.raises(MpesaTimeoutError):
        asyncio.run(client.makeRequest("/x", {}, retry=(method == "query")))
    assert len(calls) == expected
