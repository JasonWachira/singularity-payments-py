import os
from dotenv import load_dotenv
from .mpesa_client import MpesaClient
from ..utils.callback import MpesaCallbackHandler

def load_config():
    """Read M-Pesa settings when first needed, not at import time."""
    load_dotenv()
    return {
        "consumerKey": os.environ["MPESA_CONSUMER_KEY"],
        "consumerSecret": os.environ["MPESA_CONSUMER_SECRET"],
        "passkey": os.environ["MPESA_PASSKEY"],
        "shortcode": os.environ["MPESA_SHORTCODE"],
        "environment": os.environ.get("MPESA_ENVIRONMENT", "sandbox"),
        "callbackUrl": os.environ["MPESA_CALLBACK_URL"],
    }


callback_options = {
    "onSuccess": lambda data: print("STK Payment success:", data),
    "onFailure": lambda data: print("STK Payment failed:", data),
}


# Factories
def get_mpesa_client():
    return MpesaClient(load_config(), {"callbackOptions": {
        "on_success": callback_options["onSuccess"],
        "on_failure": callback_options["onFailure"],
    }})


def get_mpesa_handler():
    return MpesaCallbackHandler(
        on_success=callback_options.get("onSuccess"),
        on_failure=callback_options.get("onFailure"),
        validate_ip=True,
    )
