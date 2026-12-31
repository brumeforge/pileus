# Page layout: menu on the left

The contract and the rules are in [Page layout](page.md): read it first.

## Menu on the left

The same HTML, with another class and titles in the menu.

```html
<body class="page-side">
  <a class="skip-link" href="#content">Skip to content</a>
  <header class="page-header">
    <a class="brand" href="#home"><img src="/static/logo.svg" width="26" height="26" alt="">Harbor</a>
    <button class="btn" type="button" popovertarget="menu">
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#menu-2"/></svg>
      Menu
    </button>
    <div class="page-menu" id="menu" popover>
      <nav class="nav" aria-label="Main">
        <p id="nav-access">Access</p>
        <ul aria-labelledby="nav-access">
          <li><a href="#people" aria-current="page">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users"/></svg>
            People
            <span class="nav-count">38</span>
          </a></li>
          <li><a href="#groups">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users-group"/></svg>
            Groups
            <span class="nav-count">4</span>
          </a></li>
        </ul>
        <p id="nav-system">System</p>
        <ul aria-labelledby="nav-system">
          <li><a href="#status">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#activity"/></svg>
            Service status
          </a></li>
          <li><a href="#settings">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#settings"/></svg>
            Settings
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
    <a class="back" href="#people">
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#arrow-left"/></svg>
      Back to people
    </a>
    <h1>Anne-Sophie de La Rochefoucauld-Montmorency</h1>
    <p>Last sign-in on December 28, 2026 at 9:12 AM.</p>
  </main>
</body>
```
