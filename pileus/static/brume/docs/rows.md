# Row list

Show a few items, each with its own actions.

- **Use it** for what a person owns or sets up: passkeys, devices, addresses.
- **Use something else** as soon as people compare, sort, select several items or change pages: a [table](table.md).

## Example

```html
<ul class="rows">
  <li>
    <div>
      <strong>Office computer</strong>
      <p>Added on October 3, 2026, used today at 9:12 AM</p>
    </div>
    <div class="actions">
      <button class="btn" type="button">Rename<span class="visually-hidden"> Office computer</span></button>
      <button class="btn" type="button">Remove<span class="visually-hidden"> Office computer</span></button>
    </div>
  </li>
  <li>
    <div>
      <strong>Spare key kept in the drawer of the entrance hall</strong> <span class="badge badge-warning">To check</span>
      <p>Added on March 8, 2025, never used</p>
    </div>
    <div class="actions">
      <button class="btn" type="button">Rename<span class="visually-hidden"> Spare key kept in the drawer of the entrance hall</span></button>
      <button class="btn" type="button">Remove<span class="visually-hidden"> Spare key kept in the drawer of the entrance hall</span></button>
    </div>
  </li>
</ul>
```

## Variants

**With an avatar and a link.** The name leads to the page of the item. The detail and the actions are optional.

```html
<ul class="rows">
  <li>
    <div>
      <span class="avatar avatar-group" aria-hidden="true">F</span>
      <strong><a href="#example">Family</a></strong>
    </div>
  </li>
  <li>
    <div>
      <span class="avatar avatar-group" aria-hidden="true">HA</span>
      <strong><a href="#example">Harbor Association</a></strong>
    </div>
  </li>
</ul>
```

## Contract

| Class or attribute | Role |
|---|---|
| `<ul class="rows">` | Required. One `<li>` per item. |
| `<div>`, first child | Required. The text of the row. |
| `avatar` | Optional, before the name. The [avatar](avatar.md) of a person or a group. |
| `<strong>` | Required. The name, which can hold a link to the page of the item. A [badge](badge.md) can follow it. |
| `<p>` | Optional. The detail, in gray. |
| `actions` | Optional. The [button group](actions.md) of the row. It goes under the text when room is short. |

## Rules

| Rule | | Check |
|---|---|---|
| **LIS-01** | Two actions per row at most. The others are on the page of the item. | `check.py`, review |
| **LIS-02** | The same actions, in the same order, on every row. | review |
| **LIS-03** | Each button repeats the full name of its item in a hidden text, for screen readers. | `check.py`, review |
| **LIS-04** | An action that removes or deletes is a normal button. The confirmation says the consequence. | review |
| **LIS-05** | No list without a row: show an [empty state](empty.md). | `check.py`, review |

## Without JavaScript, with htmx

Each action is a form or a link. When a response removes a row, its button goes with it: move the focus to the title of the section, with `tabindex="-1" autofocus`.
