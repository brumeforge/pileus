"""What an administrator gives as the logo of an application."""

from xml.etree import ElementTree

from django import forms
from django.core.files.uploadedfile import UploadedFile
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy

from pileus.config import LOGO_MAX_SIZE


def kind_of(content: bytes) -> str | None:
    """What the image is, whatever the name of its file says."""
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if content.startswith(b"RIFF") and content[8:12] == b"WEBP":
        return "image/webp"
    try:
        # Small, and expat stops the entities that grow without end.
        root = ElementTree.fromstring(content)  # noqa: S314
    except ElementTree.ParseError, LookupError, ValueError:
        return None
    # Browsers draw no other.
    return "image/svg+xml" if root.tag == "{http://www.w3.org/2000/svg}svg" else None


class LogoForm(forms.Form):
    logo = forms.FileField(
        label=gettext_lazy("Logo"),
        error_messages={
            "required": gettext_lazy("Choose a file."),
            "empty": gettext_lazy("This file is empty."),
        },
    )

    def clean_logo(self) -> tuple[str, bytes]:
        file: UploadedFile[bytes] = self.cleaned_data["logo"]
        if file.size is None or file.size > LOGO_MAX_SIZE:
            raise forms.ValidationError(_("This file is over 100 kB. Choose a lighter one."))
        content = file.read()
        kind = kind_of(content)
        if kind is None:
            raise forms.ValidationError(_("This file is not an SVG, PNG or WebP image."))
        return kind, content
