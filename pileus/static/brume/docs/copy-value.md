# Value to copy

Show a link or an identifier that can be read again at any time, and copy it at once.

- **Use it** for a value to paste elsewhere: an invitation link, the address of a webhook, an identifier.
- **Use something else** for a secret that is shown only once ([codes to keep](codes.md)), for a command or a file ([code snippet](snippet.md)), or for a value that nobody copies ([fact list](facts.md)).

## Example

```html
<div class="field">
  <label for="invitation-link" id="invitation-label">Link to send</label>
  <div class="copy-value">
    <input class="input" id="invitation-link" value="https://harbor.example.org/invitation/k7Qm2xVd9TfRzL4s" readonly>
    <button type="button" aria-describedby="invitation-label" data-copy="invitation-link" data-copied="Copied"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>Copy</button>
    <p class="visually-hidden" role="status"></p>
  </div>
</div>
```

## With a hint

The hint says who can use the value, and until when.

```html
<div class="field">
  <label for="calendar-link" id="calendar-label">Address of the calendar</label>
  <p class="hint" id="calendar-hint">Anyone who has it can read the events, until you replace it.</p>
  <div class="copy-value">
    <input class="input" id="calendar-link" value="https://harbor.example.org/calendars/berths-and-moorings.ics" readonly aria-describedby="calendar-hint">
    <button type="button" aria-describedby="calendar-label" data-copy="calendar-link" data-copied="Copied"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>Copy</button>
    <p class="visually-hidden" role="status"></p>
  </div>
</div>
```

## Contract

The [field](field.md) gives the label and the hint. In addition:

| Class or attribute | Role |
|---|---|
| `<div class="copy-value">` | Required. Draws the box around the value and the button. |
| `<input class="input" readonly>` | Required, first. Its whole value is copied, even the part that does not show. |
| `data-copy` | Required on the button: the `id` of the field. |
| `data-copied` | Required with `data-copy`. The label of the button for two seconds, once the copy is done. |
| `<svg class="icon" aria-hidden="true">` | Required in the button, first: the icon `copy`, which becomes a tick once the copy is done. |
| `aria-describedby` | On the button: the `id` of the label. It says what "Copy" copies. |
| `<p class="visually-hidden" role="status">` | Required, empty, just after the button. `brume.js` writes in it for screen readers. |

## Rules

| Rule | | Check |
|---|---|---|
| **VAL-01** | The label says what the value is for: "Link to send", not "URL". | review |
| **VAL-02** | The hint says who can use the value and until when, if it gives access to something. | review |
| **VAL-03** | The field is `readonly`, never `disabled`: the keyboard reaches it and the value can be selected. | `check.py` |
| **VAL-04** | The label of the button changes only if the copy succeeded. | test |

## Keyboard and screen readers

Tab goes from the value to the button. Once the copy is done, it is announced, and the focus stays on the button.

## Without JavaScript, with htmx

Without a script, the button is not shown: the value can be selected. Inserted later, it works with nothing to set.

Outside HTTPS, the browser closes its clipboard to pages: `brume.js` then uses the older method. If that one fails too, the value stays selected and the label does not change.
