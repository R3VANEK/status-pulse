from abc import ABC, abstractmethod
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from typing import Any
import logging

LOGGER = logging.getLogger("emails")


class Email(ABC):
    @property
    @abstractmethod
    def subject(self) -> str: ...

    @property
    @abstractmethod
    def html_template(self) -> str: ...

    @property
    @abstractmethod
    def txt_template(self) -> str: ...

    def make_context(self, **kwargs) -> dict[str, Any]:
        return dict(**kwargs)

    @property
    def from_email(self) -> str:
        return "no-reply@statuspulse.com"

    def __init__(self, **kwargs) -> None:
        """takes kwargs to construct template context from them"""
        self.context = self.make_context(**kwargs)

    def __str__(self) -> str:
        return f"<{self.__class__.__name__}>: context={self.context}"

    def send(self, recipients: list[str]) -> None:

        # TODO: better checking at runtime and in the test or CI job that all emails have
        # matching context to their html and txt templates

        text_content = render_to_string(
            self.txt_template,
            context=self.context,
        )

        html_content = render_to_string(
            self.html_template,
            context=self.context,
        )

        msg = EmailMultiAlternatives(
            subject=self.subject,
            body=text_content,
            from_email=self.from_email,
            to=recipients,
        )

        msg.attach_alternative(html_content, "text/html")

        try:
            msg.send()
        except BaseException as e:
            LOGGER.error(msg=f"Failed to send {str(self)} to {recipients}", exc_info=e)
            return

        LOGGER.info(msg=f"Sent {str(self)} to {recipients}")
