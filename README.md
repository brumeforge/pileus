# Pileus

A self-hosted single sign-on portal for homes and small teams: one light container that puts your
applications behind one login, and that you manage from a clean interface.

> [!WARNING]
> Pileus is young and has not been audited. It protects applications behind Traefik and signs people in
> by OpenID Connect; the rest of the [specifications](docs/specifications.md) is still to come. Keep
> another way into what matters.

<p align="center">
  <img src="docs/images/sign-in-phone-en.png" width="230" alt="Signing in to open the Films application">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/applications-dark-en.png">
    <img src="docs/images/applications-en.png" width="560" alt="The applications that Alice can open">
  </picture>
</p>

## What it does

- **Protects any application behind Traefik** (forward auth), with access rules per group, and two
  factors where you ask for them.
- **OpenID Connect provider** for the applications that support it, with the same rules: authorization
  code with PKCE, exact return addresses, and access checked again each time a token is used.
- **Strong sign-in**: passkeys, authenticator apps and recovery codes. Accounts with an email
  address are told of each new device and of each change of password or second factor.
- **Invites people by email or with a link**: they choose their username, then a passkey or a password.
- **Managed in the browser**: people, groups and applications, who can open what, and why, and
  statistics on how the portal is used.
- **Pages and emails that are pleasant to use**: accessible, light and dark, in English and French,
  made for password managers.
- **Simple to run**: one container without root, SQLite, environment variables, no Redis. Built with
  Python, Django and [django-allauth](https://allauth.org).

Planned: signing out of every application at once, magic links, an audit log, and an API with limited tokens
for scripts and agents.

![The security page: passkeys, password, authenticator app and recovery codes](docs/images/security-en.png)

## Getting started

The [ten-minute guide](docs/demarrage.md) goes from an empty server to a protected Traefik dashboard.
The documentation is in French for now:

- [Accounts, groups and applications](docs/acces.md)
- [Protecting an application with Traefik](docs/traefik.md)
- [Connecting an application by OpenID Connect](docs/openid.md)
- [Configuration](docs/configuration.md)
- [Running, backing up and troubleshooting](docs/exploitation.md)
- [Security model](docs/securite.md)
- [Translating Pileus](docs/traduction.md)

## Why another SSO?

Good ones exist, and if one of them fits your needs, use it: it is more proven than Pileus.

| Project | What Pileus wants in addition |
|---|---|
| [Authelia](https://www.authelia.com) | Accounts, groups and invitations managed in the browser (planned there, still being designed), translated mails out of the box |
| [Rauthy](https://github.com/sebadob/rauthy) | TOTP with an authenticator app. It is the closest project, and it had an independent audit |
| [VoidAuth](https://github.com/voidauth/voidauth) | Recovery codes and an audit log, both requested there; a permissive licence |
| [Pocket ID](https://github.com/pocket-id/pocket-id) | Sign-in methods other than passkeys, and forward auth built in |

Pileus also makes one security choice from the start: each protected application gets its own cookie, so
a compromised application never sees the portal's session. The full reasoning is in
[the decisions](docs/decisions.md), in French.

*Checked in December 2026. Corrections are welcome.*

## Security

Pileus has not been audited. An external review is a condition for version 1.0. The
[security model](docs/securite.md) says what it protects against, and what it does not. To report a
vulnerability, see [SECURITY.md](SECURITY.md).

## The name

A *pileus* is the small cap cloud that forms on top of a cumulus. In ancient Rome, it was also the cap
given to freed slaves.

## License

[MIT](LICENSE)
