# Pileus : spécifications

*Version de travail du 28 décembre 2026.* Les raisons des choix sont dans [les décisions](decisions.md).

Pileus est un portail de connexion unique (SSO) auto-hébergé, pour une maison ou une petite équipe. Il
protège les applications derrière Traefik et sert de fournisseur d'identité OpenID Connect aux autres.

Un *pileus* est le petit nuage qui coiffe un cumulus. C'était aussi, à Rome, le bonnet des affranchis.

- **Dépôt :** `github.com/brumeforge/pileus`, public, licence MIT.
- **Priorité des exigences :** **1.0** (nécessaire pour remplacer Authelia) ou **Après**.

## 1. Objectifs

1. Gérer comptes, groupes et accès dans une interface, sans éditer de fichier sur le serveur.
2. Relier le plus d'applications auto-hébergées possible, Proxmox compris.
3. Être au moins aussi sûr qu'Authelia, avec des réglages sûrs par défaut.
4. Tenir dans un seul conteneur léger, sans base de données ni Redis à côté.
5. Offrir des pages et des mails sobres, accessibles, qui fonctionnent bien avec les gestionnaires de mots de passe.

### Hors périmètre

- SAML, Kerberos, SCIM, fédération d'annuaires d'entreprise.
- Haute disponibilité et plusieurs instances : une instance, une base SQLite.
- Connexion avec Google, GitHub, etc.
- Lecture du socket Docker pour découvrir les applications : il donne le contrôle de la machine.
- Thèmes complets : nom, logo et couleur d'accent suffisent.

## 2. Notions

| Notion | Définition |
|---|---|
| **Compte** | Une personne. Identifiant **définitif** et jamais réattribué, car des applications comme Proxmox nomment leurs comptes d'après lui. |
| **Groupe** | Un ensemble de comptes (`admin`, `famille`, `media`…). Nom en minuscules, chiffres et tirets, transmis aux applications. |
| **Application** | Un service relié, par le portail (forward-auth) ou par OpenID Connect. |
| **Règle d'accès** | Pour une application : les groupes admis et le niveau exigé. Sans règle, l'accès est refusé. |
| **Niveau** | **Simple** ou **renforcé** (deux facteurs), voir §4. |
| **Compte de service** | Une identité pour un script ou un agent, sans connexion interactive. |

## 3. Comptes, groupes et accès

| Id | Exigence | Priorité |
|---|---|---|
| CPT-1 | Créer, modifier, désactiver et supprimer un compte. Désactiver ferme toutes ses sessions et révoque ses jetons. | 1.0 |
| CPT-2 | Inviter par un lien à usage unique, avec les groupes choisis d'avance. La personne choisit elle-même son moyen de connexion : l'administrateur ne connaît jamais de mot de passe. | 1.0 |
| CPT-3 | Pas d'inscription libre. | 1.0 |
| CPT-4 | Gérer les groupes et leurs membres. Le groupe d'administration de Pileus ne peut pas perdre son dernier membre actif. | 1.0 |
| CPT-5 | Se connecter avec l'identifiant ou l'adresse mail, sans tenir compte des majuscules. | 1.0 |
| ACC-1 | Régler l'accès **par application** : groupes admis et niveau exigé, éventuellement un niveau différent par groupe. | 1.0 |
| ACC-2 | Ouvrir sans connexion certains chemins d'une application (page de statut publique, webhook). Chaque exception est signalée dans l'interface. | 1.0 |
| ACC-3 | « Que peut ouvrir cette personne ? » et « Qui peut ouvrir cette application ? », avec la règle qui l'explique. | 1.0 |
| ACC-4 | Accès temporaire à un groupe, avec date de fin. | Après |

## 4. Moyens de connexion

### Ce qui compte comme deux facteurs

| Méthode | Niveau obtenu |
|---|---|
| Mot de passe seul | Simple |
| Lien magique seul | Simple |
| Passkey **avec** vérification de la personne (empreinte, visage, code) | **Renforcé** : l'appareil, plus la personne |
| Mot de passe ou lien magique, puis TOTP ou passkey | **Renforcé** |
| Mot de passe, puis code de secours | **Renforcé**, et le code est consommé |
| Mot de passe, puis lien magique | **Simple** |

**Le lien magique n'est pas un second facteur.** Le mot de passe se réinitialise déjà par mail : qui
contrôle la boîte aurait les deux. Il sert à se connecter sans mot de passe.

| Id | Exigence | Priorité |
|---|---|---|
| MFA-1 | Plusieurs passkeys par compte, nommées, avec la date de dernière utilisation. Proposées dès le champ identifiant. | 1.0 |
| MFA-2 | TOTP standard (6 chiffres, 30 s), compatible avec toutes les applications courantes. Un code ne sert qu'une fois. | 1.0 |
| MFA-3 | Dix codes de secours à usage unique, montrés une seule fois, chiffrés dans la base. Mail à chaque utilisation. | 1.0 |
| MFA-4 | Lien magique : 10 minutes, usage unique, lié au navigateur qui l'a demandé. Une page de confirmation empêche les antivirus de messagerie de le consommer. Désactivable. | 1.0 |
| MFA-5 | Compte sans mot de passe possible, à partir de deux passkeys, ou d'une passkey, d'une adresse mail et des codes de secours. | 1.0 |
| MFA-6 | Si une application exige le niveau renforcé, demander seulement le facteur manquant. | 1.0 |
| MFA-7 | Toute action sensible (mail, mot de passe, facteurs, jetons, administration) redemande une preuve récente. | 1.0 |
| MFA-8 | Réinitialiser le mot de passe par mail **ne retire pas** le second facteur. | 1.0 |
| SES-1 | Voir ses sessions (appareil, lieu approximatif si disponible, dernière activité) et les fermer, une par une ou toutes. | 1.0 |
| SES-2 | Les sessions survivent à un redémarrage. Durées réglables, « rester connecté » coché ou non par défaut. | 1.0 |

## 5. Espace personnel

| Id | Exigence | Priorité |
|---|---|---|
| MOI-1 | Modifier prénom, nom, nom affiché et langue. Le thème (clair, sombre, automatique) se choisit sur chaque appareil, même sans être connecté. | 1.0 |
| MOI-2 | Changer d'adresse mail : effectif après confirmation par la **nouvelle** adresse, l'ancienne est prévenue. | 1.0 |
| MOI-3 | Photo de profil : recadrée, réencodée côté serveur, sans métadonnées, transmise aux applications (`picture`). SVG refusé. | 1.0 |
| MOI-4 | Gérer mot de passe, passkeys, TOTP, codes de secours et sessions. | 1.0 |
| MOI-5 | Page d'accueil listant les applications auxquelles la personne a droit, avec ses dernières connexions et quelques chiffres sur son compte. | 1.0 |
| MOI-6 | Historique de ses propres connexions. | 1.0 |
| MOI-7 | Télécharger ses données. | Après |

## 6. Administration

Visible des seuls administrateurs, et toujours au niveau renforcé.

| Id | Exigence | Priorité |
|---|---|---|
| ADM-1 | Gérer comptes, invitations, groupes, applications et comptes de service. | 1.0 |
| ADM-2 | Aider quelqu'un de bloqué : envoyer un lien de réinitialisation, retirer un second facteur perdu. La personne est prévenue par mail. | 1.0 |
| ADM-3 | Journal d'audit : qui, quoi, quand, d'où. Filtrable, exportable, non modifiable depuis l'interface. Il ne contient jamais de secret. | 1.0 |
| ADM-4 | Statistiques : connexions par jour, échecs, méthodes utilisées, part des comptes à deux facteurs, usage par application, comptes inactifs. | 1.0 |
| ADM-5 | État du service : version, envoi de mail (avec test), dernière sauvegarde, proxys de confiance, horloge. | 1.0 |
| ADM-6 | Assistants pour relier une application connue : ils donnent les valeurs exactes à copier. | 1.0 |
| ADM-7 | Alertes vers un webhook (ntfy, Gotify, Home Assistant…). | Après |

## 7. Relier les applications

### 7.1 Portail devant Traefik (forward-auth)

| Id | Exigence | Priorité |
|---|---|---|
| FWD-1 | Un point de contrôle pour le middleware `forwardAuth` de Traefik. Relier une application : un label Traefik et une fiche dans Pileus. | 1.0 |
| FWD-2 | En cas de succès, transmettre `Remote-User`, `Remote-Groups`, `Remote-Name` et `Remote-Email`, mêmes noms qu'Authelia. | 1.0 |
| FWD-3 | Rediriger un navigateur vers la connexion, puis vers la page demandée. Répondre `401` à un appel d'API, jamais une page HTML. | 1.0 |
| FWD-4 | **Cookie propre à chaque application**, voir §8. Permet aussi de protéger plusieurs domaines. | 1.0 |
| FWD-5 | Accepter un jeton de compte de service dans un en-tête dédié, pour qu'un script passe le portail. | 1.0 |
| FWD-6 | Caddy et nginx. | Après |

### 7.2 OpenID Connect

| Id | Exigence | Priorité |
|---|---|---|
| OIDC-1 | Code d'autorisation avec PKCE, découverte, `userinfo`, jetons de rafraîchissement à rotation, révocation, introspection. Ni flux implicite, ni flux par mot de passe. | 1.0 |
| OIDC-2 | Informations transmises : `sub` stable, `preferred_username`, `name`, `given_name`, `family_name`, `email`, `email_verified`, `picture`, `groups`. | 1.0 |
| OIDC-3 | `groups` disponible dans le jeton d'identité **et** `userinfo` : les applications ne lisent pas toutes au même endroit. | 1.0 |
| OIDC-4 | Adresses de retour comparées à l'identique, port compris, sans joker. | 1.0 |
| OIDC-5 | `client_secret_basic`, `client_secret_post` et clients publics avec PKCE. Une dérogation à PKCE est possible par application, et signalée. | 1.0 |
| OIDC-6 | Signature RS256, la mieux prise en charge. Rotation des clés sans coupure. | 1.0 |
| OIDC-7 | Déconnexion depuis l'application, et back-channel logout : se déconnecter de Pileus ferme aussi les applications compatibles. | 1.0 |
| OIDC-9 | Reprendre le logo qu'une application annonce à son enregistrement (`logo_uri`) : Pileus le télécharge une fois et le garde, sans jamais y renvoyer les navigateurs. Le logo déposé par un administrateur l'emporte. | 1.0 |
| OIDC-8 | Autorisation d'appareil (code à saisir), pour les TV et les outils en ligne de commande. | Après |

### 7.3 LDAP en lecture seule

**Après la 1.0.** Il servirait aux applications sans OpenID Connect fiable et aux clients
TV. LDAP ne sait pas demander un second facteur : on n'y accepterait que des **mots de passe
d'application**, jamais le mot de passe principal.

### 7.4 Compatibilité visée

État vérifié fin décembre 2026. Chaque ligne « 1.0 » a son guide dans la documentation et a été
essayée pour de vrai avant la sortie.

| Application | Liaison | À savoir | Priorité |
|---|---|---|---|
| Proxmox VE | OpenID Connect | Lit les groupes (`groups-claim`). Choisir `username` comme identifiant, sinon les comptes portent un code illisible. Garder `root@pam` en secours. | 1.0 |
| Nextcloud | OpenID Connect | Application `user_oidc`. Les clients mobiles et bureau gardent leur propre jeton. | 1.0 |
| Vaultwarden | OpenID Connect | Le mot de passe maître reste demandé par défaut. Exige une adresse vérifiée (`email_verified`). **Ne pas imposer le SSO** : une panne enfermerait aussi les mots de passe. | 1.0 |
| Home Assistant | OpenID Connect | Pas de prise en charge native. Intégration communautaire `hass-oidc-auth`, qui gère l'application mobile. | 1.0 |
| Jellyfin | OpenID Connect | Greffon communautaire : le dépôt d'origine (`9p4/jellyfin-plugin-sso`) est **archivé**. TV et mobile par Quick Connect. | 1.0 |
| Tracearr | OpenID Connect | Reconnaît le propriétaire à son adresse mail. | 1.0 |
| Seerr | Portail | OpenID Connect absent des versions stables. La connexion de Seerr reste demandée ensuite. | 1.0 |
| Radarr, Sonarr, Prowlarr, Bazarr, qBittorrent | Portail | Leur propre connexion est désactivée : à isoler sur un réseau privé. | 1.0 |
| Uptime Kuma | Portail | Pas d'OpenID Connect. Laisser ouvertes les pages de statut et les sondes « push ». | 1.0 |
| Tableau de bord Traefik | Portail | | 1.0 |
| Serveur de mail | Aucune | Pileus en dépend pour envoyer ses mails : le relier créerait une boucle. | – |

## 8. Sécurité

### Menaces et réponses

| Menace | Réponse |
|---|---|
| Mots de passe essayés en masse | Limites par adresse, et par compte depuis une même adresse. Le compte entier a une limite bien plus haute : personne ne doit pouvoir en enfermer un autre dehors. Voir [les limites d'essais](decisions.md#les-limites-dessais). |
| Découverte des comptes existants | Mêmes réponses et mêmes durées, que le compte existe ou non. |
| Mot de passe faible ou déjà volé | Solidité mesurée par `zxcvbn`, 12 caractères au moins, aucune composition imposée. Contrôle Have I Been Pwned en option (seul un fragment d'empreinte sort). |
| Hameçonnage | Passkeys mises en avant, liées au domaine. |
| **Application compromise qui vole la session SSO** | Le cookie du portail n'existe que sur le domaine du portail (`__Host-`). Chaque application reçoit le sien, inutilisable ailleurs. Un cookie posé sur tout le domaine parent serait transmis à chaque application. |
| Adresse IP inventée par le visiteur | `X-Forwarded-For` n'est lu que depuis les proxys déclarés, de droite à gauche. |
| En-têtes d'identité inventés | Le guide Traefik impose la liste d'en-têtes à écraser. L'application ne doit être joignable que par Traefik. |
| Redirection vers un site piégé | Retour limité aux applications déclarées. |
| Vol de la base ou d'une sauvegarde | Mots de passe en Argon2id, jetons hachés, secrets TOTP, codes de secours et clés de signature chiffrés avec une clé hors de la base. |
| CSRF, XSS, clickjacking | Jeton anti-CSRF, `SameSite`, CSP stricte sans script en ligne, `frame-ancestors 'none'`, aucune ressource externe. |
| Compte administrateur volé | Niveau renforcé obligatoire, preuve récente, journal, mail aux autres administrateurs lors d'un changement sensible. |

### Exigences

| Id | Exigence | Priorité |
|---|---|---|
| SEC-1 | Argon2id (64 Mio), avec un nombre limité de calculs simultanés pour borner la mémoire. | 1.0 |
| SEC-2 | Mail lors d'une connexion depuis un nouvel appareil et de tout changement de sécurité, avec quoi faire si « ce n'était pas moi ». | 1.0 |
| SEC-3 | Refus par défaut. Pileus ne démarre pas avec une configuration dangereuse ou un secret manquant, et dit pourquoi. | 1.0 |
| SEC-4 | Conteneur sans root, système de fichiers en lecture seule, aucune capacité Linux, image réduite au nécessaire et reconstruite à chaque correctif de sécurité. | 1.0 |
| SEC-5 | Protocoles confiés à des bibliothèques éprouvées. **Aucune cryptographie maison.** | 1.0 |
| SEC-6 | Chaque version passe la suite de conformité OpenID (profils Basic et Config). | 1.0 |
| SEC-7 | En intégration continue : analyse statique, vulnérabilités des dépendances, fuzzing des entrées non authentifiées. | 1.0 |
| SEC-8 | Images signées, avec inventaire des composants (SBOM). `SECURITY.md` avec signalement privé. | 1.0 |
| SEC-9 | Relecture de sécurité par une personne extérieure avant la 1.0. D'ici là, le README prévient que le projet n'est pas audité. | 1.0 |
| SEC-10 | Aucune télémétrie. Adresses IP effacées du journal après 90 jours, durée réglable. | 1.0 |

### Panne et secours

- **Pileus arrêté :** les applications du portail sont fermées, jamais ouvertes. La documentation demande un
  compte local de secours pour chaque application importante.
- **Mail en panne :** passkeys, TOTP et codes de secours continuent de fonctionner.
- **Administrateur bloqué :** `pileus admin recover <identifiant>`, depuis le serveur, affiche un lien à
  usage unique.

## 9. Interface et mails

| Id | Exigence | Priorité |
|---|---|---|
| UI-1 | Sobre et moderne : une action principale par écran, thèmes clair et sombre, du téléphone au grand écran. | 1.0 |
| UI-2 | Application entièrement traduite, voir « Traduction » ci-dessous. | 1.0 |
| UI-3 | WCAG 2.2 niveau AA : clavier, lecteur d'écran, contrastes, zoom à 400 %, animations réduites. Vérifié automatiquement, puis à la main. | 1.0 |
| UI-4 | Connexion par mot de passe, lien magique, TOTP et codes de secours possibles **sans JavaScript**. Seules les passkeys l'exigent. | 1.0 |
| UI-5 | Nom, logo et couleur d'accent réglables. Un accent trop peu contrasté est refusé. | 1.0 |
| UI-6 | Mails : même identité que le portail, HTML et texte, lisibles en mode sombre, sans image distante ni pistage. | 1.0 |
| UI-7 | Messages d'erreur utiles : ce qui s'est passé et quoi faire. | 1.0 |

### Traduction

| Id | Exigence | Priorité |
|---|---|---|
| TRA-1 | Français et anglais complets dès la 1.0 : portail, espace personnel, administration, mails et messages d'erreur. | 1.0 |
| TRA-2 | Langue choisie dans cet ordre : préférence du compte, navigateur, langue par défaut de l'installation (`PILEUS_DEFAULT_LANGUAGE`). Sélecteur visible dès la page de connexion. | 1.0 |
| TRA-3 | Mails dans la langue du destinataire, objet compris. Une invitation part dans la langue choisie par l'administrateur. | 1.0 |
| TRA-4 | Aucun texte dans le code : un fichier par langue. Ajouter une langue ne demande que ce fichier, et un guide de contribution l'explique. | 1.0 |
| TRA-5 | Pluriels, dates et nombres suivent la langue. L'attribut `lang` de la page est exact, pour les lecteurs d'écran. | 1.0 |
| TRA-6 | L'intégration continue refuse un texte manquant en français ou en anglais. Dans les autres langues, il s'affiche en anglais. | 1.0 |
| TRA-7 | Noms et descriptions des applications traduisibles par l'administrateur. | Après |
| TRA-8 | Langues écrites de droite à gauche, et traduction en ligne par la communauté (Weblate). | Après |

L'API et le journal d'audit utilisent des codes stables, jamais des phrases traduites : un script ne dépend pas
de la langue.

### Gestionnaires de mots de passe (Google, Bitwarden, Apple)

- De vrais `<form>` et de vrais champs, dans la page dès le chargement, à une adresse stable.
- Identifiant et mot de passe **sur le même écran**.
- Attributs `autocomplete` exacts : `username webauthn`, `current-password`, `new-password`, `one-time-code`.
- Un seul champ pour le code TOTP, et non six cases. Coller est toujours permis.
- Identifiant présent dans les formulaires de changement de mot de passe, pour mettre à jour la bonne entrée.
- `/.well-known/change-password` redirige vers la page de changement.
- Essais réels à chaque version majeure : enregistrer, remplir et mettre à jour, avec Google et Bitwarden.

## 10. Configuration et exploitation

**Principe :** ce qui décrit l'installation est dans l'environnement ; ce qui vit (comptes, groupes) est dans la base.

| Id | Exigence | Priorité |
|---|---|---|
| CFG-1 | Tout réglage du service a une variable `PILEUS_*`. Variante `_FILE` pour lire un secret dans un fichier (secrets Docker). | 1.0 |
| CFG-2 | Démarrer avec trois réglages : l'adresse publique, la clé secrète et le SMTP. Le reste a une valeur sûre par défaut. | 1.0 |
| CFG-3 | Applications et groupes déclarables dans un fichier YAML versionné. Ils apparaissent alors en lecture seule dans l'interface, sans conflit possible. | 1.0 |
| CFG-4 | `pileus config check` valide la configuration sans démarrer. | 1.0 |
| CFG-5 | Tout l'état dans un volume. Sauvegarde cohérente à chaud, planifiable, et commande de restauration. | 1.0 |
| CFG-6 | Migrations de base automatiques, avec une sauvegarde juste avant. | 1.0 |
| CFG-7 | `/healthz`, journaux JSON, métriques Prometheus sur un port séparé et désactivé par défaut. | 1.0 |
| CFG-8 | Images `amd64` et `arm64`. SemVer, journal des changements. | 1.0 |

```yaml
services:
  pileus:
    image: ghcr.io/brumeforge/pileus:1
    read_only: true
    environment:
      PILEUS_URL: https://auth.example.com
      PILEUS_SECRET_KEY_FILE: /run/secrets/pileus_key
      PILEUS_SMTP_URL: smtps://pileus%40example.com@mail.example.com:465
      PILEUS_SMTP_PASSWORD_FILE: /run/secrets/pileus_smtp
      PILEUS_TRUSTED_PROXIES: 172.18.0.1
    volumes:
      - pileus:/data
```

### Légèreté

| Mesure | Cible |
|---|---|
| Conteneurs | 1 |
| Mémoire au repos | moins de 120 Mo |
| Mémoire maximale, connexions simultanées comprises | moins de 256 Mo |
| Image | moins de 250 Mo |
| Contrôle d'une requête par le portail (95ᵉ centile) | moins de 5 ms |
| Page de connexion | moins de 100 Ko |

### Venir d'Authelia

| Id | Exigence | Priorité |
|---|---|---|
| MIG-1 | Importer comptes, groupes et empreintes Argon2id depuis le fichier d'Authelia : personne ne change de mot de passe. | 1.0 |
| MIG-2 | Reprendre les identifiants OpenID Connect (`sub`), pour que les applications reconnaissent leurs comptes. | 1.0 |
| MIG-3 | Reprendre TOTP et passkeys si l'export d'Authelia le permet. Les passkeys exigent de garder le même domaine. **Faisabilité à prouver.** | 1.0 |
| MIG-4 | Guide de remplacement d'Authelia, avec retour en arrière. | 1.0 |

## 11. API et agents

| Id | Exigence | Priorité |
|---|---|---|
| API-1 | API REST `/api/v1`, décrite en OpenAPI, couvrant toute l'administration. | 1.0 |
| API-2 | Comptes de service, avec des jetons à droits limités (`users:read`, `groups:write`…), expiration obligatoire, montrés une seule fois et stockés hachés. | 1.0 |
| API-3 | Un jeton ne peut ni créer un jeton plus puissant que lui, ni ajouter un administrateur, sauf droit explicite. | 1.0 |
| API-4 | Chaque appel est attribué au compte de service dans le journal. Limite de débit par jeton. | 1.0 |
| API-5 | Commande `pileus` pour les mêmes opérations depuis le serveur, avec sortie JSON. | 1.0 |
| API-6 | Serveur MCP pour les agents, en lecture seule par défaut. | Après |

## 12. Choix techniques

| Sujet | Choix | Pourquoi |
|---|---|---|
| Langage | **Python 3.14**, Django 6 | [Décision du 28 décembre 2026](decisions.md#python-plutôt-que-go). |
| Connexion, passkeys, TOTP, codes de secours, sessions | `django-allauth` | MIT, très actif, traduit en français. Vérifie toujours la personne lors d'une connexion par passkey, et refuse un code TOTP déjà utilisé. |
| OpenID Connect | `django-allauth` (`idp`) | Même brique, donc mêmes comptes et mêmes sessions. **À compléter :** PKCE obligatoire aussi pour les clients confidentiels, back-channel logout, `groups` et `picture`. Pas de certification annoncée, d'où SEC-6. |
| Pages | HTML rendu par le serveur, très peu de JavaScript | CSP stricte, accessibilité, gestionnaires de mots de passe, peu de dépendances. |
| Données | SQLite, sessions comprises | Rien d'autre à exploiter, sauvegarde simple. |
| Serveur | Gunicorn, un seul processus et plusieurs fils | Chaque processus de plus coûte environ 70 Mo, et un seul suffit largement pour une maison. |
| Outils | uv, ruff, mypy, pytest, commitizen | Les mêmes que Cumulus. |
| Essais | Unitaires, navigateur réel avec passkey virtuelle, Traefik réel, suite de conformité OpenID | On teste ce que voient l'utilisateur et l'application. |

### Documentation

README en anglais, documentation en français dans `docs/` : démarrage en dix minutes, toutes les variables (page
**générée depuis le code**), un guide par application, exploitation, modèle de sécurité, API, venir
d'Authelia, dépannage.

## 13. Décisions prises

Python, passkey seule comptée comme deux facteurs, LDAP après la 1.0 : les raisons sont dans
[les décisions](decisions.md).

## 14. Étapes

Chaque étape donne quelque chose d'utilisable.

| Étape | Contenu | Terminée quand |
|---|---|---|
| **0.1 Portail** | Comptes, invitations, mot de passe, passkeys, TOTP, codes de secours, sessions, mails, forward-auth, traduction en place dès le premier écran | Le tableau de bord Traefik est protégé par Pileus |
| **0.2 Identité** | OpenID Connect, espace personnel complet, lien magique | Proxmox et Nextcloud s'y connectent |
| **0.3 Administration** | Interface complète, règles d'accès, journal, statistiques | Plus aucun fichier à éditer pour gérer un compte |
| **0.4 Ouverture** | API, comptes de service, commande, fichier YAML | Un script crée une invitation avec un jeton limité |
| **0.5 Bascule** | Import Authelia, sauvegarde, guides par application | Toutes les applications « 1.0 » du §7.4 fonctionnent |
| **1.0** | Conformité OpenID, relecture extérieure, documentation complète | Toutes les exigences « 1.0 » sont tenues |

Pileus s'installe **à la place** d'Authelia, sans période côte à côte ([décision](decisions.md#à-la-place-dauthelia)).
Avant la 0.2, une application qui se connecte par OpenID Connect garde donc ses propres comptes.
