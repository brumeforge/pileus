# Dialog

Ask for a decision or a short entry without leaving the page.

- **Use it** to confirm an action, ask one to three questions, or give information to keep.
- **Use something else** beyond three questions or when an address must be shared (a page), to confirm from a long list or after asking who one is again ([a page to confirm](dialog-page.md#a-page-to-confirm)), to say that an action succeeded ([outcome](outcome.md) or [notification](notification.md)). Nothing at all when the action can be undone.

## Example

A permanent deletion. The button of the page opens the dialog, which asks to type the name.

```html
<button class="btn" type="button" command="show-modal" commandfor="delete">Delete the group</button>

<dialog class="dialog" id="delete" aria-labelledby="delete-title" aria-describedby="delete-text">
  <form method="post" novalidate>
    <h2 id="delete-title">Delete the Media group?</h2>
    <p id="delete-text">6 people will lose access to Movies and shows and to Photos. Their accounts stay in place. This deletion is permanent.</p>
    <div class="field">
      <label for="delete-name">Type “Media” to confirm</label>
      <input class="input" id="delete-name" name="name" autocomplete="off" required>
    </div>
    <div class="actions">
      <button class="btn btn-quiet" type="button" command="close" commandfor="delete">Keep the group</button>
      <button class="btn btn-danger" type="submit" data-busy="Deleting">Delete the group</button>
    </div>
  </form>
</dialog>
```

## More examples

In other files. Open one only if you need what it shows:

- [Variants and states](dialog-variants.md#variants-and-states): Simple confirmation; Short entry; Information to keep; Refused entry
- [A page to confirm](dialog-page.md#a-page-to-confirm)

## Contract

| Element or attribute | Role |
|---|---|
| `<dialog class="dialog" id="…">` | Required. No `open` attribute: the page behind would stay active. |
| `aria-labelledby` | Required. The `id` of the title. |
| `aria-describedby` | The `id` of the sentence that gives the consequence, so that it is read when the dialog opens. |
| `<form>` | Required, the only child of the dialog, without a class. `method="dialog"` when nothing goes to the server: sending it closes the dialog, and the button has no `data-busy`. |
| `<h2>` | Required, first child of the form. |
| `command="show-modal"`, `commandfor="…"` | On the button that opens, with the `id` of the dialog. |
| `command="close"`, `commandfor="…"` | On the button that gives up. Always `type="button"`. |
| `closedby="none"` | Only for information that will not be shown again. |
| `actions` | Required, at the end. The [button group](actions.md), with the main button last. |

The dialog is in the center of the screen, 480 px wide at most, even on a phone. Taller than the screen, it scrolls as a whole.

## Rules

| Rule | | Check |
|---|---|---|
| **FEN-01** | Behind a dialog, the page fades into mist, it does not go dark. | review |
| **FEN-02** | One to three questions: a dialog. Beyond that, or when an address must be shared: a page. | review |
| **FEN-03** | An action that can be undone: act, then offer "Undo". One that cannot: name the object, give the consequence, ask to type the name. The server checks the name. | review |
| **FEN-04** | Escape closes it, and the focus goes back to the button that opened it. Only exception: information shown once. | test |
| **FEN-05** | A click outside closes nothing: an entry would be lost. Only exception: the [quick search](search.md). | `check.py`, test |
| **FEN-06** | No cross. A button says how to get out: "Keep the group" rather than "No", "Cancel" for an entry. | review |
| **FEN-07** | The main button repeats the verb of the title, and stays active even if the entry is wrong. | review |
| **FEN-08** | A dialog does not open another one. | `check.py`, review |

## Keyboard and screen readers

The focus enters the dialog, on the first field or the first button, and the page behind is out of reach. The title then the consequence are read when it opens. Enter in a field sends the form.

## Without JavaScript, with htmx

The browser opens and closes the dialog, without a script. For browsers from before 2026, `brume.js` takes over. Inserted later, everything works without setup.

With htmx, the `<form>` has `hx-post` and `hx-swap="outerHTML"`: a 422 response replaces it, and the dialog stays open. After a success, the server answers with the `HX-Redirect` header. An ordinary redirect (303) would put the next page inside the dialog.

Without htmx, a refused entry comes back in an ordinary page, which has the same form outside any dialog: sent back in a `<dialog>`, the error would stay hidden.

Closing the dialog does not cancel what was already sent.
