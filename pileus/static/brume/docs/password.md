# Password

Enter a password, and be able to read it again.

- **Use it** to sign in, or to choose or change a password.
- **Use something else** for a second factor ([one-time code](code.md)), or for a key that must be readable at any time ([field](field.md)).

## Example

```html
<div class="field">
  <label for="current-password">Password</label>
  <div class="password">
    <input class="input" id="current-password" name="password" type="password" autocomplete="current-password" autocapitalize="none" spellcheck="false" required>
    <button type="button" data-password-toggle="Hide">Show<span class="visually-hidden"> the password</span></button>
  </div>
</div>
```

A `field-link` after the field leads to what helps, as on the [sign-in page](sign-in.md).

## New password, in error

```html
<div class="field">
  <label for="new-password">New password</label>
  <p class="hint" id="new-password-hint">At least 15 characters. A sentence works well.</p>
  <div class="password">
    <input class="input" id="new-password" name="new-password" type="password" autocomplete="new-password" autocapitalize="none" spellcheck="false" minlength="15" required aria-invalid="true" aria-describedby="new-password-hint new-password-error">
    <button type="button" data-password-toggle="Hide">Show<span class="visually-hidden"> the password</span></button>
  </div>
  <p class="error" id="new-password-error">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
    Choose a password of at least 15 characters
  </p>
</div>
```

## Disabled

The hint says why, and the button goes away.

```html
<div class="field">
  <label for="managed-password">Account password</label>
  <p class="hint" id="managed-password-hint">Managed by your organization.</p>
  <div class="password">
    <input class="input" id="managed-password" type="password" autocomplete="current-password" autocapitalize="none" spellcheck="false" disabled aria-describedby="managed-password-hint">
    <button type="button" data-password-toggle="Hide">Show<span class="visually-hidden"> the password</span></button>
  </div>
</div>
```

## Contract

The [field](field.md) gives the label, the hint and the error. In addition:

| Class or attribute | Role |
|---|---|
| `<div class="password">` | Required. Draws the box around the field and the button. |
| `data-password-toggle` | Required on the button. Its value is the label of the other state; `brume.js` swaps them. |
| Label of the button | The visible text, placed directly at the start of the button and on a single line, then the rest in a `visually-hidden`. |
| `disabled` | On the field only: the button goes away with it. |
| `autocomplete` | `current-password` to sign in, `new-password` to choose one. |
| `autocapitalize`, `spellcheck` | Without them, the browser corrects a password that is shown, or sends it to an online spell checker. |

## Rules

| Rule | | Check |
|---|---|---|
| **CHP-10** | The password is hidden when the page opens, and again when the form is sent. | test |
| **CHP-11** | Pasting and password managers are never blocked. | review |
| **CHP-12** | The only rule asked for is a length, given before the entry. No second field to confirm: "Show" replaces it. | review |
| **CHP-13** | After an error, the server sends the field back empty. | `check.py`, review |

## Keyboard and screen readers

Tab goes from the field to the button. Enter or Space shows or hides, and the focus stays on the button, whose name becomes "Hide the password".

## Without JavaScript, with htmx

Without a script, the button is not shown and the field works. Inserted later, the button works with nothing to set.
