# Sign-in page

Let people in, on a page that shows the application before they enter it.

- **Use it** to sign in, and for the steps that go with it: second step, new password, invitation.
- **Use something else** to set up a space in several steps ([first steps page](setup.md)), or when the page cannot be shown ([error page](error-page.md)).

The page has no header and no menu: nobody is signed in yet. The logo says where one is, and the form comes first.

## Sign in

```html
<body class="sign-in">
  <main>
    <p class="brand"><img src="/static/logo.svg" width="32" height="32" alt="">Harbor</p>
    <div>
      <h1>Sign in</h1>
      <p class="muted">Berths, moorings and invoices for the members of the marina.</p>
      <form class="form" method="post" novalidate>
        <div class="fields">
          <div class="field">
            <label for="email">Email</label>
            <input class="input" id="email" name="email" type="email" autocomplete="username webauthn" autocapitalize="none" spellcheck="false" required>
          </div>
          <div class="field">
            <label for="password">Password</label>
            <div class="password">
              <input class="input" id="password" name="password" type="password" autocomplete="current-password" autocapitalize="none" spellcheck="false" required>
              <button type="button" data-password-toggle="Hide">Show<span class="visually-hidden"> the password</span></button>
            </div>
            <p class="field-link"><a class="link" href="/password">Forgot your password?</a></p>
          </div>
        </div>
        <button class="btn btn-primary" type="submit">Sign in</button>
        <p class="separator">or</p>
        <button class="btn" type="button"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#key"/></svg>Sign in with a passkey</button>
      </form>
    </div>
    <footer>
      <p>No account yet? The harbor office opens one for each member. <a href="mailto:office@example.org">Ask for an account</a></p>
      <div>
        <a class="link" href="/help">Help</a>
        <a class="link" href="/privacy">Privacy</a>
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
  </main>
  <div class="page-art" aria-hidden="true">
    <svg viewBox="0 0 340 320" width="340" height="320">
      <use href="/static/brume/drawings.svg#enter"/>
      <image href="/static/logo.svg" x="134" y="72" width="72" height="72"/>
    </svg>
  </div>
</body>
```

Without passkeys, remove the separator and the second button.

## Second step

The page names the account, and gives a way to change it. The backup code is folded: few people need it.

```html
<body class="sign-in">
  <main>
    <p class="brand"><img src="/static/logo.svg" width="32" height="32" alt="">Harbor</p>
    <div>
      <h1>Enter your code</h1>
      <p class="muted">One more step for anne-sophie.de-la-rochefoucauld@example.org. <a href="/sign-in">Use another account</a></p>
      <form class="form" method="post" novalidate>
        <div class="fields">
          <div class="field">
            <label for="code">6-digit code</label>
            <p class="hint" id="code-hint">In your authenticator app.</p>
            <input class="input input-code" id="code" name="code" inputmode="numeric" autocomplete="one-time-code" aria-describedby="code-hint" required>
          </div>
        </div>
        <button class="btn btn-primary" type="submit">Verify code</button>
      </form>
      <details class="disclosure">
        <summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg>Use a backup code</summary>
        <form class="form" method="post" novalidate>
          <div class="field">
            <label for="backup">Backup code</label>
            <p class="hint" id="backup-hint">Each one works once.</p>
            <input class="input" id="backup" name="backup" autocomplete="off" autocapitalize="none" spellcheck="false" aria-describedby="backup-hint" required>
          </div>
          <button class="btn" type="submit">Sign in with this code</button>
        </form>
      </details>
    </div>
    <footer>
      <p>Lost your phone and your backup codes? <a href="mailto:office@example.org">Write to the harbor office</a></p>
    </footer>
  </main>
  <div class="page-art" aria-hidden="true">
    <svg viewBox="0 0 340 320" width="340" height="320">
      <use href="/static/brume/drawings.svg#code"/>
      <image href="/static/logo.svg" x="142" y="70" width="56" height="56"/>
    </svg>
  </div>
</body>
```

## Contract

| Class or element | Role |
|---|---|
| `sign-in` | Required on `<body>`. The form on one side, the drawing on the other; one above the other under 900 px. |
| `<main>` | Holds three things, in this order: the `brand`, a `<div>` with the title and the [form](form.md), a `<footer>`. |
| `<p>` after `<h1>` | Optional. What the application is for, or which account is signing in. |
| `<footer>` | What helps someone who cannot get in. Its `<div>`, optional, holds links and the [theme switch](theme.md). |
| `field-link` | A link that belongs to one field, after it: Tab goes from the email to the password, then to the link. |
| `page-art` | The disc in the main color, after `<main>`, with `aria-hidden="true"`. The drawing is `enter` or `code`. |
| `<image>` | The logo on the drawing. On `enter`, at `x="134" y="72"`, 72 px wide; on `code`, at `x="142" y="70"`, 56 px wide. |

## Rules

| Rule | | Check |
|---|---|---|
| **CNX-01** | The password and the email are on the same page, so that password managers fill both. | review |
| **CNX-02** | A refusal does not say whether the email exists: "This email and this password do not match." It is a [message](message.md) above the form. | review |
| **CNX-03** | The email typed stays after a refusal. The password comes back empty. | review |
| **CNX-04** | Someone who asked for a page before signing in gets that page after. | review |
| **CNX-05** | The first field has no `autofocus` when something above it must be read first, such as a refusal. | review |
| **CNX-06** | The drawing never pushes the form: it shrinks on a small screen, and goes on a phone held sideways. | test |

## Common mistakes

- A menu, a search or a footer of a site around the form: none of it works before signing in.
- "Forgot your password?" between the email and the password: it stops everyone, for the few who need it.
- Two primary buttons. The usual way to sign in has the color, the others are plain.
