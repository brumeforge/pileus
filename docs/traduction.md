# Traduire Pileus

Les textes du code sont en anglais. Chaque autre langue est un seul fichier :
`pileus/locale/<langue>/LC_MESSAGES/django.po`. Une langue apparaît dans l'interface dès que son fichier existe.

## Ajouter ou compléter une langue

Il faut `gettext` et [uv](https://docs.astral.sh/uv/).

```sh
cd pileus
mkdir -p locale/de/LC_MESSAGES
uv run django-admin makemessages -l de -e py,html,txt --add-location=file --no-wrap
```

Remplir ensuite les `msgstr` avec un éditeur comme [Poedit](https://poedit.net). Un texte laissé vide s'affiche
en anglais.

## Conseils

- S'adresser à des proches, pas à des techniciens : phrases courtes, mots de tous les jours.
- Dire ce qui s'est passé et quoi faire.
- Garder les `%(nom)s` tels quels, et les pluriels de la langue.
- En français : apostrophe `’`, et espace insécable avant `? : !` et dans les guillemets.

L'intégration continue refuse un texte absent du fichier français.
