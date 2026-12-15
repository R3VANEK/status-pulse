from django.conf import settings
from rest_framework_simplejwt.authentication import JWTAuthentication


class CookieJWTAuthentication(JWTAuthentication):
    """Accept access JWTs from the HttpOnly cookie or the legacy bearer header."""

    def authenticate(self, request):
        token = request.COOKIES.get(settings.JWT_ACCESS_COOKIE_NAME)
        if token:
            validated_token = self.get_validated_token(token)
            return self.get_user(validated_token), validated_token
        return super().authenticate(request)
