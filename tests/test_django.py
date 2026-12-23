from django.conf import settings

settings.configure()

from singularity_payments.django.mpesa.urls import mpesa_urls  # noqa: E402


def test_money_routes_need_authorize():
    closed = [str(p.pattern) for p in mpesa_urls()]
    assert "b2c/" not in closed and "callback/" in closed
    assert "b2c/" in [str(p.pattern) for p in mpesa_urls(lambda request: False)]
