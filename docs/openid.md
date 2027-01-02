# Connecter une application par OpenID Connect

Une application qui connaît OpenID Connect envoie elle-même ses visiteurs au portail, qui les lui renvoie connectés. Elle n'a
pas besoin de passer par Traefik : Proxmox ou une application mobile conviennent. Une même application peut aussi utiliser
les deux.

Les règles sont celles du portail : les [groupes admis](acces.md#donner-accès-à-une-application) et leur niveau. Personne
d'autre ne reçoit quoi que ce soit.

## Dans Pileus

1. « Ajouter une application », ou ouvrir la fiche d'une application existante. Sans domaine, Pileus passe directement à la
   suite ; sinon, « Activer OpenID Connect » est sur la fiche.
2. **Adresses de retour** : celles que donne l'application, souvent sous le nom « redirect URI ». Elles sont comparées
   caractère par caractère, port et barre finale compris. Il faut du `https://` ; `http://` n'est accepté que pour
   `localhost`, et une application mobile peut avoir la sienne (`com.example.app:/callback`).
3. **Type de client** : « Confidentiel » pour une application installée sur un serveur, « Public » pour celle d'un
   téléphone ou d'un ordinateur, qui ne peut pas garder un secret. Une application qui tourne seulement dans le navigateur,
   sans serveur, n'est pas encore prise en charge.
4. **Copier le secret**, montré une seule fois. Perdu, il se remplace depuis la fiche, et l'ancien ne marche plus.

## Dans l'application

| Ce qu'elle demande | Quoi mettre |
|---|---|
| Issuer, adresse du fournisseur | `https://auth.example.com` |
| Adresse de découverte | `https://auth.example.com/.well-known/openid-configuration` |
| Client ID et client secret | Ceux de la fiche |
| Scopes, portées | `openid profile email groups` |
| PKCE | Oui, méthode `S256` |

Le serveur de l'application doit pouvoir joindre le portail à cette adresse, et pas seulement les navigateurs. Le routeur du
portail ne doit pas porter le middleware `pileus` de Traefik.

Ce qu'elle reçoit, selon les portées :

| Portée | Informations |
|---|---|
| `openid` | `sub` : un code qui ne change jamais et n'est jamais redonné |
| `profile` | `preferred_username` (l'identifiant, qui ne change jamais non plus), `name`, `given_name`, `family_name` |
| `email` | `email`, `email_verified` |
| `groups` | `groups` : les noms de tous les groupes de la personne |

- **Ce qui manque n'est pas envoyé** : ni prénom ni adresse vides.
- **`email_verified` n'est vrai que si Pileus l'a constaté**, quand la personne a utilisé un lien « Mot de passe oublié ? »
  reçu à cette adresse. Une application peut refuser les autres. Vaultwarden, par exemple, l'exige.
- **Chaque application autorisée voit tous les groupes de la personne**, si elle demande `groups`.

## Proxmox VE

Adresse de retour : celle où l'on ouvre Proxmox, **sans barre finale**, par exemple `https://pve.example.com:8006`. Une par
nœud si on les ouvre séparément. Puis, sur un nœud :

```sh
pveum realm add pileus --type openid \
  --issuer-url https://auth.example.com \
  --client-id IDENTIFIANT_DU_CLIENT --client-key SECRET_DU_CLIENT \
  --username-claim username --autocreate 1 \
  --scopes "email profile groups" \
  --groups-claim groups --groups-autocreate 1 --groups-overwrite 1
pveum acl modify / --groups admin-pileus --roles PVEAdmin
```

- **`--username-claim username`** donne `camille@pileus`. Sans lui, les comptes portent le code `sub`, illisible, et cela
  ne se change plus ensuite.
- **Les groupes prennent le nom du royaume** : `admin` devient `admin-pileus`. Sans droit donné à l'un d'eux, on entre dans
  Proxmox sans rien y voir.
- **Gardez `root@pam`** : c'est lui qui répare Proxmox quand le portail est arrêté.

## Nextcloud

Avec l'application officielle « OpenID Connect user backend » (`user_oidc`). Adresse de retour :
`https://cloud.example.com/apps/user_oidc/code`. Puis, dans le dossier de Nextcloud :

```sh
sudo -u www-data php occ user_oidc:provider Pileus \
  --clientid=IDENTIFIANT_DU_CLIENT --clientsecret=SECRET_DU_CLIENT \
  --discoveryuri=https://auth.example.com/.well-known/openid-configuration \
  --scope="openid profile email groups" \
  --mapping-uid=preferred_username --unique-uid=0 \
  --group-provisioning=1 --mapping-groups=groups
```

- **`--unique-uid=0` avec `--mapping-uid=preferred_username`** donne des comptes nommés comme dans Pileus. C'est à choisir
  avant la première connexion. **Un compte Nextcloud du même nom serait alors repris** par la personne de Pileus : vérifiez
  la liste des comptes d'abord.
- **Si le portail a une adresse locale** vue de Nextcloud, celui-ci refuse de le joindre tant que
  `allow_local_remote_servers` n'est pas activé.
- Les clients mobiles et de bureau passent par le navigateur une fois, puis gardent leur propre jeton.

**Si les comptes existent déjà**, Nextcloud peut n'en créer aucun et garder leurs noms, leurs adresses et leurs groupes :

```sh
sudo -u www-data php occ config:system:set user_oidc auto_provision --value=false --type=boolean
```

Passer alors `--group-provisioning=0` et demander seulement `openid profile`. Chacun doit avoir le même identifiant des
deux côtés, sans tenir compte des majuscules.

## Jellyfin

Avec le greffon communautaire [SSO Authentication](https://github.com/k0lin/jellyfin-plugin-sso), qui reprend le
projet d'origine, archivé. Adresse de retour : `https://films.example.com/sso/OID/redirect/pileus`, où `pileus` est le nom
donné au fournisseur dans le greffon. Dans ses réglages :

| Réglage | Valeur |
|---|---|
| Point de terminaison OpenID | `https://auth.example.com` |
| Claim de rôle | `groups` |
| Scopes OIDC | `groups` |
| Rôles | Les groupes admis |
| Rôles administrateur | Le groupe des administrateurs de Jellyfin |
| Forcer le schéma | `https`, derrière un proxy |

On se connecte par `https://films.example.com/sso/OID/start/pileus`, à mettre en bouton sur la page de connexion. Les
téléviseurs et les applications mobiles passent par la connexion rapide (Quick Connect).

## Tracearr

Adresse de retour : `https://tracearr.example.com/api/v1/auth/oauth2/callback/oidc`. Puis dans son environnement :
`OIDC_ISSUER_URL=https://auth.example.com`, `OIDC_CLIENT_ID` et `OIDC_CLIENT_SECRET`.

Tracearr reconnaît son propriétaire à son **adresse mail** : elle doit être la même dans Pileus.

## Ce qui a été essayé pour de vrai

À chaque modification de Pileus, un [oauth2-proxy](https://oauth2-proxy.github.io/oauth2-proxy/) réel fait le parcours
entier dans un navigateur : déclaration, connexion, renouvellement des jetons, puis refus d'une personne sans groupe.

Ces applications ont été connectées à une vraie installation, à la main, en janvier 2027 :

| Application | Version | Ce qui a été vérifié |
|---|---|---|
| Proxmox VE | 9.3 | Connexion à deux facteurs, compte et groupes créés |
| Nextcloud | 35, `user_oidc` 8.13 | Connexion à des comptes existants, sans création de compte ni de groupe ; refus d'une personne sans groupe admis |
| Jellyfin | 12.4, greffon 5.1.1 | Connexion, compte créé sans droits d'administration |
| Tracearr | 3.4 | Connexion du propriétaire |

La création de comptes et de groupes dans Nextcloud n'a pas été essayée. La suite de conformité OpenID n'a pas encore été
passée.

## Retirer l'accès

- **Un compte désactivé** perd aussitôt tous ses jetons, même s'il est réactivé ensuite. Un changement de mot de passe les
  rend aussi inutilisables.
- **Une personne retirée des groupes admis** ne peut plus ni renouveler ses jetons, ni rien faire lire à l'application, dès
  l'appel suivant.
- **Mais l'application a sa propre session**, que Pileus ne sait pas encore fermer : la personne peut y rester jusqu'à ce
  qu'elle expire. Pour une urgence, fermez-la aussi dans l'application. Se déconnecter du portail ne la ferme pas non plus.
- **Un niveau relevé à « Renforcé »** s'applique à la prochaine connexion.

## Une application sans PKCE

PKCE empêche qu'un code de connexion intercepté serve à quelqu'un d'autre. Pileus l'exige de toutes. Si une application ne
sait vraiment pas l'envoyer, une dérogation se coche dans ses réglages : sa fiche et la liste le signalent tant qu'elle dure.
Une application sans secret n'y a pas droit.

## Si ça ne marche pas

| Ce qui se passe | Quoi faire |
|---|---|
| « … ne peut pas vous connecter », sur le portail | L'adresse de retour n'est pas déclarée à l'identique. La page montre celle qui est demandée : la copier dans les réglages. Si elle commence par `http://`, c'est l'application, ou son proxy, qui est à régler. |
| « … ne connaît pas cette application » | L'identifiant du client est faux, ou OpenID Connect a été désactivé puis réactivé, ce qui en donne un autre. |
| L'application parle d'`invalid_client` | Le secret est faux ou a été remplacé. |
| L'application parle de `code challenge` | Y activer PKCE avec `S256`, ou cocher la dérogation. |
| L'application refuse l'« issuer » | Il doit être exactement `PILEUS_URL`, sans barre finale. |
| L'application refuse l'adresse mail | `email_verified` est faux : la personne passe par « Mot de passe oublié ? », ou l'application accepte les adresses non vérifiées. |
| `429` sur l'introspection | Elle est limitée à 30 appels par minute et par adresse IP : `userinfo` ne l'est pas. |
| La signature est refusée | L'horloge de l'application est fausse, ou elle garde d'anciennes clés : la redémarrer. |
