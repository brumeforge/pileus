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

## Variants and states

**Public site.** Groups of links above the same line, in columns: up to four in a page, two on a phone. The languages are a group like the others.

```html
<footer class="page-footer">
  <nav aria-label="Footer">
    <div>
      <p id="footer-product">Product</p>
      <ul aria-labelledby="footer-product">
        <li><a href="#example">Features</a></li>
        <li><a href="#example">Pricing</a></li>
        <li><a href="#example">What’s new</a></li>
      </ul>
    </div>
    <div>
      <p id="footer-help">Help</p>
      <ul aria-labelledby="footer-help">
        <li><a href="#example">Documentation</a></li>
        <li><a href="#example">Ask a question</a></li>
        <li><a href="#example">Report a vulnerability</a></li>
      </ul>
    </div>
    <div>
      <p id="footer-languages">Languages</p>
      <ul aria-labelledby="footer-languages">
        <li><a href="#example" aria-current="true">English</a></li>
        <li><a href="#example" lang="fr" hreflang="fr">Français</a></li>
        <li><a href="#example" lang="de" hreflang="de">Deutsch</a></li>
      </ul>
    </div>
  </nav>
  <div>
    <p><img src="/static/logo.svg" width="20" height="20" alt="">© 2026 Harbor Association</p>
    <ul>
      <li><a href="#example">Legal notice</a></li>
      <li><a href="#example">Privacy</a></li>
      <li><a href="#example">Accessibility: partially compliant</a></li>
    </ul>
  </div>
</footer>
```

**Current page.** On a page that the footer leads to, its link stands out.

```html
<footer class="page-footer">
  <div>
    <p>Harbor <a href="#example">4.12.0</a></p>
    <ul>
      <li><a href="#example">Help</a></li>
      <li><a href="#example" aria-current="page">Privacy</a></li>
      <li><a href="#example">Legal notice</a></li>
    </ul>
  </div>
</footer>
```

**Ongoing incident.** A [badge](badge.md) follows the link for as long as the incident lasts. When all is well, the link stands alone.

```html
<footer class="page-footer">
  <div>
    <p>Harbor <a href="#example">4.12.0</a></p>
    <ul>
      <li><a href="#example">Help</a></li>
      <li><a href="#example">Service status <span class="badge badge-warning">Incident</span></a></li>
      <li><a href="#example">Legal notice</a></li>
    </ul>
  </div>
</footer>
```

## In a page

A complete public page, with the cookies and the [theme switch](theme.md). When it is short, the footer stays at the bottom of the screen. "Manage cookies" opens a [dialog](dialog.md), so it is a button.

```html
<body class="page-top">
  <a class="skip-link" href="#content">Skip to content</a>
  <header class="page-header">
    <a class="brand" href="#home"><img src="/static/logo.svg" width="26" height="26" alt="">Harbor</a>
    <button class="btn" type="button" popovertarget="menu">
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#menu-2"/></svg>
      Menu
    </button>
    <div class="page-menu" id="menu" popover>
      <nav class="nav" aria-label="Main">
        <ul>
          <li><a href="#tools">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#apps"/></svg>
            Tools
          </a></li>
          <li><a href="#questions" aria-current="page">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#info-circle"/></svg>
            Questions
          </a></li>
        </ul>
      </nav>
      <a class="account" href="#sign-in">
        <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#login-2"/></svg>
        Sign in
      </a>
    </div>
  </header>
  <main id="content">
    <h1>Questions</h1>
    <p>A tool can be kept for fourteen days. <a href="#extend">Extending a loan</a> is possible if nobody is waiting for it.</p>
  </main>
  <footer class="page-footer">
    <nav aria-label="Footer">
      <div>
        <p id="footer-help">Help</p>
        <ul aria-labelledby="footer-help">
          <li><a href="#documentation">Documentation</a></li>
          <li><a href="#contact">Ask a question</a></li>
          <li><a href="#status">Service status</a></li>
        </ul>
      </div>
      <div>
        <p id="footer-project">The project</p>
        <ul aria-labelledby="footer-project">
          <li><a href="#about">About us</a></li>
          <li><a href="#source">Source code</a></li>
          <li><a href="#contribute">Contribute</a></li>
        </ul>
      </div>
    </nav>
    <div>
      <p><img src="/static/logo.svg" width="20" height="20" alt="">© 2026 Harbor Association</p>
      <ul>
        <li><a href="#legal">Legal notice</a></li>
        <li><a href="#privacy">Privacy</a></li>
        <li><button class="btn btn-link" type="button" command="show-modal" commandfor="cookies">Manage cookies</button></li>
        <li><a href="#accessibility">Accessibility: partially compliant</a></li>
      </ul>
      <div class="theme" data-theme-switch hidden>
        <button class="btn btn-quiet" type="button" popovertarget="theme">
          <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#device-desktop"/></svg>
          <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#sun"/></svg>
          <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#moon"/></svg>
          <span>Theme</span>
        </button>
        <div id="theme" popover>
          <fieldset>
            <legend class="visually-hidden">Theme</legend>
            <label><input type="radio" name="theme" value="auto"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#device-desktop"/></svg><span>Auto<small>Follows your device</small></span></label>
            <label><input type="radio" name="theme" value="light"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#sun"/></svg>Light</label>
            <label><input type="radio" name="theme" value="dark"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#moon"/></svg>Dark</label>
          </fieldset>
        </div>
      </div>
    </div>
  </footer>
  <dialog class="dialog" id="cookies" aria-labelledby="cookies-title">
    <form method="post">
      <h2 id="cookies-title">Manage cookies</h2>
      <label class="check"><input type="checkbox" name="audience">Measure the traffic of the site</label>
      <div class="actions">
        <button class="btn btn-quiet" type="button" command="close" commandfor="cookies">Cancel</button>
        <button class="btn btn-primary" type="submit">Save choices</button>
      </div>
    </form>
  </dialog>
</body>
```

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
