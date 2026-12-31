# Footer

Say who runs the site, and lead to help and legal pages from anywhere.

- **Use it** once per page, right after the content of a [page layout](page.md), and on every page of the site.
- **Use something else** for the screens of the application ([menu](nav.md)), or for what a person must read before acting (a [message](message.md), or a text near the field): few people scroll this far.
- **Do not use it** in an [error page](error-page.md), which takes the whole screen.

## Example

Under an application, one line: the name and the version, then the links.

```html
<footer class="page-footer">
  <div>
    <p>Harbor <a href="#example">4.12.0</a></p>
    <ul>
      <li><a href="#example">Help</a></li>
      <li><a href="#example">Service status</a></li>
      <li><a href="#example">Privacy</a></li>
      <li><a href="#example">Legal notice</a></li>
    </ul>
  </div>
</footer>
```

## More examples

In other files. Open one only if you need what it shows:

- [Variants and states](footer-variants.md#variants-and-states): Public site; Current page; Ongoing incident
- [In a page](page-footer.md#in-a-page)

## Contract

| Element, class or attribute | Role |
|---|---|
| `<footer class="page-footer">` | Required. Direct child of `<body>`, right after `<main>` and never inside it: a screen reader then announces it as the footer of the site. |
| `<nav aria-label="Footer">` | Optional, first child. The groups of links. |
| `<div>` in the `<nav>` | A group: a title `<p id>`, then its list, tied to it by `aria-labelledby`. |
| `<div>`, last child | Required. The bottom line: a `<p>`, then a list `<ul>`, then the theme switch if it is here. |
| `<p>` of the line | Required. Who publishes the site. The logo is optional, with an empty `alt`. |
| `<a>` | Without a class. Gray, underlined on hover. |
| `<button class="btn btn-link">` | For what opens a dialog, such as the cookies. It looks like the links beside it. |
| `aria-current` | `page` on the link of the current page, `true` on the current language. |
| `lang` and `hreflang` | Required on the link of another language: the first gets it pronounced well, the second gives the language of the page. |
| `theme` | Optional. The [theme switch](theme.md), on pages without an account. |

## Rules

| Rule | | Check |
|---|---|---|
| **PIE-01** | The same footer on every page, with the links in the same order. | review |
| **PIE-02** | It follows the content, or stays at the bottom of the screen if the page is short. It never floats over it. | test |
| **PIE-03** | Nothing essential is only here: no main action, no instruction. | review |
| **PIE-04** | The normal state stays silent: no "All systems operational". A badge signals the incident. | review |
| **PIE-05** | A language is written in that language, "Deutsch" and not "German", without a flag: a flag stands for a country. | review |
| **PIE-06** | Links to a social network or to the source code are written in full, in a group. No row of icons. | review |
| **PIE-07** | Four groups at most, of five links at most. Beyond that, one link to a page that sorts them. | `check.py`, review |

## What French law asks for

A reminder as of December 29, 2026, not legal advice.

- **Accessibility.** An organization subject to the RGAA, the French accessibility standard, shows on its home page <q lang="fr">Accessibilité : totalement conforme</q>, <q lang="fr">partiellement conforme</q> or <q lang="fr">non conforme</q> (fully, partially or not compliant), and no other wording. Without a valid audit, it is "not compliant". Its accessibility page can be reached from every page. See [the required notices](https://accessibilite.numerique.gouv.fr/obligations/mentions-et-pages-obligatoires/), in French.
- **Cookies.** If the site asks for consent, the way to withdraw it is visible on every page. See [the questions and answers of the CNIL](https://www.cnil.fr/fr/cookies-et-autres-traceurs/regles/cookies/faq), the French data protection authority, in French. Without a cookie that needs consent, no button.
- **Online sales.** Since June 19, 2026, withdrawing from a purchase goes through a feature that is easy to find. Do not put it only here: place it near the order too.

## Keyboard and screen readers

The footer is a landmark: a screen reader goes straight to it. Each list announces its title and its number of links.

On a phone, it is hidden while the menu is open, like the content: the focus does not go behind.

## Without JavaScript, with htmx

Everything works without a script, except the theme switch, which then stays hidden. The footer does not change from one screen to the next: no fragment has to send it again.
