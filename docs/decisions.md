# Décisions

Les choix qui façonnent Pileus, avec leurs raisons et ce qu'ils coûtent. Quand un choix change, garder
l'ancienne entrée et indiquer ce qui la remplace.

## Construire Pileus plutôt qu'adopter un SSO existant

*28 décembre 2026.* **Pourquoi.** Aucun projet étudié ne réunit tout ce qui est voulu : administration dans
une interface, portail devant Traefik, OpenID Connect, passkeys, TOTP, lien magique et codes de secours,
dans un seul conteneur léger, avec une interface et des mails soignés.

| Projet | Points forts | Ce qui manque ici |
|---|---|---|
| Authelia 4.39 | Très éprouvé, léger, certifié OpenID | Pas d'interface d'administration (prévue pour la 4.40, en conception), comptes dans un fichier ou un annuaire LDAP, apparence et mails peu réglables |
| Rauthy 0.38 | Le plus proche : administration, forward-auth, OpenID Connect, clés d'API, environ 40 Mo, audité | Pas de TOTP avec une application dédiée |
| VoidAuth 1.19 | Administration, invitations, forward-auth, OpenID Connect, LDAP | Codes de secours et journal d'audit encore à l'état de demandes, licence AGPL |
| Pocket ID 3.5 | Simple, passkeys | Passkeys seulement, pas de forward-auth intégré |
| Authentik | Très complet | Trop lourd pour quelques comptes |

Pileus veut aussi aller plus loin sur un point de sécurité : [un cookie par
application](specifications.md#8-sécurité).

**Prix.** Un SSO neuf est moins éprouvé que ces projets, et toute faille ouvre toutes les applications. D'où
des bibliothèques reconnues, la suite de conformité OpenID, une relecture extérieure avant la 1.0, et une
période côte à côte avec Authelia. Si Rauthy ajoutait le TOTP, l'écart se réduirait beaucoup : à
réexaminer avant la 0.2.

## Le nom

*28 décembre 2026.* **Pourquoi.** Les projets Brumeforge portent des noms de nuages. Le *pileus* coiffe un
cumulus, comme le portail coiffe les applications. Le nom était libre sur PyPI et npm.

**Écarté.** `velum` (le voile) et `arcus` (l'arche), déjà pris par d'autres logiciels.

## Langage : Go proposé, à confirmer

*28 décembre 2026.* Mesuré avec deux prototypes jetables faisant le même travail : contrôle d'une session
dans SQLite et connexion avec Argon2id (64 Mio, deux calculs à la fois), bibliothèques OpenID Connect et
passkeys chargées. Conteneurs limités à 0,5 cœur, sur un Ryzen 9 7940HS.

| Mesure | Go | Python (Django, Gunicorn, 1 processus) |
|---|---|---|
| Image | 20 Mo | 213 Mo |
| Démarrage | 0,03 s | 1 s |
| Mémoire au repos | 5 Mo | 68 Mo |
| Mémoire après charge | 13 Mo | 70 Mo |
| Pic, avec 6 connexions simultanées | 266 Mo | 211 Mo |
| Processeur par contrôle de requête | 0,04 ms | 0,26 ms |
| Contrôles par seconde, 20 à la fois | 20 000 | 950 |

- **La mémoire au repos favorise nettement Go.** Une application complète consommera plus que ces prototypes.
- **Le pic vient d'Argon2id, pas du langage.** Go dépasse ici la cible de 256 Mo : la mémoire des calculs
  devra être réutilisée ou mieux bornée.
- **Les deux suffisent en vitesse** pour une maison : la latence ne décide pas.

**Pour Go :** l'objectif de moins de 50 Mo au repos, un binaire sans système autour, donc moins de surface
d'attaque et de dépendances à suivre. **Pour Python :** un langage déjà pratiqué par l'auteur.
