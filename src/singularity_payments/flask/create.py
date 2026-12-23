from typing import Callable, Optional
from flask import Blueprint, Flask, abort
from singularity_payments import MpesaClient
from .blueprint import create_blueprint
from .routes import register_callback_routes, register_client_routes
from ..core.mpesa.client.mpesa_client import MpesaClientOptions, MpesaConfig


def create_mpesa_flask(app: Flask, config: MpesaConfig, options: Optional[MpesaClientOptions] = None,
                       authorize: Optional[Callable[[], bool]] = None):
    mpesa = MpesaClient(config, options)
    mpesa_bp = create_blueprint()
    register_callback_routes(mpesa_bp, mpesa)
    app.register_blueprint(mpesa_bp, url_prefix="/api/mpesa")

    # Endpoints that call M-Pesa exist only when the app supplies authorize().
    if authorize is not None:
        client_bp = Blueprint("mpesa_client", __name__)

        @client_bp.before_request
        def guard():
            if not authorize():
                abort(403)

        register_client_routes(client_bp, mpesa)
        app.register_blueprint(client_bp, url_prefix="/api/mpesa")
    return mpesa
