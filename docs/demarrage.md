# Démarrer en dix minutes

À la fin de ce guide, Traefik et Pileus tournent sur votre serveur, et le tableau de bord de Traefik n'est ouvert qu'à
vous. Traefik est déjà installé ? Reprenez seulement le service `pileus` ci-dessous, avec ses labels, sur un réseau que
Pileus ne partage qu'avec Traefik.

## Ce qu'il faut

- Un serveur Linux avec Docker et Docker Compose, joignable depuis Internet sur les ports 80 et 443.
- Deux noms de domaine qui mènent à ce serveur : ici `auth.example.com` pour le portail et `traefik.example.com` pour le
  tableau de bord. **Choisissez bien celui du portail** : les passkeys y sont liées.
- Un compte pour envoyer des mails (SMTP).

## 1. Préparer les secrets

```sh
mkdir -p pileus/secrets && cd pileus
openssl rand -base64 48 > secrets/pileus_key
read -rsp 'Mot de passe SMTP : ' password && printf '%s' "$password" > secrets/pileus_smtp
```

**Gardez une copie de `secrets/pileus_key`** hors du serveur, par exemple dans un gestionnaire de mots de passe.

## 2. Écrire `compose.yaml`

Remplacez les domaines, l'adresse mail et le serveur d'envoi.

```yaml
services:
  traefik:
    image: traefik:v3.6
    restart: unless-stopped
    command:
      - --api
      - --providers.docker.exposedByDefault=false
      - --entryPoints.web.address=:80
      - --entryPoints.web.http.redirections.entryPoint.to=websecure
      - --entryPoints.websecure.address=:443
      - --entryPoints.websecure.http.tls.certResolver=letsencrypt
      - --certificatesResolvers.letsencrypt.acme.email=camille@example.com
      - --certificatesResolvers.letsencrypt.acme.storage=/certificates/acme.json
      - --certificatesResolvers.letsencrypt.acme.httpChallenge.entryPoint=web
    ports: ["80:80", "443:443"]
    networks: [portail]
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
      - certificates:/certificates
    labels:
      traefik.enable: true
      traefik.http.routers.dashboard.rule: Host(`traefik.example.com`)
      traefik.http.routers.dashboard.entryPoints: websecure
      traefik.http.routers.dashboard.service: api@internal
      traefik.http.routers.dashboard.middlewares: pileus

  pileus:
    image: ghcr.io/brumeforge/pileus:0.1
    restart: unless-stopped
    read_only: true
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    mem_limit: 512m
    environment:
      PILEUS_URL: https://auth.example.com
      PILEUS_SECRET_KEY_FILE: /run/secrets/pileus_key
      PILEUS_SMTP_URL: smtps://pileus%40example.com@mail.example.com:465
      PILEUS_SMTP_PASSWORD_FILE: /run/secrets/pileus_smtp
      PILEUS_TRUSTED_PROXIES: 172.30.0.0/24
      PILEUS_DEFAULT_LANGUAGE: fr
      PILEUS_TIME_ZONE: Europe/Paris
    secrets: [pileus_key, pileus_smtp]
    networks: [portail]
    volumes:
      - pileus:/data
    labels:
      traefik.enable: true
      traefik.http.routers.pileus.rule: Host(`auth.example.com`)
      traefik.http.routers.pileus.entryPoints: websecure
      traefik.http.middlewares.pileus.forwardAuth.address: http://pileus:8000/forward-auth
      traefik.http.middlewares.pileus.forwardAuth.authResponseHeadersRegex: (?i)^remote[-_]

networks:
  # Traefik et Pileus seulement : Pileus croit ce que ce réseau lui dit.
  portail:
    ipam:
      config: [{subnet: 172.30.0.0/24}]

secrets:
  pileus_key:
    file: ./secrets/pileus_key
  pileus_smtp:
    file: ./secrets/pileus_smtp

volumes:
  certificates:
  pileus:
```

## 3. Démarrer

```sh
docker compose up --detach --wait
```

Si Pileus ne démarre pas, `docker compose logs pileus` dit quel réglage corriger.

## 4. Créer votre compte

```sh
docker compose exec pileus pileus admin recover camille --email camille@example.com
```

Ouvrez le lien affiché, choisissez votre mot de passe et connectez-vous. Dans « Sécurité », **ajoutez une clé d'accès**
(passkey) : l'administration demande deux facteurs. Gardez les codes de secours en lieu sûr.

![La page « Sécurité », avec clés d'accès, mot de passe, application et codes de secours](images/security-fr.png)

## 5. Ouvrir le tableau de bord

`https://traefik.example.com` répond pour l'instant « No application of Pileus has this domain. » : tout est fermé tant
que rien n'est déclaré. Dans le menu du portail, sous « Administration » :

1. **Groupes**, « Créer un groupe » : `admins`.
2. **Utilisateurs**, votre fiche, « Modifier le compte » : cochez ce groupe.
3. **Applications**, « Ajouter une application » : le nom `Traefik`, le domaine `traefik.example.com`, et le niveau
   « Renforcé » pour le groupe `admins`.

Rechargez `https://traefik.example.com` : le tableau de bord s'ouvre pour vous, et pour personne d'autre.

## Ensuite

- [Inviter quelqu'un et donner accès à une application](acces.md)
- [Protéger une autre application](traefik.md)
- [Sauvegarder et mettre à jour](exploitation.md)
- [Ce que Pileus protège, et ce qu'il ne protège pas](securite.md)
