from django.urls import path

from accounts.presentation.views import (
    CurrentUserView,
    LoginView,
    LogoutView,
    RefreshView,
    RegistrationView,
)

urlpatterns = [
    path("registration", RegistrationView.as_view(), name="registration"),
    path("login", LoginView.as_view(), name="login"),
    path("refresh", RefreshView.as_view(), name="token-refresh"),
    path("me", CurrentUserView.as_view(), name="current-user"),
    path("logout", LogoutView.as_view(), name="logout"),
]
