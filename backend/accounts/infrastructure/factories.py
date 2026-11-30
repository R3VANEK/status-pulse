from datetime import timedelta
import random
from uuid import uuid4
import factory
from django.utils import timezone
from factory.django import DjangoModelFactory
from faker import Factory as FakerFactory

from accounts.infrastructure.models import User

faker = FakerFactory.create()


class UserFactory(DjangoModelFactory[User]):
    class Meta:
        model = User

    id = factory.LazyFunction(uuid4)  # type: ignore

    email = factory.Sequence(lambda n: f"user{n}@example.com")
    username = factory.Sequence(lambda n: f"user{n}")
    first_name = factory.Faker("first_name")
    surname = factory.Faker("last_name")
    phone_number = factory.Faker("numerify", text="#########")
    is_active = True
    is_staff = False
    date_joined = factory.LazyFunction(
        lambda: timezone.now() - timedelta(days=random.randrange(0, 60))
    )

    password = factory.PostGenerationMethodCall("set_password", "password")
