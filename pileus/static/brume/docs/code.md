# One-time code

Type or paste the short code of an authenticator or a message.

- **Use it** for a second factor, or to confirm an address.
- **Use something else** for a backup code, even made of digits: a plain [field](field.md) with `autocomplete="off"`, as in the [second step](sign-in-code.md#second-step) of the sign-in page. No message and no application sends it, so the phone has nothing to offer. If it only has digits, add `inputmode="numeric"`.

## Example

```html
<div class="field">
  <label for="code">6-digit code</label>
  <p class="hint" id="code-hint">In your authenticator app.</p>
  <input class="input input-code" id="code" name="code" inputmode="numeric" autocomplete="one-time-code" aria-describedby="code-hint" required>
</div>
```

## In error

The server sends the field back empty: the refused code will not be used again.

```html
<div class="field">
  <label for="old-code">6-digit code</label>
  <input class="input input-code" id="old-code" name="old-code" inputmode="numeric" autocomplete="one-time-code" required aria-invalid="true" aria-describedby="old-code-error">
  <p class="error" id="old-code-error">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
    This code has expired. Enter the next one.
  </p>
</div>
```

## Contract

The [field](field.md) gives the label, the hint and the error. In addition:

| Class or attribute | Role |
|---|---|
| `input-code` | With `input`. Makes the digits larger, gives them a fixed width and centers them. |
| `inputmode="numeric"` | Opens the number pad of a phone. Never `type="number"`, which loses the leading zeros. |
| `autocomplete="one-time-code"` | The phone offers the code it received. |

## Rules

| Rule | | Check |
|---|---|---|
| **CHP-05** | A code fits in a single field, which accepts pasting. | test |
| **CHP-14** | The server removes spaces and hyphens before it checks. No `maxlength`: "204 815" would be cut. | `check.py`, review |
| **CHP-15** | The label says how many digits are expected. | review |

No box for each digit: a screen reader would announce as many fields, and the digits would shift when a person changes the spacing of the text.

## Without JavaScript, with htmx

There is nothing to set: it is an ordinary field.
