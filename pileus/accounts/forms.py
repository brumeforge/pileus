from typing import Any

from django import forms
from django.conf import settings
from django.utils.translation import gettext_lazy as _

from pileus.accounts.models import Theme, User


class LanguageSelect(forms.Select):
    """Tells screen readers in which language to read each name."""

    def create_option(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        option = super().create_option(*args, **kwargs)
        if option["value"]:
            option["attrs"]["lang"] = option["value"]
        return option


class PreferencesForm(forms.ModelForm):  # type: ignore[type-arg]
    language = forms.ChoiceField(
        label=_("Language"),
        choices=[("", _("Browser language")), *settings.LANGUAGES],
        widget=LanguageSelect,
        help_text=_("Also used for the emails you receive."),
        required=False,
    )
    theme = forms.ChoiceField(
        label=_("Theme"),
        choices=[("", _("Automatic")), *Theme.choices],
        widget=forms.RadioSelect,
        required=False,
    )

    class Meta:
        model = User
        fields = ("language", "theme")
