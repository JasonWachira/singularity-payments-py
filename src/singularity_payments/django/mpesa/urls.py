from django.urls import path
from . import views
from .views import get_mpesa_handler, get_mpesa_client
from .wrap_view import wrap_view, require_auth


def mpesa_urls(authorize=None):
    """Webhooks are always registered. Endpoints that call M-Pesa are added
    only when you pass authorize(request) -> bool.
    """
    patterns = [
        # WEBHOOK ENDPOINTS
        path("callback/", wrap_view(views.stk_callback, handler_factory=get_mpesa_handler)),
        path("stk-callback/", wrap_view(views.stk_callback, handler_factory=get_mpesa_handler)),
        path("c2b-validation/", wrap_view(views.c2b_validation, handler_factory=get_mpesa_handler)),
        path("validation/", wrap_view(views.c2b_validation, handler_factory=get_mpesa_handler)),
        path("c2b-confirmation/", wrap_view(views.c2b_confirmation, handler_factory=get_mpesa_handler)),
        path("confirmation/", wrap_view(views.c2b_confirmation, handler_factory=get_mpesa_handler)),
        path("b2c-result/", wrap_view(views.b2c_result, handler_factory=get_mpesa_handler)),
        path("b2c-timeout/", wrap_view(views.b2c_result, handler_factory=get_mpesa_handler)),
        path("b2b-result/", wrap_view(views.b2b_result, handler_factory=get_mpesa_handler)),
        path("b2b-timeout/", wrap_view(views.b2b_result, handler_factory=get_mpesa_handler)),
        path("balance-result/", wrap_view(views.account_balance_result, handler_factory=get_mpesa_handler)),
        path("balance-timeout/", wrap_view(views.account_balance_result, handler_factory=get_mpesa_handler)),
        path("reversal-result/", wrap_view(views.reversal_result, handler_factory=get_mpesa_handler)),
        path("reversal-timeout/", wrap_view(views.reversal_result, handler_factory=get_mpesa_handler)),
        path("status-result/", wrap_view(views.transaction_status_result, handler_factory=get_mpesa_handler)),
        path("status-timeout/", wrap_view(views.transaction_status_result, handler_factory=get_mpesa_handler)),
    ]

    if authorize is None:
        return patterns

    client_views = [
        ("stk-push/", views.stk_push),
        ("stk-query/", views.stk_query),
        ("b2c/", views.b2c),
        ("b2b/", views.b2b),
        ("balance/", views.balance),
        ("transaction-status/", views.transaction_status),
        ("reversal/", views.reversal),
        ("register-c2b/", views.register_c2b),
        ("generate-qr/", views.generate_qr),
    ]
    for route, view in client_views:
        wrapped = wrap_view(view, client_factory=get_mpesa_client)
        patterns.append(path(route, require_auth(wrapped, authorize)))
    return patterns
