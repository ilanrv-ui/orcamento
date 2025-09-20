from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse


class ForcePasswordChangeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            profile = getattr(request.user, "profile", None)
            if profile and profile.must_change_password:
                password_change_url = reverse("password_change")
                allowed_paths = {
                    password_change_url,
                    reverse("password_change_done"),
                    reverse("logout"),
                }
                request_path = request.path
                static_url = settings.STATIC_URL or ''
                if static_url and not static_url.startswith('/'):
                    static_url = '/' + static_url
                static_url = static_url.rstrip('/')
                if static_url and request_path.startswith(static_url):
                    return self.get_response(request)
                if not request_path.startswith(password_change_url) and request_path not in allowed_paths:
                    messages.warning(request, "Altere sua senha para continuar.")
                    return redirect(password_change_url)
        return self.get_response(request)
