# Protéger une application avec Traefik

Traefik demande à Pileus, pour chaque requête, si elle peut passer. L'application n'a rien à savoir de Pileus. Si elle
connaît OpenID Connect, [ce guide](openid.md) la connecte sans Traefik.

## Une seule fois : le middleware

Dans la configuration dynamique de Traefik (ou en labels, comme dans [Démarrer en dix minutes](demarrage.md), où il
s'appelle alors `pileus@docker`) :

```yaml
http:
  middlewares:
    pileus:
      forwardAuth:
        address: http://pileus:8000/forward-auth
        authResponseHeadersRegex: "(?i)^remote[-_]"
```

- **`address`** est l'adresse de Pileus sur le réseau Docker, pas son adresse publique.
- **`authResponseHeadersRegex`** est indispensable : Traefik retire alors de la requête tout en-tête `Remote-…` ou
  `Remote_…` écrit par le visiteur, puis met ceux de Pileus. Sans elle, n'importe qui pourrait se faire passer pour
  un autre. `(?i)` compte aussi : sans lui, l'en-tête du visiteur reste sur les chemins ouverts.
- **`trustForwardHeader`** doit rester absent : sinon, le visiteur pourrait dicter ce que Pileus juge.

Le réseau de Traefik doit figurer dans [`PILEUS_TRUSTED_PROXIES`](configuration.md). Pileus refuse de répondre à tout
autre. Mieux vaut un réseau que Traefik et Pileus sont seuls à partager : un conteneur voisin pourrait se faire passer
pour Traefik, et échapper aux limites d'essais.

## Pour chaque application

1. Dans Pileus, [créer l'application](acces.md#donner-accès-à-une-application) avec son domaine et ses règles. Elle doit être servie en HTTPS,
   sur le port 443.
2. Ajouter le middleware à son routeur :

```yaml
services:
  films:
    labels:
      traefik.http.routers.films.rule: Host(`films.example.com`)
      traefik.http.routers.films.middlewares: pileus@file
```

3. **Fermer tout autre chemin vers l'application** : ni port publié, ni réseau partagé avec un service auquel on ne fait
   pas confiance. Qui l'atteint sans passer par Traefik peut écrire lui-même les en-têtes.

## Ce que l'application reçoit

| En-tête | Contenu |
|---|---|
| `Remote-User` | L'identifiant, qui ne change jamais |
| `Remote-Groups` | Les groupes, séparés par des virgules |
| `Remote-Name` | Le nom affiché, en UTF-8 |
| `Remote-Email` | L'adresse mail, vide si le compte n'en a pas |

Ce sont les noms d'Authelia. Un chemin [ouvert sans connexion](acces.md#ouvrir-un-chemin-sans-connexion) n'en reçoit
aucun, même si la personne est connectée.

## Ce que voit le visiteur

| Il est | Dans un navigateur | Depuis un script |
|---|---|---|
| Inconnu | La page de connexion, puis la page demandée | `401` |
| Connu, sans accès | Une page qui le dit | `403` |
| Connu, avec un seul facteur au lieu de deux | De quoi prouver ou ajouter le second | `403` |

Se déconnecter du portail ferme aussitôt toutes les applications.

## Vérifier

Sur un chemin ouvert sans connexion, l'application ne doit recevoir aucun en-tête `Remote-User` :

```sh
curl -H 'Remote-User: intrus' https://films.example.com/status
```

Sur les autres, la même commande doit répondre `Sign in first.`

## Si ça ne marche pas

| Réponse | Cause |
|---|---|
| `No application of Pileus has this domain.` | Le domaine de l'application manque dans Pileus, ou diffère. |
| `This proxy is not in PILEUS_TRUSTED_PROXIES.` | L'adresse de Traefik est dans les journaux de Pileus. |
| « L'application ne s'est pas ouverte » | Le navigateur refuse les cookies de l'application, ou elle n'est pas en HTTPS. |
| `500` sur toutes les applications (ou `404`, avec le middleware en labels) | Traefik ne joint pas Pileus : tout reste fermé. |

Le chemin `/.pileus/` de chaque application est réservé : c'est par là qu'on y entre en revenant du portail.
