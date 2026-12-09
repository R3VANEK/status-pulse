from shared.presentation.emails.base import Email as BaseEmail
from django.conf import settings
from uuid import UUID


class Email(BaseEmail):
    @property
    def subject(self) -> str:
        return "You have received an invitation to project"

    @property
    def html_template(self) -> str:
        return "invite_member.html"

    @property
    def txt_template(self) -> str:
        return "invite_member.txt"

    def __init__(self, project_name: str, invite_id: UUID) -> None:

        frontend_url = str(settings.FRONTEND_URL).rstrip("/")
        invitation_url = f"{frontend_url}/invitations/{invite_id}"

        super().__init__(
            project_name=project_name,
            invitation_url=invitation_url,
        )
