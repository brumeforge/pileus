# Pileus, guide for agents

Pileus is a self-hosted single sign-on portal, in Python with Django and django-allauth. What it must do
is in `docs/specifications.md`, and why it is built this way in `docs/decisions.md`, both in French. Issues
quote the requirement identifiers (`MFA-1`).

## Hosting

GitHub, `brumeforge/pileus`, public. This overrides the global GitLab instructions: `gh`, not `glab`. The
README is in English, `docs/`, issues and pull requests are in French. Nothing about a real installation
(domain, address, names) goes in the repository: use `example.com`.

## Commands

```sh
uv sync                                        # environment
uv run playwright install chromium             # for the browser tests; gettext and Docker are needed too
uv run pre-commit install                      # once per clone; worktrees share the hooks
uv run pytest                                  # all tests
uv run pytest tests/test_x.py::test_y          # single test
uv run pytest --cov=pileus --cov-report=term-missing
uv run ruff check . && uv run ruff format --check .
uv run mypy .
docker build -t pileus:dev . && tests/check_image.sh pileus:dev
uv run pileus config docs > docs/configuration.md   # after changing a setting
uv run pytest tests/browser/screenshots.py     # after changing a page shown in the documentation
```

After changing a text: `cd pileus && uv run django-admin makemessages -l fr -e py,html,txt --add-location=file --no-wrap`,
then translate it. Every new page is added to `tests/browser/test_accessibility.py`.

## Interface

The interface uses Brume. Read `pileus/static/brume/AGENTS.md` before writing HTML, then the page of each component
you use. Never edit `pileus/static/brume/`: an update replaces the whole folder with the one of a
[version](https://github.com/brumeforge/design-system/tags) of the design system.

- The layouts are `sign_in.html` and `second_step.html` (signed out, or one more proof), `setup.html` (invitation),
  `page.html` (signed in), `error_page.html` and `wrong_account.html` (an error page that offers another account). A page
  extends one of them.
- `{{ form }}` and `field.as_field_group` already give the markup of Brume: the templates are in
  `pileus/templates/django/forms/`. Above a form, include `refusal.html`; a form of one field only shows its error
  under it, and takes the focus.
- `icon.html` and `message.html` are the includes for an icon and a message.
- A page of the administration is a route of `pileus/administration/urls.py`: its `protected` asks for an
  administrator, two factors and a recent proof.
- `pileus/static/pileus.css` only holds what Brume does not have, with its tokens. Look for a component first.
- `tests/brume.py` runs the `check.py` of Brume on every page that a test renders: a page without a test is not checked.

## Rules

- **No home-made cryptography or protocol.** Sign-in goes through django-allauth: extend it by its adapters
  and settings, and never copy its internals.
- **Refuse by default.** A missing rule, setting or header closes access.
- Never log a password, a code, a token or a link that signs someone in.
- Every page works without JavaScript, passkeys apart, and without inline script or style.
- SQLite is the only database. A security rule on data lives in the database (constraint or trigger), with a
  test that bypasses `save()`.
