from allauth.account.models import EmailAddress
from django.contrib.auth import authenticate
from django.db import IntegrityError, transaction

from accounts.application.interfaces import UserRepository
from accounts.domain.entities import User
from accounts.domain.exceptions import EmailAlreadyTakenException
from accounts.domain.value_objects import Email
from accounts.infrastructure.models import User as UserModel


class DjangoUserRepository(UserRepository):
    def exists_with_email(self, email: Email) -> bool:
        return (
            UserModel.objects.filter(email__iexact=email.value).exists()
            or EmailAddress.objects.filter(email__iexact=email.value).exists()
        )

    def create(
        self,
        email: Email,
        password: str,
        username: str | None = None,
        first_name: str = "",
        surname: str = "",
        phone_number: str | None = None,
    ) -> User:
        try:
            with transaction.atomic():
                if username is None:
                    base_username = email.value.partition("@")[0] or "user"
                    username = base_username
                    suffix = 1
                    while UserModel.objects.filter(username__iexact=username).exists():
                        username = f"{base_username}{suffix}"
                        suffix += 1
                model = UserModel.objects.create_user(
                    email=email.value,
                    password=password,
                    username=username,
                    first_name=first_name,
                    surname=surname,
                    phone_number=phone_number,
                )

                EmailAddress.objects.create(
                    user=model, email=email.value, primary=True, verified=True
                )
        except IntegrityError as error:
            # Another request registered the same email in the meantime.
            raise EmailAlreadyTakenException(email.value) from error
        return self._to_entity(model)

    def get_by_credentials(self, identifier: str, password: str) -> User | None:
        account = UserModel.objects.filter(email__iexact=identifier).first()
        if account is None:
            account = UserModel.objects.filter(username__iexact=identifier).first()
        if account is None:
            return None

        model = authenticate(request=None, username=account.email, password=password)
        if not isinstance(model, UserModel):
            return None
        return self._to_entity(model)

    def get_by_email(self, email: Email) -> User | None:
        model = UserModel.objects.filter(email__iexact=email.value).first()
        if model is None:
            return None
        return self._to_entity(model)

    @staticmethod
    def _to_entity(model: UserModel) -> User:
        return User(
            id=model.pk,
            email=Email(model.email),
            username=model.username,
            first_name=model.first_name,
            surname=model.surname,
            phone_number=model.phone_number,
            is_active=model.is_active,
        )
