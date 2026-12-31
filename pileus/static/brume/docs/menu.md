# Action menu

Put behind a button the less frequent actions on one thing.

- **Use it** at the end of a table row, or on a page whose buttons no longer fit side by side.
- **Use something else** for one or two actions ([button group](actions.md)), to choose a value ([segmented control](segmented.md) or [select](field.md)), or to go from one page to another ([navigation menu](nav.md)).

## Example

The most common action keeps its button. The last one of the menu opens a [dialog](dialog.md).

```html
<div class="actions">
  <button class="btn" type="button">Edit the profile</button>
  <button class="btn" type="button" popovertarget="more">
    More actions
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg>
  </button>
  <div class="menu" id="more" popover>
    <ul>
      <li><button type="button" autofocus><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#mail"/></svg>Send a reminder</button></li>
      <li><a href="#example"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users-group"/></svg>Edit the groups</a></li>
      <li><button type="button"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#logout"/></svg>Close the sessions</button></li>
    </ul>
    <ul>
      <li><button type="button"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#player-pause"/></svg>Suspend the account</button></li>
      <li><button class="menu-danger" type="button" command="show-modal" commandfor="more-delete"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#trash"/></svg>Delete the account</button></li>
    </ul>
  </div>
</div>

<dialog class="dialog" id="more-delete" aria-labelledby="more-delete-title" aria-describedby="more-delete-text">
  <form method="post" novalidate>
    <h2 id="more-delete-title">Delete the account of Sacha Morel?</h2>
    <p id="more-delete-text">Their access and their keys will be erased. This cannot be undone.</p>
    <div class="field">
      <label for="more-delete-name">Type “Sacha Morel” to confirm</label>
      <input class="input" id="more-delete-name" name="name" autocomplete="off" required>
    </div>
    <div class="actions">
      <button class="btn btn-quiet" type="button" command="close" commandfor="more-delete">Keep the account</button>
      <button class="btn btn-danger" type="submit" data-busy="Deleting">Delete the account</button>
    </div>
  </form>
</dialog>
```

## Variants and states

**In a table row.** A "⋯" button takes the last cell, always visible. On a narrow screen, it moves to the top right of the block.

**Unavailable action.** It stays in the menu, with its reason in a `<small>`, as on the first row.

```html
<div class="table">
  <table>
    <caption class="visually-hidden">Groups and their actions</caption>
    <thead>
      <tr><th scope="col">Name</th><th scope="col">Created</th><th scope="col" class="table-menu"><span class="visually-hidden">Actions</span></th></tr>
    </thead>
    <tbody>
      <tr>
        <th scope="row"><a href="#example">Administration</a></th>
        <td data-label="Created"><time datetime="2025-01-12">Jan 12, 2025</time></td>
        <td class="table-menu">
          <button class="btn btn-quiet btn-icon" type="button" id="group-admin-open" popovertarget="group-admin" aria-label="Actions on Administration"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#dots"/></svg></button>
          <div class="menu" id="group-admin" popover>
            <ul>
              <li><a href="#example" autofocus><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users-group"/></svg>Edit the members</a></li>
              <li><button type="button"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>Duplicate the group</button></li>
            </ul>
            <ul>
              <li><button class="menu-danger" type="button" aria-disabled="true"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#trash"/></svg>Delete the group<small>Always needed to manage this space</small></button></li>
            </ul>
          </div>
        </td>
      </tr>
      <tr>
        <th scope="row"><a href="#example">Media</a></th>
        <td data-label="Created"><time datetime="2026-06-19">Jun 19, 2026</time></td>
        <td class="table-menu">
          <button class="btn btn-quiet btn-icon" type="button" id="group-media-open" popovertarget="group-media" aria-label="Actions on Media"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#dots"/></svg></button>
          <div class="menu" id="group-media" popover>
            <ul>
              <li><a href="#example" autofocus><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users-group"/></svg>Edit the members</a></li>
              <li><button type="button"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>Duplicate the group</button></li>
            </ul>
            <ul>
              <li><button class="menu-danger" type="button"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#trash"/></svg>Delete the group</button></li>
            </ul>
          </div>
        </td>
      </tr>
    </tbody>
  </table>
</div>
```

## Contract

| Class or attribute | Role |
|---|---|
| `<div class="menu" id="…" popover>` | Required, right after its button. The `id` is unique in the page. |
| `popovertarget="…"` | Required, on the [button](btn.md) that opens, with the `id` of the menu. The browser announces whether it is open: no `aria-expanded` to write. |
| Button that opens | "More actions" followed by `chevron-down`, or `btn-quiet btn-icon` with `dots` and an `aria-label` in a row. |
| `<ul>` | Required. One list for each family of actions: a hairline separates two lists. |
| `<li>` | Holds a single `<button>`, which acts, or a single `<a>`, which leads to a page. |
| `<svg class="icon">` | Required, first child of each action. |
| `autofocus` | Required on the first action, and on that one only. The focus goes there on opening. |
| `menu-danger` | Action that cannot be undone: red text and icon, or gray if it is unavailable. |
| `aria-disabled="true"` | Unavailable action, with `type="button"` and its reason in a `<small>`, after the label. |
| `table-menu` | Last cell of each row of the [table](table.md), header included. |
| `command`, `commandfor` | On an action that opens a [dialog](dialog.md). The `<dialog>` is outside the menu, otherwise it would stay hidden with it. |

No `role="menu"`: it would promise keys that this menu does not have. No `data-busy` on an action: the menu closes at once.

The menu goes under its button, or above when there is no room. On a screen too short for both, it covers its button. In a browser from before 2026, it opens in the middle of the screen.

## Rules

| Rule | | Check |
|---|---|---|
| **MEN-01** | Two to seven actions. A single action is a button. | `check.py`, review |
| **MEN-02** | Each action has an icon, different from the others in the menu, and the same everywhere in the application. | `check.py`, review |
| **MEN-03** | Label = verb + object, like a button (BTN-02). | review |
| **MEN-04** | On a page about one thing, the most common action stays a button, next to the menu. | review |
| **MEN-05** | Actions that disturb or cannot be undone come last, after a hairline. Only an action that cannot be undone is red (`menu-danger`): a suspension is not. | review |
| **MEN-06** | In a table, the same actions in the same order on every row. An impossible action stays, with its reason. | review |
| **MEN-07** | Acting closes the menu. An unavailable action leaves it open. | test |
| **MEN-08** | Escape closes, and the focus goes back to the button. | test |

## Keyboard and screen readers

Enter or Space opens the menu, and the focus goes to the first action. Tab moves to the next one; after the last, the menu closes and the focus goes on in the page. The arrow keys do nothing. The reason of an unavailable action is read with its label.

The result of an action shows in the page or is announced in a `role="status"` area already there: the menu itself is gone.

## Without JavaScript, with htmx

The browser opens and closes the menu without a script. `brume.js` also closes it after an action, when the focus leaves it and when the person leaves the page. In HTML inserted later, everything works with nothing to set.

To act without a script, an action is a `<button type="submit">` tied to a form by `form="…"`, or a link. The server refuses an unavailable action.

The focus goes back to the button of the menu. If the answer replaces this button, with the whole table for example, give it a stable `id`, otherwise the focus is lost.

If the answer removes the row, its button goes with it: put the focus on the title of the page or of the section, with `tabindex="-1" autofocus`.
