# Dialog

Ask for a decision or a short entry without leaving the page.

- **Use it** to confirm an action, ask one to three questions, or give information to keep.
- **Use something else** beyond three questions or when an address must be shared (a page), to say that an action succeeded ([message](message.md)). Nothing at all when the action can be undone.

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

## Variants and states

**Simple confirmation**, for an inconvenient action that can be done again. Without a field, the focus lands on the first button, the one that changes nothing.

```html
<button class="btn" type="button" command="show-modal" commandfor="remove">Remove the key</button>

<dialog class="dialog" id="remove" aria-labelledby="remove-title" aria-describedby="remove-text">
  <form method="post">
    <h2 id="remove-title">Remove “Spare key kept in the hallway drawer”?</h2>
    <p id="remove-text">This key will no longer let you sign in. You will have one passkey left, “Office computer”.</p>
    <div class="actions">
      <button class="btn btn-quiet" type="button" command="close" commandfor="remove">Keep the key</button>
      <button class="btn btn-danger" type="submit" data-busy="Removing">Remove the key</button>
    </div>
  </form>
</dialog>
```

**Short entry**, one to three questions. The title is enough: no introduction.

```html
<button class="btn" type="button" command="show-modal" commandfor="invite">Invite someone</button>

<dialog class="dialog" id="invite" aria-labelledby="invite-title">
  <form method="post" novalidate>
    <h2 id="invite-title">Invite someone to Media</h2>
    <div class="field">
      <label for="invite-email">Email address</label>
      <input class="input" id="invite-email" name="email" type="email" autocomplete="off" required>
    </div>
    <div class="field">
      <label for="invite-role">Role</label>
      <select class="input" id="invite-role" name="role">
        <option value="member">Member</option>
        <option value="manager">Manages the group</option>
      </select>
    </div>
    <div class="field">
      <label for="invite-note">Welcome note <span class="optional">(optional)</span></label>
      <textarea class="input" id="invite-note" name="note"></textarea>
    </div>
    <div class="actions">
      <button class="btn btn-quiet" type="button" command="close" commandfor="invite">Cancel</button>
      <button class="btn btn-primary" type="submit" data-busy="Sending">Send the invitation</button>
    </div>
  </form>
</dialog>
```

**Information to keep**, shown only once. `closedby="none"` keeps the Escape key from closing it. The [codes](codes.md) have their own page.

```html
<button class="btn" type="button" command="show-modal" commandfor="backup">Show the new codes</button>

<dialog class="dialog" id="backup" closedby="none" aria-labelledby="backup-title" aria-describedby="backup-text">
  <form method="dialog">
    <h2 id="backup-title">Your backup codes</h2>
    <p id="backup-text">They replace your second factor if you lose your phone. Each code works only once. They will not be shown again.</p>
    <ul class="codes" id="backup-codes">
      <li><code>7KQF-4MRN</code></li>
      <li><code>X2PD-9HTW</code></li>
      <li><code>B6VC-3JLG</code></li>
      <li><code>N8RY-5SKE</code></li>
      <li><code>4TZM-QW7A</code></li>
      <li><code>H9FL-2XDP</code></li>
    </ul>
    <div class="actions">
      <button class="btn" type="button" data-copy="backup-codes" data-copied="Codes copied">
        <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>
        Copy the codes
      </button>
      <p class="visually-hidden" role="status"></p>
      <button class="btn btn-primary" type="submit">I have stored these codes</button>
    </div>
  </form>
</dialog>
```

**Refused entry.** The server sends the `<form>` back with the error under the [field](field.md), without a summary: with three questions at most, everything is in sight. Add `autofocus` to the first field in error, which the example leaves out.

```html
<button class="btn" type="button" command="show-modal" commandfor="refused">Delete the group, name refused</button>

<dialog class="dialog" id="refused" aria-labelledby="refused-title" aria-describedby="refused-text">
  <form method="post" novalidate>
    <h2 id="refused-title">Delete the Media group?</h2>
    <p id="refused-text">6 people will lose access to Movies and shows and to Photos. This deletion is permanent.</p>
    <div class="field">
      <label for="refused-name">Type “Media” to confirm</label>
      <input class="input" id="refused-name" name="name" value="media" autocomplete="off" required aria-invalid="true" aria-describedby="refused-error">
      <p class="error" id="refused-error">
        <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
        The name does not match: type Media, with a capital M
      </p>
    </div>
    <div class="actions">
      <button class="btn btn-quiet" type="button" command="close" commandfor="refused">Keep the group</button>
      <button class="btn btn-danger" type="submit" data-busy="Deleting">Delete the group</button>
    </div>
  </form>
</dialog>
```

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
