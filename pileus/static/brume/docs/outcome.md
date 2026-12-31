# Outcome

Say in its place what a thing has become, and let one take it back.

- **Use it** when an action makes a line of a list or of a table go, or when it fails: the answer shows where the press was.
- **Use something else** when the line stays and shows its new state (nothing more to say), when what was acted on is no longer on the screen ([notification](notification.md)), for the whole page ([message](message.md)), or while the press is awaited (the `data-busy` of the [button](btn.md)).

## Example

The line that was archived leaves its place, dashed, until the next visit. The action that takes it back is in the line itself.

```html
<ul class="rows">
  <li>
    <div><strong>Shadow box for a christening gown</strong><p>Order 2429, Priya Raman</p></div>
    <form method="post"><button class="btn" type="submit" data-busy="Archiving">Archive<span class="visually-hidden"> order 2429</span></button></form>
  </li>
  <li class="outcome" tabindex="-1">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#check"/></svg>
    <div><strong>Order 2421 is archived</strong><p>Concert poster, black box frame</p></div>
    <form method="post"><button class="btn" type="submit" data-busy="Undoing">Undo<span class="visually-hidden"> the archiving of order 2421</span></button></form>
  </li>
</ul>
```

## Variants and states

**Nothing to take back**: no action.

```html
<ul class="rows">
  <li class="outcome" tabindex="-1">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#check"/></svg>
    <div><strong>Chrome on the workshop kiosk is signed out</strong><p>Its next user will need a password.</p></div>
  </li>
</ul>
```

**In error.** The thing is still there: no dashes. It keeps its line, which says what failed.

```html
<ul class="rows">
  <li class="outcome outcome-danger" tabindex="-1">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
    <div><strong>Safari on iPhone is still signed in</strong><p>The server did not answer.</p></div>
    <form method="post"><button class="btn" type="submit" data-busy="Signing out">Try again<span class="visually-hidden"> to sign out Safari on iPhone</span></button></form>
  </li>
</ul>
```

**In a [table](table.md)**, one cell takes the whole row.

```html
<div class="table">
  <table>
    <caption class="visually-hidden">Orders</caption>
    <thead>
      <tr><th scope="col">Order</th><th scope="col">Due</th><th scope="col" class="number">Total</th></tr>
    </thead>
    <tbody>
      <tr>
        <th scope="row">Rose plate in walnut, museum glass</th>
        <td data-label="Due">Tue, Jan 5</td>
        <td class="number" data-label="Total"><data class="number" value="294.55" data-currency="USD">$294.55</data></td>
      </tr>
      <tr>
        <td colspan="3">
          <div class="outcome" tabindex="-1">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#check"/></svg>
            <div><strong>Order 2426 is archived</strong><p>Set of 14 class photographs, 1952 to 1965, for the Alder Street School reunion</p></div>
            <form method="post"><button class="btn" type="submit" data-busy="Undoing">Undo<span class="visually-hidden"> the archiving of order 2426</span></button></form>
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
| `outcome` | Required: on the `<li>` of a [row list](rows.md), or on a `<div>` alone in the cell that takes the row of a [table](table.md). |
| `outcome-danger` | What was asked has failed. |
| `<svg class="icon" aria-hidden="true">` | Required, first: `check`, or `alert-circle` in error. |
| `<div>` | Required, right after the icon: a `<strong>` that says what happened and to what, then a `<p>` if needed. |
| `<button>`, `<a class="btn">` or `<form>` | Optional, last. Only one. |
| `tabindex="-1"` | Required, to receive the focus of the button that is gone. |

## Rules

| Rule | | Check |
|---|---|---|
| **OUT-01** | The line names the thing: "Order 2421 is archived", not "Archived". | `check.py`, review |
| **OUT-02** | "Undo" is offered only when everything comes back as it was. | review |
| **OUT-03** | One action at most. | `check.py` |
| **OUT-04** | It stays until the page is left. Nothing makes it go sooner. | review |
| **OUT-05** | No notification for the same news. | review |

## Keyboard and screen readers

The pressed button is gone: the outcome takes the focus, with `autofocus` on what comes from the server, and is read. Tab then goes to its action. When the action brings the line back, its first button has `autofocus` in turn.

No announced area around it: it would be read twice.

## Without JavaScript, with htmx

Without a script, the next page shows the list with the outcome in it, once.

With htmx, the answer takes the place of the line:

```html
<li class="outcome" tabindex="-1" autofocus>…</li>
```
