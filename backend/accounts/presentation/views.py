import logging
from typing import Any

from django.conf import settings
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.application.interfaces import TokenPair
from accounts.application.use_cases import (
    log_in_user,
    refresh_tokens,
    register_user,
)
from accounts.infrastructure.password_policy import DjangoPasswordPolicy
from accounts.infrastructure.repositories import DjangoUserRepository
from accounts.infrastructure.token_service import SimpleJwtTokenService
from accounts.presentation.serializers import (
    AuthStatusSerializer,
    CredentialsSerializer,
    LoginSerializer,
    RefreshSerializer,
)

logger = logging.getLogger(__name__)

INVALID_REQUEST_DETAILS = "Invalid request data."
UNEXPECTED_ERROR_DETAILS = "Something went wrong. Please try again later."


def _session_response(tokens: TokenPair, status_code: int) -> Response:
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


def _clear_auth_cookies(response: Response) -> Response:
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


def _error_response(
    details: str, status_code: int, errors: dict[str, Any] | None = None
) -> Response:
    """Every error response has "details"; field errors go to "errors"."""
    body: dict[str, Any] = {"details": details}
    if errors:
        body["errors"] = errors
    return Response(body, status=status_code)


def _unexpected_error_response() -> Response:
    # Called inside an "except" block, so the full traceback lands in the logs.
    logger.exception("Unexpected error in accounts API")
    return _error_response(
        UNEXPECTED_ERROR_DETAILS, status.HTTP_500_INTERNAL_SERVER_ERROR
    )


class PublicAPIView(APIView):
    """Base view for endpoints used without a valid access token."""

    authentication_classes = ()
    permission_classes = (AllowAny,)


class RegistrationView(PublicAPIView):
    def post(self, request: Request) -> Response:
        serializer = CredentialsSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                status=status.HTTP_400_BAD_REQUEST,
                data={"details": serializer.error_messages},
            )

        use_case = register_user.RegisterUserUseCase(
            users=DjangoUserRepository(),
            password_policy=DjangoPasswordPolicy(),
            tokens=SimpleJwtTokenService(),
        )
        command = register_user.Command(
            email=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
            username=serializer.validated_data.get("username"),
            first_name=serializer.validated_data.get("firstName", ""),
            surname=serializer.validated_data.get("surname", ""),
            phone_number=serializer.validated_data.get("phoneNumber") or None,
        )

        tokens = use_case.execute(command)

        return _session_response(tokens, status.HTTP_201_CREATED)


class LoginView(PublicAPIView):
    @extend_schema(request=LoginSerializer, responses={200: AuthStatusSerializer})
    def post(self, request: Request) -> Response:

        serializer = LoginSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                status=status.HTTP_400_BAD_REQUEST,
                data={"details": serializer.error_messages},
            )

        use_case = log_in_user.LoginUserUseCase(
            users=DjangoUserRepository(), tokens=SimpleJwtTokenService()
        )
        command = log_in_user.Command(
            identifier=serializer.validated_data["identifier"],
            password=serializer.validated_data["password"],
        )

        tokens = use_case.execute(command)

        return _session_response(tokens, status.HTTP_200_OK)


class RefreshView(PublicAPIView):
    @extend_schema(request=RefreshSerializer, responses={200: AuthStatusSerializer})
    def post(self, request: Request) -> Response:

        refresh_token = request.data.get("refresh") or request.COOKIES.get(
            settings.JWT_REFRESH_COOKIE_NAME
        )
        if not refresh_token:
            return _error_response(
                "Token is invalid or expired.", status.HTTP_401_UNAUTHORIZED
            )
        serializer = RefreshSerializer(data={"refresh": refresh_token})

        if not serializer.is_valid():
            return Response(
                status=status.HTTP_400_BAD_REQUEST,
                data={"details": serializer.error_messages},
            )

        use_case = refresh_tokens.RefreshTokensUseCase(tokens=SimpleJwtTokenService())
        command = refresh_tokens.Command(
            refresh_token=serializer.validated_data["refresh"]
        )

        tokens = use_case.execute(command)

        return _session_response(tokens, status.HTTP_200_OK)


class CurrentUserView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request: Request) -> Response:
        user = request.user
        return Response(
            {
                "id": str(user.pk),
                "username": user.username,
                "firstName": user.first_name,
                "surname": user.surname,
                "email": user.email,
                "phoneNumber": user.phone_number,
            }
        )


class LogoutView(PublicAPIView):
    def post(self, request: Request) -> Response:
        refresh_token = request.COOKIES.get(settings.JWT_REFRESH_COOKIE_NAME)
        if refresh_token:
            try:
                RefreshToken(refresh_token).blacklist()
            except TokenError:
                pass
        return _clear_auth_cookies(Response(status=status.HTTP_204_NO_CONTENT))
