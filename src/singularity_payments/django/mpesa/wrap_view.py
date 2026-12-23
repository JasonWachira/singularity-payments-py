# adapters/Django/mpesa/wrap_view.py
from functools import wraps
from inspect import iscoroutinefunction

from asgiref.sync import sync_to_async
from django.http import JsonResponse


def require_auth(view_func, authorize):
    check = authorize if iscoroutinefunction(authorize) else sync_to_async(authorize)

    @wraps(view_func)
    async def _guarded(request, *args, **kwargs):
        if not await check(request):
            return JsonResponse({"error": "Forbidden"}, status=403)
        return await view_func(request, *args, **kwargs)

    return _guarded


def wrap_view(view_func, client_factory=None, handler_factory=None):
    """
    Wraps a Django async view to inject a fresh client or handler per request.
    """

    @wraps(view_func)
    async def _wrapped(request, *args, **kwargs):
        client = client_factory() if client_factory else None
        handler = handler_factory() if handler_factory else None
        return await view_func(request, client=client, handler=handler, *args, **kwargs)

    return _wrapped
