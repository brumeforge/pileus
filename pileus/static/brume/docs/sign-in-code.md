# Sign-in page: second step

The contract and the rules are in [Sign-in page](sign-in.md): read it first.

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
