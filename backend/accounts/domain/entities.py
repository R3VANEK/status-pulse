from dataclasses import dataclass
from uuid import UUID

from accounts.domain.value_objects import Email


@dataclass
class User:
    email: Email
    id: UUID | None
    username: str
    first_name: str
    surname: str
    phone_number: str
    is_active: bool = True
