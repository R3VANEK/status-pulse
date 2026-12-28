from django.conf import settings
from rest_framework.response import Response

from accounts.application.interfaces import TokenPair


def session_response(tokens: TokenPair, status_code: int) -> Response:
    response = Response({"authenticated": True}, status=status_code)
    _set_auth_cookies(response, tokens)
    return response


def _set_auth_cookies(response: Response, tokens: TokenPair) -> None:
    cookie_options = {
        "httponly": True,
        "secure": settings.JWT_COOKIE_SECURE,
        "samesite": settings.JWT_COOKIE_SAMESITE,
    }
    response.set_cookie(
        settings.JWT_ACCESS_COOKIE_NAME,
        tokens.access,
        max_age=int(settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"].total_seconds()),
        path="/",
        **cookie_options,
    )
    response.set_cookie(
        settings.JWT_REFRESH_COOKIE_NAME,
        tokens.refresh,
        max_age=int(settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds()),
        path="/api/auth/",
        **cookie_options,
    )


def clear_auth_cookies(response: Response) -> Response:
    response.delete_cookie(
        settings.JWT_ACCESS_COOKIE_NAME,
        path="/",
        samesite=settings.JWT_COOKIE_SAMESITE,
    )
    response.delete_cookie(
        settings.JWT_REFRESH_COOKIE_NAME,
        path="/api/auth/",
        samesite=settings.JWT_COOKIE_SAMESITE,
    )
    return response
