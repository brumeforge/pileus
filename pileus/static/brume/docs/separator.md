# "Or" separator

Offer another way to do the same thing.

- **Use it** between two ways to the same result: password or passkey, code or backup code.
- **Use something else** between two subjects (the `<hr>` line, see [text](text.md)), or between two sections of a [form](form.md) (a title).

## Example

```html
<div class="form">
  <button class="btn btn-primary" type="button">Sign in</button>
  <p class="separator">or</p>
  <button class="btn" type="button">Use a passkey</button>
</div>
```

## With a few words

The text wraps if room is short, and the lines get shorter.

```html
<p class="separator">or continue with</p>
```

## Contract

| Class or element | Role |
|---|---|
| `<p class="separator">` | Required. Draws the two lines around the text. |
| Text | Required, without any other element. |

In a [form](form.md), the space above and below is the one of the form. Between two separate forms, such as a password and a passkey, the separator brings its own.

## Rules

| Rule | | Check |
|---|---|---|
| **SEP-01** | The word is real text, written in the language of the page, without capitals. | review |
| **SEP-02** | The most common way comes before the separator, with the only primary button. | review |
| **SEP-03** | One separator per screen. The other ways follow one another after it. | `check.py`, review |

## Keyboard and screen readers

The word is read in its place, between the two ways. The lines are not announced.
