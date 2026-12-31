# Configuration

<!-- Page générée : `uv run pileus config docs > docs/configuration.md` -->

Pileus se règle par des variables d'environnement. Celles marquées « obligatoire » suffisent, avec
le mot de passe du compte d'envoi, si ce compte est une adresse mail.

| Variable | Par défaut | Rôle |
|---|---|---|
| `PILEUS_URL` | obligatoire | Adresse publique du portail, en HTTPS, par exemple `https://auth.example.com`. `http://localhost` est accepté pour le développement. **Les clés d'accès sont liées à ce nom** : elles ne marchent plus si le portail en change. |
| `PILEUS_SECRET_KEY` | obligatoire | Clé qui protège les sessions et les secrets enregistrés, d'au moins 32 caractères. `openssl rand -base64 48` en crée une. **À ne pas perdre** : sans elle, les codes des applications et les codes de secours ne marchent plus. |
| `PILEUS_SMTP_URL` | obligatoire | Serveur d'envoi des mails : `smtps://compte@mail.example.com:465` (TLS) ou `smtp://compte@mail.example.com:587` (STARTTLS). La connexion est toujours chiffrée. Un `@` dans le nom du compte s'écrit `%40`. |
| `PILEUS_SMTP_PASSWORD` | aucun | Mot de passe du compte d'envoi. |
| `PILEUS_MAIL_FROM` | aucun | Expéditeur des mails, par exemple `Portail <auth@example.com>`. Sans ce réglage, c'est le compte d'envoi. Sans nom, c'est celui du portail. Obligatoire si ce compte n'est pas une adresse mail. |
| `PILEUS_TRUSTED_PROXIES` | aucun | Adresses des proxys placés devant Pileus, comme Traefik : `172.18.0.1` ou `172.18.0.0/16`, séparées par des virgules. Eux seuls peuvent dire d'où vient une visite. **À régler derrière un proxy** : sinon, tous les visiteurs partagent les mêmes limites d'essais, et Pileus n'ouvre aucune application protégée. |
| `PILEUS_SESSION_HOURS` | `12` | Durée d'une session, en heures, sans « Rester connecté ». Elle s'arrête aussi à la fermeture du navigateur. |
| `PILEUS_REMEMBER_DAYS` | `30` | Durée d'une session avec « Rester connecté », en jours. |
| `PILEUS_REMEMBER_BY_DEFAULT` | `yes` | « Rester connecté » coché d'avance : `yes` ou `no`. |
| `PILEUS_DATA_DIR` | `data` | Dossier des données, à placer dans un volume et à sauvegarder. |
| `PILEUS_NAME` | `Pileus` | Nom du portail, affiché partout : celui de la maison, de l'équipe… |
| `PILEUS_LOGO` | aucun | Logo du portail : un fichier SVG, PNG ou WebP, carré, de 100 ko au plus. |
| `PILEUS_ACCENT` | `#cb492c` | Couleur du bandeau, des boutons et des liens, écrite `#rrvvbb`. Une couleur trop claire pour rester lisible est refusée. Les nuances du thème sombre en sont déduites. Choisir celle de `PILEUS_LOGO`. |
| `PILEUS_PLACES` | aucun | Base des lieux, pour situer à peu près les connexions : le fichier MMDB « City Lite » de [DB-IP](https://db-ip.com/db/download/ip-to-city-lite). Voir [l'exploitation](exploitation.md#situer-les-connexions). Sans elle, aucun lieu n'est affiché. |
| `PILEUS_TIME_ZONE` | `UTC` | Fuseau des heures affichées dans les pages et les mails, par exemple `Europe/Paris`. |
| `PILEUS_DEFAULT_LANGUAGE` | `en` | Langue quand ni le compte ni le navigateur n'en demandent une disponible : `en` ou `fr`. |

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
