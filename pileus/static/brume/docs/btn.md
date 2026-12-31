# Button

Run an action, or lead to a page with the same visual weight.

- **Use it** to save, create, export or delete, and for the main link of a screen.
- **Use something else** for a link in a sentence or a list ([link](link.md)), to change a view ([segmented control](segmented.md)), or to say that a part of the screen is loading ([spinner](spinner.md)). Several buttons together make a [button group](actions.md).

## Example

```html
<button class="btn btn-primary" type="submit">Save profile</button>
```

## States

**Waiting.** `data-busy` gives the label of the wait. `brume.js` shows it with a ring when the answer takes more than one second, and ignores further clicks from the first one.

```html
<button class="btn btn-primary" type="submit" data-busy="Creating">
  <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#plus"/></svg>
  Create the group
</button>
```

The same state, already set:

```html
<button class="btn" type="button" aria-busy="true">Exporting</button>
```

**Unavailable.** The button stays within reach of the keyboard, and the reason is written next to it.

```html
<button class="btn" type="button" aria-disabled="true" aria-describedby="delete-why">Delete the account</button>
<span id="delete-why">This is the only person who manages this space.</span>
```

## More examples

In other files. Open one only if you need what it shows:

- [All variants](btn-variants.md#all-variants)

## Contract

| Class or attribute | Role |
|---|---|
| `btn` | Required. Alone, it draws the normal button. |
| `btn-primary`, `btn-quiet`, `btn-danger`, `btn-link` | One at a time. |
| `btn-icon` | Square button, for an icon alone. Goes with `btn-quiet`. Always with `aria-label`, never with `title`. |
| `aria-label` | Required with `btn-icon`: the name that screen readers say and that the tooltip shows. |
| `type` | Required on `<button>`: `submit` to send the form, otherwise `button`. |
| Label | Text placed directly in the button, after the icon. `brume.js` replaces this text during the wait, or `aria-label` if there is one. |
| `data-busy` | Label of the wait. On a button that sends a form, or that starts an htmx request. |
| `aria-busy="true"` | Draws the ring, in the place of the icon. `brume.js` sets and removes it. An application that sends its own request does the same. |
| `aria-disabled="true"` | Draws the unavailable state. Always with `type="button"` and `aria-describedby`. |

`disabled` looks the same, but the keyboard skips the button and its reason is not read: prefer `aria-disabled`.

## Rules

| Rule | | Check |
|---|---|---|
| **BTN-01** | One primary button per screen, not counting the dialogs and the panels that open over it. | `check.py` |
| **BTN-02** | A label is a verb and its object. Never "OK", "Yes" or "Submit" alone. "Cancel" can stand alone. | `check.py`, review |
| **BTN-03** | An incomplete form does not disable its button. A forbidden action says why, next to it. | review |
| **BTN-04** | Solid red only in the step that really deletes. The button that leads to it is normal. | review |
| **BTN-05** | No shadow. Hover and click only change the ground, or underline an inline action. | review |
| **BTN-06** | A button without visible text has an `aria-label` that names the action and its object. | axe, `check.py` |
| **BTN-07** | `<button>` acts, `<a>` leads to an address. Never an `<a>` without `href`. | `check.py`, review |
| **BTN-08** | An inline action goes after the sentence, never inside it: nothing underlines it. | review |
| **BTN-09** | The label of the wait names the action in one word: "Saving", without an ellipsis. | `check.py`, review |
| **BTN-10** | No `data-busy` on a native submit that leaves the page in place: a download, a new tab, `method="dialog"`. Nothing tells its end, and the button would stay blocked. | `check.py`, review |
| **BTN-11** | An icon alone is kept for a well-known action (INF-02). | review |

## Common mistakes

```html
<!-- Wrong: a link that acts, and a label that says nothing -->
<a class="btn btn-primary" href="#">OK</a>

<!-- Right -->
<button class="btn btn-primary" type="submit">Save profile</button>
```

## Keyboard and screen readers

Enter and Space press a `<button>`, Enter alone follows an `<a>`. During the wait, the button keeps the focus and changes its name. The result is announced elsewhere, in a `role="status"` area already in the page.

## Without JavaScript, with htmx

Without a script, the form is sent normally, without a label for the wait, and a double click can send it twice. The server must therefore always refuse a duplicate, as it refuses an unavailable action.

If the person stops the loading during a native submit, the button keeps waiting until the page is reloaded.

With htmx 4, there is nothing to set, even for a button inserted later. Do not add `hx-disable`: it loses the focus. If the answer replaces the button, give it a stable `id` to keep the focus.
