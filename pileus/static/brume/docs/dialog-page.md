# Dialog: a page to confirm

The contract and the rules are in [Dialog](dialog.md): read it first.

## A page to confirm

The same question on a page of its own. Take it when:

- the action comes from a list, and htmx does not load the dialog of the row: the action of the row is a link to this page;
- the server asks for the password or a code again first, and must then lead somewhere.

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
          <li><a href="#applications">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#apps"/></svg>
            Applications
          </a></li>
          <li><a href="#groups" aria-current="page">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users-group"/></svg>
            Groups
          </a></li>
        </ul>
      </nav>
      <a class="account" href="#account">
        <span class="avatar" aria-hidden="true">CR</span>
        Camille Roussel
      </a>
    </div>
  </header>
  <main id="content">
    <a class="back" href="#groups"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#arrow-left"/></svg>Groups</a>
    <div class="page-head">
      <div>
        <h1>Delete the Media group?</h1>
        <p>6 people will lose access to Movies and shows and to Photos. Their accounts stay in place. This deletion is permanent.</p>
      </div>
    </div>
    <form class="form" method="post" novalidate>
      <div class="fields">
        <div class="field">
          <label for="confirm-name">Type “Media” to confirm</label>
          <input class="input" id="confirm-name" name="name" autocomplete="off" required>
        </div>
      </div>
      <div class="actions">
        <button class="btn btn-danger" type="submit" data-busy="Deleting">Delete the group</button>
        <a class="btn btn-quiet" href="#groups">Keep the group</a>
      </div>
    </form>
  </main>
</body>
```

The rules FEN-03, FEN-06 and FEN-07 apply. Three things change: the title is the `<h1>`, the main button comes first as on any page, and the one that gives up is a link to where the person came from. An action that can be done again needs no field: the form holds its `actions` alone.
