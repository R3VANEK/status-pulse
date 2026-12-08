from shared.presentation.emails.base import Email as BaseEmail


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

    def __init__(self, project_name: str, invitation_url: str) -> None:
        super().__init__(
            project_name=project_name,
            invitation_url=invitation_url,
        )
