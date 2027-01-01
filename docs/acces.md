# Comptes, groupes et applications

L'administration est à l'adresse `/administration/` du portail. Seuls les administrateurs y entrent, avec une
session ouverte à deux facteurs et une preuve d'identité (mot de passe, code ou passkey) de moins de dix minutes. Un
formulaire resté ouvert plus longtemps est à remplir de nouveau.

Elle a six pages, dans le menu : « Utilisateurs », « Invitations », « Groupes », « Applications », « Connexions » et
« Statistiques ». Chaque fiche garde l'historique de ce que les administrateurs y ont changé.

Les listes se trient par leurs colonnes. À partir de dix lignes, elles ont une recherche et des filtres : dans
« Utilisateurs », on trouve ainsi les comptes désactivés, ceux que personne n'utilise depuis 90 jours ou ceux à qui il manque
un second facteur pour ouvrir une application. Tout est dans l'adresse de la page, qui se garde ou se partage.

Des chiffres résument chaque page. En couleur, ils ouvrent la liste de ce qu'ils comptent ; en rouge, ils demandent une
action : une invitation expirée, une personne sans groupe, une application que personne ne peut ouvrir. Dans
« Connexions », ils suivent la période, comme le graphique des connexions et des refus par jour, et laissent la place à la
liste dès qu'elle est filtrée.

La liste des applications dit combien de personnes, parmi celles qui le peuvent encore, ont ouvert chacune en 30 jours, et quand elle a servi pour la dernière fois.
**Ce compte part de zéro** à l'installation de la version qui l'apporte : pendant les premières semaines, « aucune en
90 jours » ne veut pas dire que l'application est inutilisée.

## Inviter quelqu'un

Dans « Invitations » ou « Utilisateurs », « Inviter quelqu'un » : une adresse mail, la langue de la personne et ses groupes.
Elle reçoit un mail dans cette langue, choisit son identifiant, puis une passkey ou un mot de passe. L'administrateur ne
connaît donc jamais son mot de passe.

<img src="images/invitation-phone-fr.png" width="260" alt="La page d'une invitation, où choisir son identifiant">

- **Sans adresse mail**, aucun mail ne part : c'est à vous de transmettre le lien, affiché sur la page de l'invitation.
  Ce lien suffit pour créer le compte, il ne faut donc le donner qu'à la bonne personne. Sans adresse, elle ne pourra pas
  utiliser « Mot de passe oublié ? ».
- **Le lien vaut sept jours et ne sert qu'une fois.** Tant que la personne n'a choisi ni passkey ni mot de passe, elle
  peut le rouvrir pour terminer.
- **Pour prolonger une invitation**, même expirée, « Renouveler l'invitation » : le même lien vaut de nouveau sept jours. Dans
  la liste, on peut en cocher plusieurs.
- **Pour annuler ou recommencer une invitation**, « Annuler l'invitation » sur sa page : son lien ne marche plus.
  Si la personne avait choisi un identifiant sans aller plus loin, son compte disparaît aussi et l'identifiant redevient
  libre.
- **Le lien ne mène qu'à la création du compte** : aucune application ne s'ouvre avant le choix d'une passkey ou d'un mot
  de passe.

Un compte peut aussi être créé directement, avec « Créer un compte » dans « Utilisateurs » : la personne choisit alors
son mot de passe avec « Mot de passe oublié ? », ce qui demande une adresse mail.

## Donner accès à une application

1. **Créer un groupe**, par exemple `famille` : des minuscules, des chiffres et des tirets, car les applications
   reçoivent ce nom.
2. **Y placer les personnes** : sur la fiche du groupe, « Ajouter des utilisateurs », puis cocher celles qu'il faut.
3. **Ajouter l'application** : son nom, son domaine (`films.example.com`) et, pour chaque groupe, « Aucun accès » ou le
   niveau demandé. Le domaine est facultatif : une application qui ne passe pas par Traefik n'en a pas besoin.

| Niveau | Ce qu'il faut |
|---|---|
| Simple | Un mot de passe suffit |
| Renforcé | Deux facteurs : une passkey, ou un mot de passe suivi d'une passkey, d'un code d'application ou d'un code de secours |

- **Sans groupe admis, personne n'entre**, pas même un administrateur.
- **Le niveau le plus strict l'emporte** pour qui appartient à plusieurs groupes admis.
- **Tant qu'un compte n'a qu'un mot de passe, qui le connaît peut ajouter le second facteur** et entrer partout où ce
  compte est admis. Un mail prévient alors la personne, si son compte a une adresse. Mieux vaut choisir une passkey dès l'invitation.

Tout se change des deux côtés. La fiche d'un groupe ajoute et retire des personnes, et « Choisir les applications » y règle
le niveau de chacune ; la fiche d'une personne change ses groupes, et celle d'une application les groupes qu'elle admet.
Avant de retirer quelqu'un d'un groupe, Pileus dit quelles applications se ferment pour cette personne.
Pour plusieurs personnes à la fois, les cocher dans « Utilisateurs », puis « Changer les groupes ».

La fiche d'une personne dit quelles applications elle peut ouvrir et grâce à quels groupes. Celle d'une application dit
qui peut l'ouvrir.

L'accueil du portail montre à chacun les applications qu'il peut ouvrir :

![L'accueil d'Alice, avec six applications](images/applications-fr.png)

« Changer le logo », sur la fiche de l'application, remplace son initiale par une image : SVG, PNG ou WebP, carrée de
préférence, de 100 ko au plus. Elle est gardée dans la base, donc dans les sauvegardes, et posée sur un fond blanc : un logo
blanc sur fond transparent ne s'y verrait pas.

Il reste à relier l'application : la [brancher sur Traefik](traefik.md), sans quoi elle n'est pas protégée, ou la
[connecter par OpenID Connect](openid.md). Tant qu'elle n'a ni domaine ni OpenID Connect, sa fiche le rappelle et l'accueil
ne la montre pas.

## Ouvrir un chemin sans connexion

Une page de statut ou un webhook doit parfois répondre à tout le monde. Écrire son chemin dans « Chemins ouverts »,
un par ligne : `/status` ouvre `/status` et tout ce qui est en dessous, mais pas `/statuses`. Cela ne concerne que les
applications derrière Traefik.

Une adresse ambiguë (`/status/../admin`, ou la même chose encodée) reste fermée. La liste des applications montre
les chemins ouverts de chacune.

## Désactiver un compte

« Désactiver le compte », sur la fiche de la personne ou au bout de sa ligne dans « Utilisateurs », met aussitôt fin à ses
sessions, sans perdre ses réglages : le compte peut être réactivé. Pour en désactiver plusieurs, les cocher dans la liste.

Supprimer un compte est définitif, et **son identifiant ne pourra plus servir** : une application donnerait sinon les données de l'ancienne
personne à la nouvelle.

Un administrateur ne peut ni désactiver, ni rétrograder, ni supprimer son propre compte : il en reste donc toujours un.

## Surveiller les connexions

« Connexions » montre les connexions et les refus de tout le monde, gardés 90 jours. En haut, « À vérifier » relève ce qui
sort de l'ordinaire sur la période choisie :

| Signal | Ce qui s'est passé |
|---|---|
| Après des refus | Une connexion après dix mots de passe refusés le même jour : il a pu être deviné |
| Codes faux | Le bon mot de passe, puis trois codes faux dans la journée. La personne reçoit aussi un mail |
| Nombreux essais | Dix comptes visés dans la journée, ou cent essais sur des identifiants inconnus |
| En rafale | Dix connexions d'un même compte en une heure |
| Trop loin | Deux connexions depuis deux pays, plus vite qu'un avion |
| Nouveau pays | Une connexion depuis un pays jamais vu en 90 jours, après cinq connexions situées au moins |

Les deux derniers demandent une [base de lieux](exploitation.md#situer-les-connexions). **Rien n'est bloqué** : une erreur,
un voyage ou un VPN donnent les mêmes signes. Demander d'abord à la personne et, si ce n'était pas elle, désactiver le compte.

## Suivre l'usage

« Statistiques » réunit sur une page, pour les 30 derniers jours ou une autre période, 90 jours au plus :

- les connexions et les refus de chaque jour, et les moyens utilisés. Un jour ouvre la liste de ses connexions ;
- le nombre de personnes qui ont ouvert une application chaque jour, et les applications les plus utilisées. Seules
  comptent les personnes qui peuvent encore les ouvrir, comme dans la liste des applications ;
- les comptes, tels qu'ils sont aujourd'hui : leur second facteur, et ceux que personne n'utilise depuis 90 jours. Un compte
  désactivé n'y est pas.

## Dépanner quelqu'un

| Il ou elle a perdu | Que faire |
|---|---|
| Son mot de passe | « Mot de passe oublié ? » sur la page de connexion |
| Son téléphone ou sa passkey | Un de ses codes de secours |
| Tout | Sur sa fiche, « Autres actions » puis « Retirer les clés d'accès et les codes ». Ses appareils sont déconnectés et un mail la prévient. |

S'assurer d'abord que la demande vient bien de la personne, par exemple de vive voix : ensuite, son mot de passe
ou sa boîte mail suffisent pour entrer.

Un administrateur qui a tout perdu se dépanne [depuis le serveur](exploitation.md#créer-le-premier-administrateur).
