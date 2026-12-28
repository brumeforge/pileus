# Pileus

A self-hosted single sign-on portal for homes and small teams: one light container that puts your
applications behind one login, and that you manage from a clean interface.

> [!WARNING]
> Pileus is at the design stage: there is nothing to install yet. The
> [specifications](docs/specifications.md), in French, describe what is being built.

## What it will do

- **Protect any application** behind Traefik (forward auth), and sign people in to the others with
  OpenID Connect, Proxmox VE included.
- **Manage people in the browser**: invitations, groups, access rules per application, audit log and
  statistics.
- **Strong sign-in**: passkeys, TOTP, magic links and recovery codes.
- **Pages and mails that are pleasant to use**: accessible, translated (English and French first), and
  tested with Google Password Manager and Bitwarden.
- **Simple to run**: one container, SQLite, environment variables, no Redis. Built with Python, Django and
  [django-allauth](https://allauth.org).
- **Open to scripts and agents** through an API with limited, expiring tokens.

## Why another SSO?

Good ones exist, and if one of them fits your needs, use it: it is more proven than Pileus.

| Project | What Pileus wants in addition |
|---|---|
| [Authelia](https://www.authelia.com) | An administration interface (planned there, still being designed), invitations, translated mails out of the box |
| [Rauthy](https://github.com/sebadob/rauthy) | TOTP with an authenticator app. It is the closest project, and it had an independent audit |
| [VoidAuth](https://github.com/voidauth/voidauth) | Recovery codes and an audit log, both requested there; a permissive licence |
| [Pocket ID](https://github.com/pocket-id/pocket-id) | Sign-in methods other than passkeys, and forward auth built in |

Pileus also makes one security choice from the start: each protected application gets its own cookie, so
a compromised application never sees the portal's session. The full reasoning is in
[the decisions](docs/decisions.md), in French.

*Checked in December 2026. Corrections are welcome.*

## Security

Pileus has not been audited, and there is no release to rely on yet. An external review is a condition
for version 1.0.

## The name

A *pileus* is the small cap cloud that forms on top of a cumulus. In ancient Rome, it was also the cap
given to freed slaves.

## License

[MIT](LICENSE)
