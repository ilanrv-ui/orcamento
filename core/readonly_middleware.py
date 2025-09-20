from django.utils.deprecation import MiddlewareMixin
from django.http import HttpResponseForbidden
from django.urls import resolve

from .utils import is_operational

SAFE_NAMES = {
    'login', 'logout', 'password_change', 'password_change_done'
}

class ReadOnlyGroupBlockMiddleware(MiddlewareMixin):
    def process_view(self, request, view_func, view_args, view_kwargs):
        if request.method in ('GET', 'HEAD', 'OPTIONS', 'TRACE'):
            return None
        if not request.user.is_authenticated:
            return None
        if not is_operational(request.user):
            return None
        try:
            match = resolve(request.path)
            if match.url_name in SAFE_NAMES:
                return None
        except Exception:
            pass
        return HttpResponseForbidden('Operacao nao permitida para perfil operacional.')
