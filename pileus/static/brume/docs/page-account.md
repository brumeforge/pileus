# Page layout: menu of the account

The contract and the rules are in [Page layout](page.md): read it first.

## Menu of the account

When the name leads to several places, it opens a [menu](menu.md) instead: a `<button class="account">` with `chevron-down`, right before its menu. The pages come first, "Sign out" last, after a hairline. The same HTML goes in both layouts.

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
      <button class="account" type="button" popovertarget="account">
        <span class="avatar" aria-hidden="true">CR</span>
        Camille Roussel
        <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg>
      </button>
      <div class="menu" id="account" popover>
        <form method="post" action="/sign-out">
          <ul>
            <li><a href="#your-account" autofocus><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#user-circle"/></svg>Your account</a></li>
            <li><a href="#settings"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#settings"/></svg>Settings</a></li>
          </ul>
          <ul>
            <li><button type="submit"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#logout"/></svg>Sign out</button></li>
          </ul>
        </form>
      </div>
    </div>
  </header>
  <main id="content">
    <h1>Applications</h1>
    <p>Eight applications are open to <a href="#family">your group</a>.</p>
  </main>
</body>
```

The form sends the sign-out by `POST`: a link would let any other site sign people out. The server adds its anti-forgery field at the start of the form.
