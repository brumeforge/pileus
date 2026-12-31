# Empty state

Say why there is nothing to show, and offer a way out.

- **Use it** in place of a [table](table.md) or a [row list](rows.md), never inside.
- **Use something else** when only a part of the screen failed and the rest is still useful ([message](message.md)), or when the whole page is missing ([error page](error-page.md)).

## Example

Nothing yet: explain what it is for, and offer to start.

```html
<div class="empty">
  <h3>No groups</h3>
  <p>A group gives access to several applications at once.</p>
  <button class="btn" type="button">Create a group</button>
</div>
```

## Variants

**No results**: repeat the search, and give a way out of it.

```html
<div class="empty">
  <h3>No results for “picnik”</h3>
  <p>Check the spelling or remove the Family filter.</p>
  <a class="btn" href="?">Remove the filters</a>
</div>
```

**Failure**: say what happened and what is safe. With htmx, it is in the page in advance: see the [spinner](spinner.md#variants-and-states).

```html
<div class="empty">
  <h3>The log cannot be shown</h3>
  <p>The server did not respond. Nothing is lost.</p>
  <a class="btn" href="?">Try again</a>
</div>
```

## Contract

| Class or element | Role |
|---|---|
| `<div class="empty">` | Required. |
| A title | Required. `<h2>` or `<h3>` depending on the page: the look does not change. |
| `<p>` | Required. One or two sentences. |
| `btn` | Required. A single way out, button or link. |

## Rules

| Rule | | Check |
|---|---|---|
| **TAB-04** | Three different kinds of empty: nothing yet, no results, failure. Each one offers a way out. | review |
| **EMP-01** | No illustration, no icon. | `check.py`, review |
| **EMP-02** | No empty state while loading: nobody knows yet if there is nothing. | review |
| **EMP-03** | Without results, "Remove the filters" is in the empty state, and the [filters](filters.md) do not repeat it. | review |
