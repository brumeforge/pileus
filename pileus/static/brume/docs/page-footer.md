# Footer: in a page

The contract and the rules are in [Footer](footer.md): read it first.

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
