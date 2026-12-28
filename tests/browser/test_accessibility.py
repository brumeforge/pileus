"""Every page, in both themes, on the narrowest and on a wide screen."""

import pytest
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import BrowserContext
from pytest_django.fixtures import Settings as SettingsWrapper

SIGNED_OUT = {"/nowhere": 404}
SIGNED_IN = {"/preferences/": 200}

# Off by default, although WCAG 2.2 AA asks for it.
OPTIONS = {"rules": {"target-size": {"enabled": True}}}


@pytest.mark.parametrize("width", [320, 1440])
@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize(("path", "status"), [*SIGNED_OUT.items(), *SIGNED_IN.items()])
def test_a_page_is_accessible(
    request: pytest.FixtureRequest,
    context: BrowserContext,
    settings: SettingsWrapper,
    path: str,
    status: int,
    theme: str,
    width: int,
) -> None:
    settings.PORTAL_NAME = "Donaudampfschifffahrtsgesellschaft"
    if path in SIGNED_IN:
        request.getfixturevalue("signed_in")
    page = context.new_page()
    page.emulate_media(color_scheme=theme)  # type: ignore[arg-type]
    page.set_viewport_size({"width": width, "height": 800})
    complaints: list[str] = []
    # The browser also reports there what the content security policy blocks.
    page.on("console", lambda message: complaints.append(message.text))
    response = page.goto(path)
    assert response is not None
    assert (response.status, response.request.redirected_from) == (status, None)
    expected = [f"status of {status}"] if status != 200 else []
    assert len(complaints) == len(expected), complaints
    assert all(text in complaint for text, complaint in zip(expected, complaints, strict=True))
    assert page.evaluate("document.documentElement.scrollWidth") <= width

    # axe does not judge a text over a gradient.
    page.evaluate("document.body.style.backgroundImage = 'none'")
    results = Axe().run(page, options=OPTIONS)
    assert results.violations_count == 0, results.generate_report()
    unsure = [check["id"] for check in results.response["incomplete"]]
    assert "color-contrast" not in unsure
