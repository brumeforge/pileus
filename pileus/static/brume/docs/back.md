# Back link

Go up from an item to the list it comes from.

- **Use it** as the first line of the content, above the title, on a page one level below an entry of the [menu](nav.md).
- **Use something else** from two levels below the menu ([breadcrumb](breadcrumb.md)), or to give up on a form (the "Cancel" button). On a page of the menu, put nothing: the menu is enough.

## Example

```html
<a class="back" href="#example">
  <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#arrow-left"/></svg>
  Back to people
</a>
```

## Contract

| Class or attribute | Role |
|---|---|
| `<a class="back">` | Required. A link, not a button: it leads to an address. |
| `href` | The address of the list, with its filters and its page if the application knows them. No `history.back()`: people can reach the item from a link they received. |
| `arrow-left` icon | Required, with `aria-hidden="true"`. |

## Rules

| Rule | | Check |
|---|---|---|
| **NAV-02** | The page of an item has a back link with a name, not a second menu. The label says where it leads: "Back to people", never "Back" alone. | `check.py`, review |
| **NAV-07** | A single back link per page, before the `<h1>`. | `check.py`, review |
