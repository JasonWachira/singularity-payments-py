from .callbacks import register_callback_routes
from .stk import register_stk_routes
from .b2b import register_b2b_routes
from .b2c import register_b2c_routes
from .generate_qr import register_generate_qr_routes
from .reversal import register_reversal_routes
from .transaction_status import register_transaction_status_routes
from .balance import register_balance_routes
# ... other route modules


def register_routes(mpesa_bp, mpesa_client):
    register_callback_routes(mpesa_bp, mpesa_client)
    register_stk_routes(mpesa_bp, mpesa_client)
    register_b2b_routes(mpesa_bp, mpesa_client)
    register_b2c_routes(mpesa_bp, mpesa_client)
    register_balance_routes(mpesa_bp, mpesa_client)
    register_transaction_status_routes(mpesa_bp, mpesa_client)
    register_reversal_routes(mpesa_bp, mpesa_client)
    register_generate_qr_routes(mpesa_bp, mpesa_client)

