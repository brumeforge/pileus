"""The settings of an installation, read from the environment."""

import dataclasses
import os
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from ipaddress import IPv4Network, IPv6Network, ip_network
from pathlib import Path
from typing import Any
from urllib.parse import SplitResult, unquote, urlsplit
from zoneinfo import ZoneInfo

import maxminddb

from pileus.accent import parse_accent

PREFIX = "PILEUS_"
FILE_SUFFIX = "_FILE"

# Strict on purpose: Django gives "*" and a leading dot a meaning in ALLOWED_HOSTS.
HOSTNAME = re.compile(r"[a-z0-9-]+(\.[a-z0-9-]+)*")

LOGO_TYPES = {".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp"}
LOGO_MAX_SIZE = 100_000


class ConfigError(Exception):
    """Every problem found, to fix them in one go. It is logged, so it never holds a value."""

    def __init__(self, problems: list[str]) -> None:
        super().__init__("Invalid configuration:\n" + "\n".join(f"- {p}" for p in problems))


@dataclass(frozen=True)
class SmtpServer:
    host: str
    port: int
    username: str
    implicit_tls: bool


def _split_url(value: str) -> SplitResult:
    try:
        url = urlsplit(value)
        _ = url.port
    except ValueError:
        raise ValueError("is not a valid address") from None
    if not url.hostname:
        raise ValueError("must name a host")
    return url


def _parse_public_url(value: str) -> str:
    """The origin as browsers write it: Django compares them as text."""
    url = _split_url(value)
    if not HOSTNAME.fullmatch(url.hostname or ""):
        raise ValueError("must name a host with letters, digits, dots and hyphens only")
    # Browsers trust plain HTTP on localhost, which development relies on.
    if url.scheme != "https" and not (url.scheme == "http" and url.hostname == "localhost"):
        raise ValueError("must start with https://")
    if url.path not in ("", "/") or url.query or url.fragment or url.username is not None:
        raise ValueError("must be a scheme and a host only, like https://auth.example.com")
    default_port = 443 if url.scheme == "https" else 80
    port = "" if url.port in (None, default_port) else f":{url.port}"
    return f"{url.scheme}://{url.hostname}{port}"


def _parse_secret_key(value: str) -> str:
    if len(value) < 32:
        raise ValueError("must be at least 32 characters long; `openssl rand -base64 48` makes one")
    return value


def _parse_smtp_url(value: str) -> SmtpServer:
    url = _split_url(value)
    if url.scheme not in ("smtps", "smtp"):
        raise ValueError("must start with smtps:// (TLS) or smtp:// (STARTTLS)")
    if url.password is not None:
        raise ValueError("must not contain the password, which goes in PILEUS_SMTP_PASSWORD")
    implicit_tls = url.scheme == "smtps"
    return SmtpServer(
        host=url.hostname or "",
        port=url.port or (465 if implicit_tls else 587),
        username=unquote(url.username or ""),
        implicit_tls=implicit_tls,
    )


def _parse_data_dir(value: str) -> Path:
    """Nothing is created here: checking the configuration must not change anything."""
    path = Path(value)
    existing = next(p for p in (path, *path.absolute().parents) if p.exists())
    if not existing.is_dir() or not os.access(existing, os.W_OK | os.X_OK):
        raise ValueError(f"cannot be written to: {existing} is not a writable directory")
    return path


def _parse_networks(value: str) -> list[IPv4Network | IPv6Network]:
    try:
        networks = [ip_network(part.strip()) for part in value.split(",") if part.strip()]
    except ValueError:
        raise ValueError("must be addresses or networks, separated by commas") from None
    if any(network.prefixlen == 0 for network in networks):
        raise ValueError("must not trust every address: visitors could then forge theirs")
    return networks


def _parse_count(value: str) -> int:
    if not value.isdecimal() or not 1 <= int(value) <= 1000:
        raise ValueError("must be a whole number from 1 to 1000")
    return int(value)


def _parse_yes_or_no(value: str) -> bool:
    if value not in ("yes", "no"):
        raise ValueError("must be yes or no")
    return value == "yes"


def _parse_time_zone(value: str) -> str:
    try:
        ZoneInfo(value)
    except ValueError, OSError, KeyError:
        raise ValueError("must be a time zone, like Europe/Paris") from None
    return value


def _parse_logo(value: str) -> Path | None:
    if not value:
        return None
    path = Path(value)
    if path.suffix not in LOGO_TYPES:
        raise ValueError(f"must be one of these files: {', '.join(LOGO_TYPES)}")
    if not path.is_file() or not os.access(path, os.R_OK):
        raise ValueError(f"cannot be read: {path}")
    if path.stat().st_size > LOGO_MAX_SIZE:
        raise ValueError("must weigh at most 100 kB, for the sign-in page to stay fast")
    return path


def _parse_places(value: str) -> Path | None:
    if not value:
        return None
    path = Path(value)
    try:
        with maxminddb.open_database(path) as database:
            kind = database.metadata().database_type
    except OSError, ValueError, maxminddb.InvalidDatabaseError:
        raise ValueError(f"is not a readable MMDB file: {path}") from None
    # The pages name their source, as its licence asks.
    if not kind.startswith("DBIP-City"):
        raise ValueError(f"must be the city database of DB-IP, not {kind}")
    return path


def _parse_language(value: str) -> str:
    # Imported here: Django's settings load this module.
    from pileus.languages import AVAILABLE

    if value not in AVAILABLE:
        raise ValueError(f"must be one of: {', '.join(AVAILABLE)}")
    return value


def _setting(parse: Callable[[str], Any], doc: str, default: str | None = None) -> Any:
    """A setting without a default is required. `doc` is in French, like the page made from it."""
    return field(metadata={"parse": parse, "doc": doc, "default": default}, repr=False)


@dataclass(frozen=True, kw_only=True)
class Config:
    url: str = _setting(
        _parse_public_url,
        "Adresse publique du portail, en HTTPS, par exemple `https://auth.example.com`. "
        "`http://localhost` est accepté pour le développement. **Les clés d'accès sont liées à ce "
        "nom** : elles ne marchent plus si le portail en change.",
    )
    secret_key: str = _setting(
        _parse_secret_key,
        "Clé qui protège les sessions et les secrets enregistrés, d'au moins 32 caractères. "
        "`openssl rand -base64 48` en crée une. **À ne pas perdre** : sans elle, les codes des "
        "applications et les codes de secours ne marchent plus.",
    )
    smtp_url: SmtpServer = _setting(
        _parse_smtp_url,
        "Serveur d'envoi des mails : `smtps://compte@mail.example.com:465` (TLS) ou "
        "`smtp://compte@mail.example.com:587` (STARTTLS). La connexion est toujours chiffrée. "
        "Un `@` dans le nom du compte s'écrit `%40`.",
    )
    smtp_password: str = _setting(str, "Mot de passe du compte d'envoi.", default="")
    mail_from: str = _setting(
        str,
        "Expéditeur des mails, par exemple `Portail <auth@example.com>`. Sans ce réglage, c'est "
        "le compte d'envoi. Sans nom, c'est celui du portail. Obligatoire si ce compte n'est pas "
        "une adresse mail.",
        default="",
    )
    trusted_proxies: list[IPv4Network | IPv6Network] = _setting(
        _parse_networks,
        "Adresses des proxys placés devant Pileus, comme Traefik : `172.18.0.1` ou "
        "`172.18.0.0/16`, séparées par des virgules. Eux seuls peuvent dire d'où vient une visite. "
        "**À régler derrière un proxy** : sinon, tous les visiteurs partagent les mêmes "
        "limites d'essais, et Pileus n'ouvre aucune application protégée.",
        default="",
    )
    session_hours: int = _setting(
        _parse_count,
        "Durée d'une session, en heures, sans « Rester connecté ». Elle s'arrête aussi à la "
        "fermeture du navigateur.",
        default="12",
    )
    remember_days: int = _setting(
        _parse_count, "Durée d'une session avec « Rester connecté », en jours.", default="30"
    )
    remember_by_default: bool = _setting(
        _parse_yes_or_no,
        "« Rester connecté » coché d'avance : `yes` ou `no`.",
        default="yes",
    )
    data_dir: Path = _setting(
        _parse_data_dir,
        "Dossier des données, à placer dans un volume et à sauvegarder.",
        default="data",
    )
    name: str = _setting(
        str, "Nom du portail, affiché partout : celui de la maison, de l'équipe…", default="Pileus"
    )
    logo: Path | None = _setting(
        _parse_logo,
        "Logo du portail : un fichier SVG, PNG ou WebP, carré, de 100 ko au plus.",
        default="",
    )
    accent: str = _setting(
        parse_accent,
        "Couleur du bandeau, des boutons et des liens, écrite `#rrvvbb`. Une couleur trop claire "
        "pour rester lisible est refusée. Les nuances du thème sombre en sont déduites. Choisir "
        "celle de `PILEUS_LOGO`.",
        default="#cb492c",
    )
    places: Path | None = _setting(
        _parse_places,
        "Base des lieux, pour situer à peu près les connexions : le fichier MMDB « City Lite » de "
        "[DB-IP](https://db-ip.com/db/download/ip-to-city-lite). Voir "
        "[l'exploitation](exploitation.md#situer-les-connexions). Sans elle, aucun lieu n'est "
        "affiché.",
        default="",
    )
    time_zone: str = _setting(
        _parse_time_zone,
        "Fuseau des heures affichées dans les pages et les mails, par exemple `Europe/Paris`.",
        default="UTC",
    )
    default_language: str = _setting(
        _parse_language,
        "Langue quand ni le compte ni le navigateur n'en demandent une disponible : `en` ou `fr`.",
        default="en",
    )


def load(environ: Mapping[str, str] = os.environ) -> Config:
    problems: list[str] = []
    values: dict[str, Any] = {}
    known: set[str] = set()
    for setting in dataclasses.fields(Config):
        name = PREFIX + setting.name.upper()
        known |= {name, name + FILE_SUFFIX}
        try:
            text = _read(environ, name) or setting.metadata["default"]
            if text is None:
                raise ValueError("is required")
            values[setting.name] = setting.metadata["parse"](text)
        except ValueError as problem:
            problems.append(f"{name} {problem}")
    problems += [
        f"{name} is not a known setting"
        for name in sorted(environ)
        if name.startswith(PREFIX) and name not in known
    ]

    if {"smtp_url", "smtp_password", "mail_from"} <= values.keys():
        smtp = values["smtp_url"]
        if bool(smtp.username) != bool(values["smtp_password"]):
            problems.append(
                "PILEUS_SMTP_URL must name the account and PILEUS_SMTP_PASSWORD its password, "
                "or neither for a server without sign-in"
            )
        values["mail_from"] = values["mail_from"] or smtp.username
        if "@" not in values["mail_from"]:
            problems.append("PILEUS_MAIL_FROM is required when the SMTP account is not an address")

    if problems:
        raise ConfigError(problems)
    return Config(**values)


def _read(environ: Mapping[str, str], name: str) -> str:
    """An empty variable counts as absent: that is what an unset Compose variable gives."""
    value = environ.get(name, "").strip()
    path = environ.get(name + FILE_SUFFIX, "").strip()
    if value and path:
        raise ValueError(f"and {name}{FILE_SUFFIX} are both set: keep only one")
    if not path:
        return value
    # The path is not shown: it may be the secret itself, set in the wrong variable.
    try:
        value = Path(path).read_text().strip()
    except OSError, ValueError:
        raise ValueError(f"cannot be read: check the path in {name}{FILE_SUFFIX}") from None
    if not value:
        raise ValueError(f"is empty in the file that {name}{FILE_SUFFIX} names")
    return value


def reference() -> str:
    """The page that documents every setting."""
    rows = "\n".join(
        f"| `{PREFIX}{setting.name.upper()}` | {_default_cell(setting.metadata['default'])} "
        f"| {setting.metadata['doc']} |"
        for setting in dataclasses.fields(Config)
    )
    return f"""\
# Configuration

<!-- Page générée : `uv run pileus config docs > docs/configuration.md` -->

Pileus se règle par des variables d'environnement. Celles marquées « obligatoire » suffisent, avec
le mot de passe du compte d'envoi, si ce compte est une adresse mail.

| Variable | Par défaut | Rôle |
|---|---|---|
{rows}

## Lire une valeur dans un fichier

Chaque variable existe aussi avec le suffixe `_FILE`, qui donne le chemin d'un fichier contenant la
valeur. C'est la façon d'utiliser les secrets de Docker, par exemple
`PILEUS_SECRET_KEY_FILE=/run/secrets/pileus_key`. Définir les deux est une erreur.

## Vérifier

Pileus refuse de démarrer si un réglage est absent, dangereux ou inconnu, et liste tous les
problèmes sans afficher de valeur. Pour vérifier sans démarrer :

```sh
pileus config check
```
"""


def _default_cell(default: str | None) -> str:
    if default is None:
        return "obligatoire"
    return f"`{default}`" if default else "aucun"
