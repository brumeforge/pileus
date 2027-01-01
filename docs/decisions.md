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

## Python plutôt que Go

*28 décembre 2026.* **Pourquoi.** Un logiciel de sécurité doit être relu et maintenu pendant des années : le
langage que l'auteur pratique déjà l'emporte sur des ressources économisées. Django apporte aussi des
protections éprouvées (CSRF, sessions, échappement) et `django-allauth` couvre déjà passkeys, TOTP, codes de
secours, sessions et OpenID Connect.

Mesuré avec des prototypes jetables faisant le même travail : contrôle d'une session dans SQLite et connexion
avec Argon2id (64 Mio, deux calculs à la fois), bibliothèques d'authentification chargées. Conteneurs limités
à 0,5 cœur, sur un Ryzen 9 7940HS.

| Mesure | Go | Python (Django et allauth, 1 processus) |
|---|---|---|
| Image | 20 Mo | 217 Mo |
| Démarrage | 0,03 s | 0,8 s |
| Mémoire au repos | 5 Mo | 66 Mo |
| Mémoire après charge | 13 Mo | 71 Mo |
| Pic, avec 6 connexions simultanées | 266 Mo | 212 Mo |
| Processeur par contrôle de requête | 0,04 ms | 0,29 ms |
| Contrôles par seconde, 20 à la fois | 20 000 | 800 |

Une application complète consommera plus que ces prototypes. Le pic vient surtout d'Argon2id, pas du langage.

**Prix.** Une soixantaine de mégaoctets de plus au repos, une image dix fois plus grosse, et un système et des
dépendances à garder à jour, là où Go tiendrait en un seul fichier. Les cibles de légèreté des
spécifications ont été relevées en conséquence. Presque toute la connexion repose sur `django-allauth` :
suivre ses versions de sécurité est indispensable.

## Une passkey vaut deux facteurs

*28 décembre 2026.* **Pourquoi.** Avec vérification de la personne, une passkey prouve la possession de
l'appareil et l'empreinte, le visage ou le code qui le déverrouille. Redemander un mot de passe pousserait à garder la
méthode la plus faible.

**Prix.** Une passkey synchronisée vaut ce que vaut le compte Google, Apple ou Bitwarden qui la garde. Sans
vérification de la personne, elle ne compte que comme second facteur.

## LDAP après la 1.0

*28 décembre 2026.* **Pourquoi.** LDAP ne sait pas demander un second facteur et ajoute un service à protéger.
Toutes les applications visées ont une autre liaison.

**Prix.** Jellyfin dépend d'un greffon OpenID Connect communautaire, dont le dépôt d'origine est archivé. Si
aucun successeur ne tient, cette décision est à revoir.

## Les limites d'essais

*28 décembre 2026.* **Pourquoi.** Une limite par compte seul protège bien des essais en masse, mais offre une
arme : qui connaît un identifiant peut se tromper à la place de la personne et la garder dehors sans fin. Les
limites visent donc d'abord celui qui essaie.

| Limite | Valeur |
|---|---|
| Échecs depuis une adresse, tous comptes confondus | 10 par minute |
| Échecs sur un compte depuis une même adresse | 5 en 5 minutes |
| Essais sur un compte, depuis partout sauf ses navigateurs connus | 100 par heure |
| Essais sur un compte, depuis ses navigateurs connus | 100 par heure |
| Codes faux, application et secours réunis, sur un compte | 5 en 5 minutes |

Choisir un nouveau mot de passe remet ces limites à zéro. Une adresse IPv6 compte avec tout son réseau `/64`.

Un navigateur est connu dès que la personne s'y est connectée avec son mot de passe actuel : il garde un an un
cookie que seul Pileus peut fabriquer. Des essais venus d'ailleurs ne le bloquent donc pas. C'est aussi ce qui évite un
mail « nouvelle connexion » à chaque passage. Déconnecter un appareil le rend inconnu : s'il revient, la personne
le saura.

Un code n'a que six chiffres : sa limite vaut pour le compte entier, d'où que viennent les essais. Qui connaît
le mot de passe peut donc bloquer les codes de la personne. Une passkey passe toujours, et un nouveau mot de
passe arrête l'attaque.

**Écarté.** Un délai qui s'allonge à chaque échec : il aggrave le blocage de la personne visée.

**Prix.** 100 essais par heure et par compte, 200 en alternant identifiant et adresse mail. Réunir ces deux
compteurs révélerait à qui appartient une adresse. Un mot de passe accepté par Pileus résiste à ce rythme pendant
des dizaines d'années. Trois adresses qui essaient sans relâche suffisent encore à atteindre la limite d'un
compte : restent alors un navigateur connu, un nouveau mot de passe ou une passkey.

## Le groupe le plus strict l'emporte

*28 décembre 2026.* **Pourquoi.** Une application peut demander un niveau différent à chaque groupe. Pour quelqu'un
qui est dans deux groupes, retenir le plus strict évite qu'un groupe de plus affaiblisse une protection sans que
personne ne le remarque.

**Écarté.** L'ordre des règles, comme dans Authelia : il faut lire toute la liste pour savoir laquelle s'applique.

**Prix.** Pour alléger la demande faite à une personne, il faut la retirer du groupe strict.

## L'administration de Django, en attendant

*28 décembre 2026.* **Pourquoi.** Elle couvre comptes, groupes et applications sans écrire d'écran, et garde
l'historique des changements. Pileus remplace sa page de connexion, qui ne connaît ni second facteur ni limite
d'essais.

**Prix.** Elle n'a pas l'apparence du portail et montre le vocabulaire de Django.

**Remplacée** le 31 décembre 2026 par [une administration à Pileus](#une-administration-à-pileus).

## Un cookie par application, sans rien garder

*28 décembre 2026.* **Pourquoi.** Un cookie posé sur tout le domaine parent serait envoyé à chaque application : une
seule, compromise, donnerait accès à toutes les autres. Chaque application a donc le sien, limité à son domaine.

**Comment.** Ce cookie contient le nom de la session du portail, chiffré avec l'algorithme Fernet de la bibliothèque
`cryptography`, et l'application pour laquelle il vaut. À chaque requête, Pileus vérifie que la session est encore
ouverte. Aucun jeton n'est écrit en base, donc rien n'est à nettoyer, et fermer la session ferme tout à la fois.

**Le préfixe `__Host-` ne suffit pas.** Il empêche une application d'écrire les cookies d'une autre, mais pas avec un
espace Unicode devant le nom : le navigateur ne reconnaît plus le préfixe, et Django retire l'espace. Pileus ignore donc
tout cookie dont le nom contient autre chose que des caractères simples.

**Prix.** Le premier passage sur chaque application fait un aller-retour par le portail, sans rien demander. Après un
changement de mot de passe, cet aller-retour a lieu de nouveau.

**Le retour du portail** passe par un ticket, valable 60 secondes et dans le seul navigateur qui l'a demandé : sinon, un
lien piégé connecterait quelqu'un à une application sous le compte d'un autre.

**C'est une page, pas une redirection.** Les formulaires du portail ne peuvent mener qu'au portail
(CSP). Chrome applique cette règle aux redirections qui suivent, et bloquerait donc l'arrivée sur l'application.

## Brume pour toute l'interface

*31 décembre 2026.* **Pourquoi.** Brume est le système de design des applications de brumeforge. Ses composants sont
déjà vérifiés (contrastes, clavier, lecteurs d'écran, téléphone) et marchent sans étape de construction. Pileus n'a
plus de feuille de style à lui, à quelques lignes près.

**Comment.** Le dossier `pileus/static/brume/` est la copie exacte d'une version publiée, avec ses empreintes. Rien
n'est chargé d'un autre site. Dans les tests, `check.py`, livré avec Brume, contrôle chaque page rendue.

**La couleur d'accent** reste réglable. L'outil livré avec Brume en déduit les nuances et vérifie leurs
contrastes. Une couleur trop claire est refusée, avec celle qui conviendrait. Celle par défaut est la couleur du logo.

**Les mails** reprennent ceux de Brume sans leurs images. Elles viendraient d'une adresse publique, et un mail de Pileus ne
charge rien.

**Prix.** La page de connexion pèse un peu moins de 100 Ko à la première visite, police comprise.

## Se déconnecter depuis le menu

*31 décembre 2026.* **Pourquoi.** Brume range la déconnexion dans la page du compte (PAG-04), où personne ne la cherche.

**Comment.** Le nom de la personne ouvre un menu : ses applications, ses paramètres, l'administration si elle y a droit,
et « Se déconnecter ». C'est le composant de menu de Brume, avec quelques lignes de style pour le bouton.

## Repérer une connexion inhabituelle, sans bloquer

*31 décembre 2026.* **Pourquoi.** Chacun doit pouvoir repérer la connexion qui n'est pas la sienne (MOI-6), et
l'administrateur une attaque en cours.

**Comment.** Une ligne par connexion réussie, avec la dernière preuve donnée. Les refus, eux, sont comptés par jour et par
compte : les essais sont gratuits, une ligne pour chacun remplirait la base. Tout est effacé après 90 jours. L'identifiant
tapé n'est jamais gardé, car certains y tapent leur mot de passe. Un compte qui n'existe pas est compté comme les autres :
la durée de la réponse reste la même.

**Des règles simples** plutôt qu'une note : chacune tient en une phrase, et ses seuils sont dans `pileus/accounts/watch.py`.

**Le lieu** vient d'un fichier que l'administrateur dépose, DB-IP City Lite : aucune adresse IP n'est envoyée ailleurs. Il
n'est pas dans l'image, qu'il ferait grossir de 125 Mo et où il vieillirait. GeoLite demande un compte. Pileus montre la
région, jamais la ville, trop souvent fausse.

**Rien n'est bloqué.** Les limites d'essais freinent déjà les attaques. Une règle qui se trompe enfermerait quelqu'un
dehors.

**Un seul mail**, à la personne : trois codes faux dans la journée après son bon mot de passe. Personne d'autre que celui
qui connaît ce mot de passe ne peut le provoquer. Prévenir de chaque mot de passe faux laisserait un inconnu remplir une
boîte.

## Une administration à Pileus

*31 décembre 2026.* **Pourquoi.** Celle de Django parle de tables et d'enregistrements. Ces écrans parlent de personnes,
d'invitations, de groupes et d'applications, et répondent à « qui peut ouvrir quoi, et pourquoi ».

**Comment.** Des vues et des formulaires Django ordinaires, dans `pileus/administration/`. Le contrôle (administrateur,
deux facteurs, preuve récente) est posé sur les adresses, au même endroit pour toutes : une page ne peut pas l'oublier.
L'historique reste dans la table de Django, avec ce qui y était déjà.

**Une page pour chaque action lourde.** Désactiver un compte, retirer ses facteurs ou le supprimer dit d'abord les
conséquences. Une fenêtre par-dessus la page ne survivrait pas à la preuve d'identité, qui peut être redemandée. Pour la
même raison, les comptes choisis dans la liste sont dans l'adresse de cette page.

**Des listes triées et filtrées en Python**, dans `pileus/administration/lists.py`, et non par la base : SQLite ne sait
pas ignorer les accents, et une installation compte quelques centaines de comptes au plus.

**Prix.** Une seule action porte sur plusieurs comptes : les désactiver, ou les réactiver. Supprimer un administrateur
efface toujours ce qu'il a écrit dans l'historique, et la page le dit : le vrai journal d'audit (ADM-3)
reste à faire. Si deux administrateurs modifient la même fiche en même temps, le dernier enregistrement l'emporte.

## Le logo d'une application, déposé à la main

*31 décembre 2026.* **Pourquoi.** Derrière le portail, une application ne dit rien d'elle-même. OpenID Connect prévoit un
`logo_uri`, mais seulement quand l'application s'enregistre seule, ce que peu d'applications auto-hébergées font. Un
administrateur dépose donc l'image. Le `logo_uri` viendra avec OpenID Connect (OIDC-9), dans la même table.

**Comment.** L'image est dans la base, à part de l'application que chaque requête relit. Son type vient de son contenu, et
non de son nom. Un SVG peut contenir un script : il est affiché comme image, où rien ne s'exécute, et servi avec une
politique qui le bloque aussi quand on l'ouvre seul. Seules les personnes admises dans l'application voient son logo.

**Écarté.** Donner l'adresse d'une image, ou chercher l'icône du site. Lue par les navigateurs, elle dirait chaque visite du
portail à un tiers. Lue par Pileus, il faut d'abord borner ce qu'il a le droit d'atteindre : cela viendra avec OIDC-9.

## Le thème appartient à l'appareil

*31 décembre 2026.* **Pourquoi.** On veut un écran sombre le soir sur son téléphone, pas forcément au bureau. Le choix
est gardé par le navigateur : il vaut aussi sur la page de connexion, où l'on ne sait pas encore qui arrive.

**Écarté.** Le thème dans le compte, comme avant : il ne s'appliquait qu'une fois connecté.

**Prix.** Le choix est à refaire sur chaque appareil, et demande JavaScript. Sans lui, c'est le thème du système.

## Un nouveau mot de passe se saisit une fois

*31 décembre 2026.* **Pourquoi.** Le bouton « Afficher » dit mieux qu'une seconde saisie ce qui a été tapé, et les
gestionnaires de mots de passe n'ont qu'un champ à remplir. En cas d'erreur, « Mot de passe oublié ? » suffit.

**Prix.** Sans adresse mail, une faute de frappe non relue demande l'aide d'un administrateur. Sans JavaScript, il n'y a pas
de bouton « Afficher » : la saisie ne peut pas être relue.

## OpenID Connect : le protocole à allauth, les règles à Pileus

*1er janvier 2027.* **Pourquoi.** `allauth.idp.oidc` est sur la même brique que la connexion, donc avec les mêmes comptes et
les mêmes sessions. Il est plus accueillant que nos exigences : il ne demande PKCE qu'aux clients publics, tolère des paramètres
en plus dans l'adresse de retour et un autre port sur `localhost`, et annonce des flux que nous ne voulons pas.

**Comment.** Deux vues passent avant les siennes, pour l'autorisation et pour les jetons. Elles vérifient ce qui vient de
nous, puis lui rendent la requête, qu'il contrôle à son tour. L'adaptateur fait le reste. Rien de son code n'est copié. Des déclencheurs dans la base
refusent tout autre flux et tout joker, même écrits sans passer par Pileus.

**L'accès est vérifié à chaque usage d'un jeton**, et non seulement à la connexion : sinon, retirer quelqu'un d'un groupe
n'aurait d'effet qu'à l'expiration de ses jetons, des semaines plus tard.

**Le secret d'un client n'est pas haché en Argon2id.** Ce hachage lent protège un mot de passe qu'on peut deviner. Ce secret
a 64 caractères tirés au hasard, et n'importe qui peut en envoyer de faux : 64 Mo par essai suffiraient à bloquer le portail.

**Pas de page de consentement.** L'administrateur a déclaré l'application et choisi qui l'ouvre : poser la question à
chacun n'apprendrait rien à personne.

**La nouvelle clé de signature attend une heure.** Les applications gardent la liste des clés pendant ce temps : signer
aussitôt leur ferait refuser des connexions.

**Écarté.** `http://` sur le réseau local : le code de connexion y passerait en clair. Une application qui n'a pas HTTPS
passe par Traefik. L'enregistrement libre des clients : une application se déclare à la main.

**Prix.** Une application garde sa propre session : Pileus ne la ferme pas encore (OIDC-7). Les applications qui tournent
seulement dans un navigateur, sans serveur, ne peuvent pas appeler Pileus depuis un autre domaine. `max_age` n'est pas
pris en compte.
