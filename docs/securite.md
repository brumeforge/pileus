# Modèle de sécurité

> Pileus n'a pas été audité par une personne extérieure. Pour protéger ce qui compte vraiment, un projet plus éprouvé
> reste un meilleur choix.

## Ce que Pileus suppose

- **Le serveur est sûr.** Qui y est administrateur, ou contrôle Docker, contrôle Pileus.
- **Traefik est le seul chemin vers les applications qu'il protège**, et le seul voisin de Pileus sur son réseau.
- **La clé `PILEUS_SECRET_KEY` reste secrète.** Avec elle et la base, on peut lire les secrets des applications de codes,
  fabriquer des liens d'invitation et de mot de passe, et signer au nom du portail pour les applications connectées par
  OpenID Connect.
- **La boîte mail de chacun est sûre.** Qui la lit peut choisir un nouveau mot de passe. Le second
  facteur l'arrête, si le compte en a un.

## Ce qui est protégé

| Si quelqu'un… | Alors |
|---|---|
| essaie beaucoup de mots de passe | Il est arrêté par des [limites](decisions.md#les-limites-dessais). La personne garde les siennes dans un navigateur qu'elle a déjà utilisé ; depuis un nouveau, ces essais peuvent la bloquer un temps. Une passkey passe toujours. |
| cherche quels comptes existent | À la connexion et à « Mot de passe oublié ? », les réponses et leur durée sont les mêmes, que le compte existe ou non. Une personne invitée, elle, voit si un identifiant est déjà pris. |
| imite la page de connexion | Une passkey ne marche que sur le vrai domaine. Un mot de passe ou un code, eux, peuvent être donnés à une fausse page. |
| prend le contrôle d'une application | Il n'a que les cookies de cette application, [inutilisables ailleurs](decisions.md#un-cookie-par-application-sans-rien-garder). Il peut agir dans cette application au nom de ses visiteurs. Il peut aussi leur faire envoyer des requêtes aux applications des sous-domaines voisins : Pileus ne les arrête pas, c'est à chaque application de se protéger de ces requêtes (CSRF). |
| envoie un faux lien de connexion à une application | OpenID Connect ne renvoie qu'aux adresses déclarées, à l'identique. Pour toute autre, la personne reste sur le portail et rien n'est envoyé. |
| intercepte un code de connexion OpenID Connect | Il ne sert qu'une fois, pendant une minute, et pas sans la preuve (PKCE) que seule l'application possède. Une application qui a une [dérogation](openid.md#une-application-sans-pkce) n'a pas cette protection. |
| vole la base ou une sauvegarde | Les mots de passe sont hachés en Argon2id. Les secrets et les jetons des applications le sont aussi, en plus simple : ils sont longs et tirés au hasard. Les secrets des codes, les codes de secours et la clé de signature sont chiffrés avec une clé qui n'y est pas. **Les sessions ouvertes, elles, y sont lisibles** : après un vol, déconnectez tout le monde. |
| vole un ordinateur ou un téléphone déverrouillé | **Il ouvre les applications tant que la session n'est pas fermée.** Changer la sécurité du compte demande, elle, une preuve d'identité récente. La personne peut déconnecter cet appareil depuis un autre. |
| connaît le mot de passe d'un compte sans second facteur | **Il entre**, et peut ajouter son propre second facteur. La personne reçoit un mail, si son compte a une adresse. Les applications sensibles méritent le niveau « Renforcé », et chaque compte une passkey. |

Chacun voit ses connexions des 90 derniers jours : date, appareil, moyen utilisé et adresse IP. Les plus anciennes sont
effacées à la première connexion de quelqu'un. Les refus sont comptés par jour et par compte, sans ce qui a été tapé :
seuls les administrateurs les voient.

Pileus garde aussi, pendant 90 jours, quelles applications chacun a ouvertes chaque jour : une ligne par personne, par
application et par jour, sans l'heure, ni l'adresse, ni les pages vues. L'administration n'en montre que des nombres.

Quand le compte a une adresse, Pileus prévient par mail d'une connexion depuis un nouvel appareil, de trois codes faux après
le bon mot de passe et d'un changement de mot de passe ou de second facteur. La commande `pileus admin recover` et les changements faits sur la fiche d'un compte
(adresse, groupes, droit d'administration) n'envoient rien.

## Quand Pileus est arrêté

Les applications protégées par Traefik sont fermées, jamais ouvertes. Celles d'OpenID Connect gardent les sessions déjà
ouvertes, mais plus personne ne s'y connecte. Gardez un moyen d'entrer sans Pileus dans ce qui sert à le
réparer : l'accès au serveur, et un compte local pour chaque application importante.

## Signaler une faille

Voir [SECURITY.md](../SECURITY.md).
