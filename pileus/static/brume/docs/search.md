# Quick search

Open a page or run an action by typing its name, from any screen.

- **Use it** when the application has more than about ten pages and actions, or a documentation to look through.
- **Use something else** to narrow down the list on screen ([filters](filters.md)), or when all the entries of the [menu](nav.md) are in sight: the menu alone is enough.

## Example

The button of the page opens the dialog, as does <kbd>Ctrl K</kbd>, or <kbd>⌘ K</kbd> on a Mac.

```html
<button class="btn search-open" type="button" command="show-modal" commandfor="search-dialog">
  <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#search"/></svg>
  Search
  <kbd>Ctrl K</kbd>
</button>

<dialog class="dialog search" id="search-dialog" closedby="any" aria-label="Quick search">
  <div class="search-field">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#search"/></svg>
    <input type="text" role="combobox" aria-expanded="false" aria-controls="search-dialog-list" aria-autocomplete="list" aria-label="Page, person or action" placeholder="Search" autocomplete="off" spellcheck="false" autofocus>
    <button class="btn btn-quiet" type="button" command="close" commandfor="search-dialog">Close</button>
  </div>
  <div role="listbox" id="search-dialog-list" aria-label="Results">
    <div role="group" aria-label="Pages">
      <a role="option" href="#example" data-words="accounts users"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users"/></svg><span><strong>People</strong><small>Accounts, groups and last sign-ins</small></span></a>
      <a role="option" href="#example" data-words="history logs"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#file-text"/></svg><span><strong>Log</strong><small>Who’s signed in, when and to what</small></span></a>
      <a role="option" href="#example" data-words="options preferences"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#settings"/></svg><span><strong>Settings</strong><small>Security, emails and language</small></span></a>
    </div>
    <div role="group" aria-label="People">
      <a role="option" href="#example"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#user"/></svg><span><strong>Anne-Sophie Vandenbroucke-Delacourt</strong><small>anne-sophie.vandenbroucke-delacourt@example.org</small></span></a>
      <a role="option" href="#example"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#user"/></svg><span><strong>Sacha Morel</strong><small>sacha@example.org</small></span></a>
    </div>
    <div role="group" aria-label="Actions">
      <button role="option" type="button" command="show-modal" commandfor="search-invite" data-words="add create"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#plus"/></svg><span><strong>Invite a person</strong></span></button>
      <button role="option" type="button" data-set-theme="dark" data-words="night mode"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#moon"/></svg><span><strong>Use the dark theme</strong></span></button>
    </div>
  </div>
  <div class="search-none" role="status"><p hidden><strong>Nothing for “<span></span>”</strong> Try another word, or use the menu.</p></div>
</dialog>

<dialog class="dialog" id="search-invite" aria-labelledby="search-invite-title">
  <form method="post" novalidate>
    <h2 id="search-invite-title">Invite a person</h2>
    <div class="field">
      <label for="search-invite-email">Email address</label>
      <input class="input" id="search-invite-email" name="email" type="email" autocomplete="off" required>
    </div>
    <div class="actions">
      <button class="btn btn-quiet" type="button" command="close" commandfor="search-invite">Cancel</button>
      <button class="btn btn-primary" type="submit" data-busy="Sending">Send the invitation</button>
    </div>
  </form>
</dialog>
```

## In a page

The button goes in the menu of the [page layout](page.md), after the entries. In this screen, each result also has a **technical name on the right**: a `<code>` after the text, which can be typed too. The search of this documentation shows the class of each component this way.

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
        </ul>
      </nav>
      <button class="btn search-open" type="button" command="show-modal" commandfor="search-dialog">
        <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#search"/></svg>
        Search
        <kbd>Ctrl K</kbd>
      </button>
      <a class="account" href="#account">
        <span class="avatar" aria-hidden="true">CR</span>
        Camille Roussel
      </a>
    </div>
  </header>
  <main id="content">
    <h1>Applications</h1>
    <p>Search opens an application by its name or by its identifier.</p>
  </main>
  <dialog class="dialog search" id="search-dialog" closedby="any" aria-label="Quick search">
    <div class="search-field">
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#search"/></svg>
      <input type="text" role="combobox" aria-expanded="false" aria-controls="search-dialog-list" aria-autocomplete="list" aria-label="Application" placeholder="Search" autocomplete="off" spellcheck="false" autofocus>
      <button class="btn btn-quiet" type="button" command="close" commandfor="search-dialog">Close</button>
    </div>
    <div role="listbox" id="search-dialog-list" aria-label="Results">
      <div role="group" aria-label="Applications">
        <a role="option" href="#calendar"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#calendar"/></svg><span><strong>Shared calendar</strong><small>Meetings and days off</small></span><code>calendar-web</code></a>
        <a role="option" href="#documents"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#file-text"/></svg><span><strong>Documents</strong><small>Files of each group</small></span><code>docs-storage</code></a>
      </div>
    </div>
    <div class="search-none" role="status"><p hidden><strong>Nothing for “<span></span>”</strong> Try another word, or use the menu.</p></div>
  </dialog>
</body>
```

## Contract

| Class, element or attribute | Role |
|---|---|
| `search-open` | With `btn`, on the button that opens. It takes the width of its container, 320 px at most. `command="show-modal"` and `commandfor` as for a [dialog](dialog.md). |
| `<kbd>Ctrl K</kbd>` | Required, at the end of the button. The script writes <kbd>⌘ K</kbd> on a Mac. Hidden on a touch screen. |
| `<dialog class="dialog search" id="…" closedby="any">` | Required, only one per page, outside any form and any other panel. `aria-label` names it. |
| `search-field` | Required. An icon, the field, then the "Close" button. |
| `<input role="combobox" autofocus>` | Required, without `name`: nothing is sent to the server. `aria-controls` holds the `id` of the list, `aria-label` says what can be searched. |
| `role="listbox"` | Required. Holds groups only. |
| `role="group"` and `aria-label` | Required, one for each kind of result. The CSS writes its name above it. |
| `role="option"` | A link `<a>` that leads to a page, or a `<button type="button">` that acts. The script gives it an `id` and keeps `aria-selected` up to date. |
| `<svg class="icon">` | Required, first child of each entry. |
| `<span><strong>…</strong><small>…</small></span>` | The name, required, then what it is for. Text only: the script marks what is found in it. |
| `<code>` | Optional, after the text: a technical name, which can be typed too. |
| `data-words` | Optional: other words that lead to this entry, separated by spaces. They are not shown. |
| `search-none` | Required, at the end. The empty `<span>` receives what is typed. |
| `data-set-theme` | `auto`, `light` or `dark`, on an action that changes the [theme](theme.md). |

Each word typed must start a word of the name, of the description or of `data-words`, whatever the accents and capitals. A match in the name comes before a synonym, then before a description. The group that holds the best result moves to the top.

## Rules

| Rule | | Check |
|---|---|---|
| **RCH-01** | Everything that the search offers also exists on screen, in a menu or a page. | review |
| **RCH-02** | No action that cannot be undone: one key too many would be enough. An action that needs a confirmation opens its dialog. | review |
| **RCH-03** | An action is named with a verb and its object, a page with the name it has in the menu. | review |
| **RCH-04** | The description says what the entry is for, in one sentence. What people type and it does not say goes in `data-words`. | review |
| **RCH-05** | The dialog is held by its top: the field does not move when the list changes. | test |
| **RCH-06** | A click beside it closes it, unlike other dialogs (FEN-05): nothing is lost. | test |
| **RCH-07** | No shortcut with a single key, such as <kbd>/</kbd>: it gets in the way of voice dictation. | review |

The whole list is in the page: beyond a few hundred entries, it weighs on every load. To search among thousands of people, keep the search of their list.

## Keyboard and screen readers

The focus stays in the field. The up and down arrows change the chosen line, which is announced, and go from one end of the list to the other. <kbd>Enter</kbd> opens it: as soon as one types, the first line is chosen. <kbd>Esc</kbd> closes and gives the focus back. Tab does not go through the results, it leads to "Close".

The shortcut opens nothing when another dialog is already open. It replaces the one of the browser: in Firefox, <kbd>Ctrl K</kbd> otherwise leads to the search bar.

## Without JavaScript, with htmx

Without a script, the button does not show: the menu leads to the same places.

An entry can carry `hx-post` like any button. It closes the dialog before it acts, so the result is announced in the page. A list replaced by htmx is used from the next key typed or the next opening.
