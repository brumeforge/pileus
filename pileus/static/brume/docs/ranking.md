# Ranking

Say what weighs the most, in order.

- **Use it** for the first five to eight of a list: the slowest pages, the largest folders.
- **Use something else** when the parts make a whole ([share of a total](share.md)), or to sort, search or act ([table](table.md)).

The bars are drawn by `charts.js`, to load as for a [chart](chart.md).

## Example

```html
<table class="ranking">
  <caption class="visually-hidden">The slowest pages</caption>
  <tbody>
    <tr><th scope="row"><a href="?page=search">Search in the albums</a></th><td><data class="number" value="1840" data-unit="millisecond">1,840 ms</data></td></tr>
    <tr><th scope="row"><a href="?page=import">Import of a shared folder</a></th><td><data class="number" value="1310" data-unit="millisecond">1,310 ms</data></td></tr>
    <tr><th scope="row"><a href="?page=preview">Preview of a document</a></th><td><data class="number" value="640" data-unit="millisecond">640 ms</data></td></tr>
    <tr><th scope="row"><a href="?page=messages">List of messages</a></th><td><data class="number" value="285" data-unit="millisecond">285 ms</data></td></tr>
    <tr><th scope="row"><a href="?page=home">Home</a></th><td><data class="number" value="120" data-unit="millisecond">120 ms</data></td></tr>
  </tbody>
</table>
```

## Variants

**With a note on each row.** One more column, in gray, with its title. The titles of the two other columns are read without being seen.

```html
<table class="ranking">
  <caption class="visually-hidden">Expenses by category</caption>
  <thead>
    <tr>
      <th scope="col"><span class="visually-hidden">Category</span></th>
      <th scope="col"><span class="visually-hidden">Amount</span></th>
      <th scope="col" class="ranking-note">Versus 2025</th>
    </tr>
  </thead>
  <tbody>
    <tr><th scope="row">Groceries</th><td><data class="number" value="6890" data-currency="EUR">€6,890</data></td><td class="ranking-note"><data class="number" value="6" data-unit="percent" data-sign>+6%</data></td></tr>
    <tr><th scope="row">Housing and energy</th><td><data class="number" value="5460" data-currency="EUR">€5,460</data></td><td class="ranking-note"><data class="number" value="-4" data-unit="percent">−4%</data></td></tr>
    <tr><th scope="row">Leisure and vacations</th><td><data class="number" value="3120" data-currency="EUR">€3,120</data></td><td class="ranking-note"><data class="number" value="27" data-unit="percent" data-sign>+27%</data></td></tr>
    <tr><th scope="row">Transportation</th><td><data class="number" value="2480" data-currency="EUR">€2,480</data></td><td class="ranking-note"><data class="number" value="9" data-unit="percent" data-sign>+9%</data></td></tr>
  </tbody>
</table>
```

## Contract

| Class or attribute | Role |
|---|---|
| `<table class="ranking">` | Required. Alone, or after its title, in an element that takes the full width. |
| `<caption class="visually-hidden">` | Required. Names the table. The visible title is above. |
| `<th scope="row">` | Required. The name, with a link to the detail if there is one. |
| `<data class="number">` | Required, in the second cell: the [number or the amount](number.md), in ten characters at most. The bar has its length. |
| `data-value` | On a cell without a `<data>`, the older way: the number, with a point for decimals. The application then writes the text itself. |
| `ranking-note` | Optional, on a third column and its title. |

The column of names takes a third of the width, and up to half so that a long name of code is not cut. When room is short, the name goes above its bar.

## Rules

| Rule | | Check |
|---|---|---|
| **CLA-01** | From the largest to the smallest. | review |
| **CLA-02** | Eight rows at most, then a [link](link.md) to the whole list. | `check.py`, review |
| **CLA-03** | The longest bar is the one of the first row; the others are on the same scale, which starts at zero. | test |
| **CLA-04** | A single color: the length is enough. | test |
| **CLA-05** | A negative amount has no bar. If there are several, use a bar [chart](chart.md). | test |

## Common mistakes

```html
<!-- Wrong: with a comma, the value is not a number, and no bar is right -->
<td><data class="number" value="1,840" data-unit="millisecond">1,840 ms</data></td>

<!-- Right -->
<td><data class="number" value="1840" data-unit="millisecond">1,840 ms</data></td>
```

## Without JavaScript, with htmx

Without a script, the names and the amounts are read without a bar. A response replaces the whole table.
