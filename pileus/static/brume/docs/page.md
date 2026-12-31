# Page layout

The frame of each screen once signed in: menu, account and content.

- **Menu at the top**, `page-top`: up to five short entries. The content is centered on 1,000 px.
- **Menu on the left**, `page-side`: beyond that, or when the content needs the whole width. The entries are sorted under titles.
- **Menu at the top and section on the left**, `page-top` with `page-section`: a site of several dozen pages. An application does not need it.
- **Do not use it** for a page without a menu, such as the sign-in page, nor for an [error page](error-page.md).

The menu takes the [main color](https://brumeforge.github.io/design-system/docs/theming.md) of the application, which is recognized at a glance: the bar at the top, or the whole column on the left. The column is a sky: a deeper shade of that color, with two bands of mist at its foot. In the dark theme, it goes down into the night, so that it does not dazzle next to the data. Nothing to write for that.

Under 760 px, the first two look alike: the [menu](nav.md) waits behind a "Menu" button.

## Menu at the top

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
          <li><a href="#applications" aria-current="page">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#apps"/></svg>
            Applications
          </a></li>
          <li><a href="#groups">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users-group"/></svg>
            Groups
          </a></li>
          <li><a href="#log">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#file-text"/></svg>
            Log
          </a></li>
        </ul>
      </nav>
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
      <a class="account" href="#account">
        <span class="avatar" aria-hidden="true">CR</span>
        Camille Roussel
      </a>
    </div>
  </header>
  <main id="content">
    <h1>Applications</h1>
    <p>Eight applications are open to <a href="#family">your group</a>.</p>
  </main>
</body>
```

## Title of a screen

`page-head` holds the title and what one does with the whole screen: the main action first, three buttons at most, the rest in a [menu](menu.md).

```html
<div class="page-head">
  <h2>Orders</h2>
  <div class="actions">
    <a class="btn btn-primary" href="#title-of-a-screen"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#plus"/></svg>New order</a>
    <a class="btn" href="#title-of-a-screen"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#download"/></svg>Export orders</a>
  </div>
</div>
```

With a line under the title, the actions come below. In a page, the title is its `<h1>`.

```html
<div class="page-head">
  <div>
    <h2>Oak shelves for the reading room <span class="badge badge-warning">Waiting for wood</span></h2>
    <p>Order 2417 for <a href="#title-of-a-screen">Théo Kouassi</a>, due <time datetime="2027-01-05">Tue, Jan 5</time></p>
  </div>
  <div class="actions">
    <button class="btn btn-primary" type="button"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#check"/></svg>Mark wood received</button>
    <a class="btn" href="#title-of-a-screen">Edit order</a>
  </div>
</div>
```

## More examples

In other files. Open one only if you need what it shows:

- [Menu on the left](page-side.md#menu-on-the-left)
- [Menu of the account](page-account.md#menu-of-the-account)
- [Menu at the top and section on the left](page-section.md#menu-at-the-top-and-section-on-the-left)

## Contract

| Class or attribute | Role |
|---|---|
| `page-top` or `page-side` | Required, on `<body>`. Going from one to the other only changes the place of the menu. |
| `<a class="skip-link" href="#content">` | Required, first element of the page. Invisible until the keyboard reaches it. |
| `<header class="page-header">` | Required, direct child of `<body>`. Holds the brand, the button and the menu, in this order. |
| `brand` | Required. Link to the home page. The name is written, so the image has an empty `alt`. |
| `<button class="btn" popovertarget="menu">` | Required. Visible on a phone only, it opens `page-menu`. The icon is always followed by the word "Menu". |
| `<div class="page-menu" id="menu" popover>` | Required. `id` and `popovertarget` have the same value. |
| `theme` | Optional, in `page-menu`, between the `<nav>` and the account. The [theme switch](theme.md): an icon in the bar at the top, a line elsewhere. |
| `account` | Required once people sign in. A site without accounts, such as a [front page](front.md), leaves it out. Last in `page-menu`: a link to the account of the person, or a `<button>` that opens a [menu](page-account.md#menu-of-the-account), with `popovertarget`. It holds their [avatar](avatar.md), then their name, then `chevron-down` in a button. Without an avatar, the `user-circle` icon takes its place, as on the screen of the [dashboard](board.md). On a public site, a "Sign in" link, with the `login-2` icon, as on the screen of the [footer](footer.md). |
| `<div class="page-section">` | Optional, in `page-top`, right after the header. The menu of the section: a button, which has its name and only shows on a phone, then a `<div popover>` that holds a second `<nav class="nav">`, with titles and its own `aria-label`. |
| `<main id="content">` | Required, right after the header, or after `page-section`. Only one per page. |
| `<section class="notifications" aria-label="…">` | Optional, first in `<main>`, empty. Where the [notifications](notification.md) arrive. |
| `<div class="page-head">` | Optional, first thing of the screen, after a [back link](back.md) or a [breadcrumb](breadcrumb.md). Holds the title, or a `<div>` with the title and a `<p>`, then the [`actions`](actions.md). |
| `<footer class="page-footer">` | Optional, right after `<main>`. The [footer](footer.md). |

**Spacing.** In `<main>`, a [message](message.md) and [key figures](figures.md) each keep 16 px from what follows them. An `<h2>` or an `<h3>` placed right before a [table](table.md), [filters](filters.md) or key figures keeps 28 px above it and 10 px below, as before a [dashboard](board.md). Nothing to add in the application. This is also true in a `<div>` or a `<section>` without a class, direct child of `<main>`. Elsewhere (form, cell of a dashboard, dialog), the space comes from what holds the block.

## Rules

| Rule | | Check |
|---|---|---|
| **PAG-01** | An application keeps the same page layout on all its screens. | review |
| **PAG-02** | The skip link is the first stop of the keyboard and leads to the content. | `check.py`, test |
| **PAG-03** | Nothing goes before the header, except the skip link: the menu of a phone opens right under the bar. A message goes at the top of `<main>`. | `check.py`, review |
| **PAG-04** | The name of the person leads to their account, where they sign out. If it leads to several places, it opens a menu that ends with "Sign out", after a hairline. | `check.py`, review |
| **PAG-05** | With `page-section`, the current entry is marked in both menus: the section at the top, the page on the left. | `check.py`, review |

## Keyboard and screen readers

The first press on Tab shows "Skip to content". Enter leads there, without going through the menu.

On a phone, the button announces whether the menu is open. Once the menu is open, by touch, mouse or keyboard, Tab enters it. Escape or a press beside it closes it; Escape also gives the focus back to the button. As long as it is open, the content is hidden: the focus cannot go behind.

## Without JavaScript, with htmx

The browser opens the menu (`popover`): it works without a script, and there is nothing to initialize. `brume.js` only closes the menu in two cases: when the person leaves the page, so that it is not found open with the Back button, and when an entry leads to a place of the same page, which it would hide. Without a script, Escape or a press beside it closes it.
