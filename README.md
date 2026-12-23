# Singularity Payments

A Python SDK for M-Pesa (Safaricom Daraja) payments, with optional Flask and Django routes.

Requires Python 3.10 or later.

## Supported APIs

STK Push, STK Query, C2B (URL registration and simulation), B2C, B2B, Account Balance, Transaction Status, Reversal and Dynamic QR.

## Installation

Install from GitHub:

```bash
pip install "singularity-payments @ git+https://github.com/JasonWachira/singularity-payments-py"

# with Flask or Django routes
pip install "singularity-payments[flask] @ git+https://github.com/JasonWachira/singularity-payments-py"
pip install "singularity-payments[django] @ git+https://github.com/JasonWachira/singularity-payments-py"
```

## Quick start

Get a consumer key, consumer secret and passkey from the [Daraja portal](https://developer.safaricom.co.ke/).

```python
import asyncio
import os

from singularity_payments import MpesaClient

config = {
    "consumerKey": os.environ["MPESA_CONSUMER_KEY"],
    "consumerSecret": os.environ["MPESA_CONSUMER_SECRET"],
    "passkey": os.environ["MPESA_PASSKEY"],
    "shortcode": os.environ["MPESA_SHORTCODE"],
    "environment": "sandbox",  # or "production"
    "callbackUrl": os.environ["MPESA_CALLBACK_URL"],
}


async def main():
    mpesa = MpesaClient(config)
    response = await mpesa.stkPush({
        "phoneNumber": "2547XXXXXXXX",  # replace with a real number
        "amount": 1,
        "accountReference": "INV001",   # up to 13 characters
        "transactionDesc": "Payment",
    })
    status = await mpesa.stkQuery({"CheckoutRequestID": response["CheckoutRequestID"]})
    print(status)


asyncio.run(main())
```

A query sent before the customer has responded may return an error.

## Payouts and account operations

B2C, B2B, reversal, balance and transaction status also need these config keys: `initiatorName`, `securityCredential`, `resultUrl` and `timeoutUrl`.

```python
from singularity_payments.core.mpesa.utils.security import encryptInitiatorPassword

config["securityCredential"] = encryptInitiatorPassword(initiator_password, "certificate.cer")

await mpesa.b2c({
    "phoneNumber": "2547XXXXXXXX",
    "amount": 100,                  # minimum 10
    "commandID": "BusinessPayment",
    "remarks": "Refund",
})
```

## Flask

```python
from flask import Flask
from singularity_payments.flask import create_mpesa_flask

app = Flask(__name__)


def on_success(payment):
    print(payment.mpesa_receipt_number, payment.amount)


create_mpesa_flask(app, config, {"callbackOptions": {"on_success": on_success}})
```

Callback routes are registered under `/api/mpesa/`: `callback/`, `c2b-validation/`, `c2b-confirmation/`, `b2c-result/`, `b2b-result/`, `balance-result/`, `transaction-status-result/` and `reversal-result/`.

## Django

Set `MPESA_CONSUMER_KEY`, `MPESA_CONSUMER_SECRET`, `MPESA_PASSKEY`, `MPESA_SHORTCODE`, `MPESA_CALLBACK_URL` and optionally `MPESA_ENVIRONMENT`.

```python
from django.urls import include, path
from singularity_payments.django.mpesa import mpesa_urls

urlpatterns = [path("api/mpesa/", include(mpesa_urls()))]
```

The built-in Django callbacks currently only print STK results. To save payments, write your own view using `MpesaCallbackHandler`.

## Securing your endpoints

Routes that call M-Pesa (STK push, B2C, B2B, reversal and so on) exist only when you pass an `authorize` function:

```python
create_mpesa_flask(app, config, authorize=is_admin)   # is_admin() -> bool, uses flask.request
mpesa_urls(authorize=is_admin)                        # is_admin(request) -> bool
```

Callbacks are accepted only from Safaricom IP addresses. Behind a reverse proxy, make sure the real client address reaches your app (for example with Werkzeug's `ProxyFix`, trusting only your own proxy).

## Callback handlers

Keys for `callbackOptions` include `on_success`, `on_failure`, `on_c2b_confirmation`, `on_c2b_validation` (must be `async` and return a bool), `on_b2c_result`, `on_b2b_result`, `on_account_balance`, `on_transaction_status` and `on_reversal`.

### Duplicate callbacks

Duplicate detection applies to STK callbacks and is off unless you provide `is_duplicate`. It receives the `CheckoutRequestID` and returns `True` if that ID was already handled. Back it with a unique database key so it survives restarts and works across processes.

## Retries, timeouts and rate limits

Queries, URL registration and QR requests are retried with exponential backoff. STK push, B2C, B2B and reversal are **never** retried automatically. If one times out, check its status before sending it again.

```python
mpesa = MpesaClient(config, {
    "requestTimeout": 30000,  # milliseconds
    "retryOptions": {"maxRetries": 3},
    "rateLimitOptions": {"maxRequests": 100, "windowMs": 60000},
})
```

Limits apply per key (for example, per phone number for STK push). Pass an async Redis client as `rateLimitOptions["redis"]` to share limits between processes.

## Testing

```bash
pip install -e . pytest "flask[async]" django
pytest tests
python examples/playground.py   # local sandbox test page, http://127.0.0.1:5000
```

The playground's simulated callbacks need no credentials.
