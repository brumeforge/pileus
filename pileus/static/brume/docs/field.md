# Field

Enter text or choose in a list, with a label, a hint and an error.

- **Use it** for a short text, a long text, or a choice among five options or more.
- **Use something else** for a [password](password.md), a [one-time code](code.md), a [date or a time](date.md), a choice among up to four options ([radio buttons](check.md)) or more than about twenty ([field with suggestions](suggest.md)), or to change a view ([segmented control](segmented.md)).

## Example

```html
<div class="field">
  <label for="name">Display name</label>
  <input class="input" id="name" name="name" autocomplete="name" required>
</div>
```

## Variants

With a **hint**, short and without a link.

```html
<div class="field">
  <label for="address">Address of the space</label>
  <p class="hint" id="address-hint">Changing it breaks the links already sent.</p>
  <input class="input" id="address" name="address" type="url" aria-describedby="address-hint" required>
</div>
```

A **long text**, optional here.

```html
<div class="field">
  <label for="welcome">Welcome message <span class="optional">(optional)</span></label>
  <textarea class="input" id="welcome" name="welcome"></textarea>
</div>
```

A **select**.

```html
<div class="field">
  <label for="zone">Time zone</label>
  <select class="input" id="zone" name="zone">
    <option value="Europe/Paris">Paris (UTC+1)</option>
    <option value="Indian/Reunion">Réunion (UTC+4)</option>
  </select>
</div>
```

A **sample text** shows what an entry looks like. It goes away with the first character, so the label stays.

```html
<div class="field">
  <label for="reference">Invoice number</label>
  <input class="input" id="reference" name="reference" placeholder="2026-0418" required>
</div>
```

**With a button that adds.** For a list filled one entry after the other. The entry that is refused stays in the field, with its error.

```html
<form method="post">
  <div class="field">
    <label for="guest">People to invite</label>
    <p class="hint" id="guest-hint">Paste several at once, separated by commas.</p>
    <div class="field-add">
      <input class="input" id="guest" name="guest" type="email" multiple value="camille@example" autocapitalize="none" spellcheck="false" aria-invalid="true" aria-describedby="guest-hint guest-error">
      <button class="btn" type="submit">Add people</button>
    </div>
    <p class="error" id="guest-error">
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
      Not added: write the end of the address, such as .org
    </p>
  </div>
</form>
```

**With a link.** `field-link` leads to what helps with this field.

```html
<div class="field">
  <label for="meter">Meter number</label>
  <input class="input" id="meter" name="meter" inputmode="numeric" required>
  <p class="field-link"><a class="link" href="#variants">Where to find it</a></p>
</div>
```

## States

**In error.** The server sends the field back with what was entered, `aria-invalid` and the message.

```html
<div class="field">
  <label for="email">Email address</label>
  <input class="input" id="email" name="email" type="email" value="camille" required aria-invalid="true" aria-describedby="email-error">
  <p class="error" id="email-error">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
    Complete the email address, for example name@example.org
  </p>
</div>
```

**In error, with a link.** The message is then in a `<span>`. With a hint, `aria-describedby` names the hint, then the error.

```html
<div class="field">
  <label for="username">Username</label>
  <p class="hint" id="username-hint">Everyone in the space can see it.</p>
  <input class="input" id="username" name="username" value="camille" autocomplete="username" required aria-invalid="true" aria-describedby="username-hint username-error">
  <p class="error" id="username-error">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
    <span>This username is already taken. Choose another one, or <a href="#example">sign in</a>.</span>
  </p>
</div>
```

**A value that cannot be changed.** What it is decides how to write it:

| The value | Write it |
|---|---|
| Will never change, such as the identifier of an account | Not a field: a [fact list](facts.md), above the form |
| Is not changed here, but is worth copying or goes with the form | `readonly` |
| Could be changed by someone else, or later | `disabled`, with the reason in the hint |

**Read-only.** The value can be read and copied, but not changed.

```html
<div class="field">
  <label for="identifier">Identifier</label>
  <input class="input" id="identifier" value="esp_7KQF4MRN" readonly>
</div>
```

**Disabled.** The hint says why.

```html
<div class="field">
  <label for="domain">Domain</label>
  <p class="hint" id="domain-hint">Set by the configuration of the server.</p>
  <input class="input" id="domain" value="associations.example" disabled aria-describedby="domain-hint">
</div>
```

## Contract

| Class, element or attribute | Role |
|---|---|
| `<div class="field">` | Required. Holds, in this order: label, hint, control, error. For a group of [checkboxes or radio buttons](check.md), it is a `<fieldset>`. |
| `<label for="…">` | Required, without a class. |
| `field-add` | Optional, in place of the control: holds the control, then the button that adds the entry. |
| `field-link` | Optional, last: a link that belongs to the field. |
| `optional` | The words "(optional)", in the label or the legend. |
| `hint` | The hint. Its `id` is in `aria-describedby`. |
| `input` | Required on `<input>`, `<textarea>` and `<select>`. |
| `error` | The error message. Its `id` is in `aria-describedby` too, after the one of the hint. The icon, then the text, in a `<span>` if it holds a link. |
| `aria-invalid="true"` | Draws the error. Never on a field that is right. |
| `required`, `type`, `minlength`… | The rules that the browser knows. `brume.js` uses them to tell whether the correction is enough. |
| `novalidate` | On the `<form>`: the browser does not show its own bubbles. |

## Rules

| Rule | | Check |
|---|---|---|
| **CHP-01** | Each field has a visible label. A sample text (`placeholder`) does not replace it. | `check.py`, axe, review |
| **CHP-02** | No error before the form is sent. It goes away as soon as the entry is corrected. | test |
| **CHP-03** | An error names the field and says how to correct it, without "invalid" or "please". When the form is sent, an [error summary](errors.md) takes the focus, or the field itself if it is alone. | review |
| **CHP-04** | Optional fields are marked, required ones are not. | review |
| **CHP-07** | A field about the person has the right `autocomplete`: `name`, `email`, `username`… | review |
| **CHP-08** | No `maxlength`: it cuts a pasted text without saying so. The server checks the length. | `check.py`, review |
| **CHP-09** | A disabled field says why in its hint. If the value is worth copying, use `readonly`. If it will never change, it is not a field. | review |

## Keyboard and screen readers

The behavior is the one of the browser. The hint and the error are read after the label, thanks to `aria-describedby`. Tab skips a disabled field, not a read-only one.

## Without JavaScript, with htmx

Without a script, the error stays until the form is sent again.

With `brume.js`, the error goes away when the entry follows the attributes of the field. A rule that only the server knows (a name already taken) goes away at the first change, and the server checks it again when the form is sent. There is nothing to set for a field inserted later.
