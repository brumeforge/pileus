# Page layout: menu at the top and section on the left

The contract and the rules are in [Page layout](page.md): read it first.

## Menu at the top and section on the left

For a site with many pages, such as a documentation: the sections at the top, the pages of the section on the left. It is the menu at the top, followed by a `page-section`.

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
      <nav class="nav" aria-label="Sections">
        <ul>
          <li><a href="#guide" aria-current="page">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#file-text"/></svg>
            Guide
          </a></li>
          <li><a href="#tools">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#apps"/></svg>
            Tools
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
      <a class="account" href="#person">
        <span class="avatar" aria-hidden="true">CR</span>
        Camille Roussel
      </a>
    </div>
  </header>
  <div class="page-section">
    <button class="btn" type="button" popovertarget="section">
      Guide
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg>
    </button>
    <div id="section" popover>
      <nav class="nav" aria-label="Guide">
        <p id="section-start">Get started</p>
        <ul aria-labelledby="section-start">
          <li><a href="#first-loan" aria-current="page">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#calendar"/></svg>
            First loan
          </a></li>
          <li><a href="#account">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#user"/></svg>
            Open an account
          </a></li>
        </ul>
        <p id="section-together">With others</p>
        <ul aria-labelledby="section-together">
          <li><a href="#group">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users-group"/></svg>
            Share a loan
          </a></li>
        </ul>
      </nav>
    </div>
  </div>
  <main id="content">
    <h1>First loan</h1>
    <p>A tool can be kept for fourteen days. <a href="#extend">Extending a loan</a> is possible if nobody is waiting for it.</p>
  </main>
</body>
```
