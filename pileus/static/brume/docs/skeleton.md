# Skeleton

Hold the place of what is about to arrive, so that the page stays still.

- **Use it** when a part of the page arrives after the rest, the first time it shows: a table, a list, a text.
- **Use something else** for a value or a single line (the [spinner](spinner.md) alone). When the part already has a content, keep the old one: a [table](table.md) turns its rows gray.

## Example

The sentence says what is arriving, the skeleton shows its shape. Both only appear after one second, but their room is taken from the start.

```html
<div class="results"><p class="spinner" role="status">Loading sign-ins</p></div>
<div class="table table-plain skeleton" aria-hidden="true">
  <table>
    <thead>
      <tr><th scope="col">Application</th><th scope="col">Device</th><th scope="col">Date</th></tr>
    </thead>
    <tbody>
      <tr><th scope="row"></th><td></td><td></td></tr>
      <tr><th scope="row"></th><td></td><td></td></tr>
      <tr><th scope="row"></th><td></td><td></td></tr>
    </tbody>
  </table>
</div>
<a class="no-script" href="?visits">See the sign-ins</a>
```

## Variants

It is always the HTML of what is about to arrive, emptied of its text: each empty element draws a line.

**Two levels of text.**

```html
<div class="results"><p class="spinner" role="status">Loading people</p></div>
<div class="table skeleton" aria-hidden="true">
  <table>
    <thead>
      <tr><th scope="col">Name</th><th scope="col">Last sign-in</th></tr>
    </thead>
    <tbody>
      <tr><th scope="row"><a></a><small></small></th><td></td></tr>
      <tr><th scope="row"><a></a><small></small></th><td></td></tr>
    </tbody>
  </table>
</div>
<a class="no-script" href="?people">See the people</a>
```

**A text.**

```html
<div class="results"><p class="spinner" role="status">Loading the summary</p></div>
<div class="skeleton" aria-hidden="true"><p></p><p></p><p></p></div>
<a class="no-script" href="?summary">Read the summary</a>
```

## Contract

| Class or attribute | Role |
|---|---|
| `skeleton` | Required, on the element that will be replaced, with its own classes. |
| `aria-hidden="true"` | Required. The skeleton says nothing to a screen reader. |
| Empty elements | `<td></td>`, without a space or a line break: an element that holds a space draws nothing. |
| `<p class="spinner" role="status">` | Required, right before, in a `<div class="results">`: the [spinner](spinner.md), in place of the count. |
| `no-script` | A link to the same thing, for those who have no script. |

The skeleton holds no link with an address, no field and no button: the keyboard would stop there. The header of a table is therefore plain text, even if its columns can be sorted.

## Rules

| Rule | | Check |
|---|---|---|
| **ATT-03** | The skeleton only serves the first time the part shows. | review |
| **ATT-07** | As many rows as what is about to arrive, if it is known. Otherwise three, and this part goes at the bottom of the page, where it pushes nothing. | review |
| **ATT-08** | It is still: the ring is what says that things move forward. | review |
| **ATT-09** | Never without its sentence: the gray is too pale to carry the information alone. | review |

## Without JavaScript, with htmx

Without a script, the sentence and the skeleton are hidden, and the link takes their place.

With htmx, the part loads after the page. The failure is there in advance, as for the [spinner](spinner.md#variants-and-states).

```html
<div id="visits" hx-get="/people/camille/visits" hx-trigger="load">
  <div class="results"><p class="spinner" role="status">Loading sign-ins</p></div>
  <div class="table table-plain skeleton" aria-hidden="true">…</div>
  <div class="empty" role="alert" data-failed hidden>
    <h3>The sign-ins cannot be shown</h3>
    <p>The server did not respond. The rest of the page is up to date.</p>
    <a class="btn" href="?">Try again</a>
  </div>
  <a class="no-script" href="?visits">See the sign-ins</a>
</div>
```

The answer holds the count and the table, or the empty state.
