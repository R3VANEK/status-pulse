from unittest.mock import patch

from allauth.account.models import EmailAddress
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from accounts.domain.exceptions import (
    EmailAlreadyTakenException,
    InvalidEmailException,
    WeakPasswordException,
)
from accounts.infrastructure.models import User as UserModel

URL = "/api/auth/registration"
PAYLOAD = {"email": "Jan@Example.com", "password": "Very-Strong-Pass-1"}
USE_CASE = "accounts.presentation.views.register_user.RegisterUserUseCase.execute"


class RegistrationEndpointTests(APITestCase):
    def test_registers_user_and_sets_http_only_token_cookies(self) -> None:
        response = self.client.post(URL, PAYLOAD, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data, {"authenticated": True})
        self.assertTrue(response.cookies["access_token"]["httponly"])
        self.assertTrue(response.cookies["refresh_token"]["httponly"])

        user = UserModel.objects.get(email="jan@example.com")
        self.assertTrue(user.check_password(PAYLOAD["password"]))
        self.assertTrue(
            EmailAddress.objects.filter(user=user, primary=True, verified=True).exists()
        )
        access = AccessToken(response.cookies["access_token"].value)
        refresh = RefreshToken(response.cookies["refresh_token"].value)
        self.assertEqual(str(access["user_id"]), str(user.pk))
        self.assertEqual(str(refresh["user_id"]), str(user.pk))

    def test_error_mapping(self) -> None:
        cases = [
            InvalidEmailException("not-an-email"),
            EmailAlreadyTakenException("jan@example.com"),
            WeakPasswordException(["Too short."]),
        ]
        for error in cases:
            with self.subTest(error=type(error).__name__):
                with patch(USE_CASE, side_effect=error):
                    response = self.client.post(URL, PAYLOAD, format="json")

                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertEqual(response.data, {"details": str(error)})

        with self.subTest(error="unexpected"):
            with patch(USE_CASE, side_effect=RuntimeError("database exploded")):
                with self.assertLogs("exceptions", level="ERROR"):
                    response = self.client.post(URL, PAYLOAD, format="json")

            self.assertEqual(
                response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            self.assertIn("details", response.data)
            # Internal error messages must not leak to the client.
            self.assertNotIn("database exploded", response.data["details"])

        with self.subTest(error="invalid payload"):
            response = self.client.post(URL, {}, format="json")

            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertIn("details", response.data)
            self.assertIn("required", response.data["details"])
