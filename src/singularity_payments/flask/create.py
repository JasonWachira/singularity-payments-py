from typing import Optional
from flask import Flask
from singularity_payments import MpesaClient
from .blueprint import create_blueprint
from .routes import register_routes
from ..core.mpesa.client.mpesa_client import MpesaClientOptions, MpesaConfig


def create_mpesa_flask(app: Flask, config: MpesaConfig, options: Optional[MpesaClientOptions] = None):
    mpesa = MpesaClient(config, options)
    mpesa_bp = create_blueprint()
    register_routes(mpesa_bp, mpesa)
    app.register_blueprint(mpesa_bp, url_prefix="/api/mpesa")
    return mpesa
