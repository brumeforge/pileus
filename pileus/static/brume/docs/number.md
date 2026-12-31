# Number and amount

Write a number, a price or a measure the way the person is used to.

- **Use it** for every number that a person reads: alone, in a sentence, in a [table](table.md), a [key figure](figures.md), a [quota](quota.md) or a [chart](chart.md).
- **Use something else** for what is not a quantity: a year, a phone number, a reference, a version. Write it as plain text.

The application gives the value, `brume.js` writes it for the language and the country of the person. Nothing is converted: an amount keeps its currency.

## Example

```html
<p>The trip cost <data class="number" value="1245.50" data-currency="EUR">€1,245.50</data>.</p>
```

The text is the one of the server. It is read as it is without a script.

## The same HTML for each person

`lang` says for whom to write. On a real page, it is on `<html>`.

```html
<dl class="facts">
  <div><dt>United States</dt><dd lang="en-US"><data class="number" value="1245.50" data-currency="EUR">€1,245.50</data></dd></div>
  <div><dt>United Kingdom</dt><dd lang="en-GB"><data class="number" value="1245.50" data-currency="EUR">€1,245.50</data></dd></div>
  <div><dt>France</dt><dd lang="fr-FR"><data class="number" value="1245.50" data-currency="EUR">1 245,50 €</data></dd></div>
  <div><dt>Germany</dt><dd lang="de-DE"><data class="number" value="1245.50" data-currency="EUR">1.245,50 €</data></dd></div>
</dl>
```

## Variants

```html
<dl class="facts">
  <div><dt>Number</dt><dd><data class="number" value="1245853">1,245,853</data></dd></div>
  <div><dt>Amount</dt><dd><data class="number" value="1190" data-currency="EUR">€1,190</data></dd></div>
  <div><dt>Other currency</dt><dd><data class="number" value="1245.50" data-currency="CAD">CA$1,245.50</data></dd></div>
  <div><dt>Negative amount</dt><dd><data class="number" value="-128.75" data-currency="EUR">−€128.75</data></dd></div>
  <div><dt>Percentage</dt><dd><data class="number" value="43.5" data-unit="percent">43.5%</data></dd></div>
  <div><dt>Measure</dt><dd><data class="number" value="1293" data-unit="gigabyte">1,293 GB</data></dd></div>
  <div><dt>Measure with a unit of its own</dt><dd><data class="number" value="1840" data-unit="req/s">1,840 req/s</data></dd></div>
  <div><dt>Range</dt><dd><data class="number" value="10" data-to="20" data-currency="EUR">€10 – €20</data></dd></div>
</dl>
```

**A difference.** `data-sign` writes the plus sign too. Zero has no sign.

```html
<p><data class="number" value="230" data-currency="EUR" data-sign>+€230</data> compared with November, <data class="number" value="-4" data-unit="percent" data-sign>−4%</data> over the year.</p>
```

**Shortened.** `data-compact` rounds a large number. `data-compact="3"` keeps three digits.

```html
<p>About <data class="number" value="1245853" data-compact>1.2M</data> requests, or <data class="number" value="1245853" data-compact="3">1.25M</data>.</p>
```

**In a table.** `number` on the cell aligns the column, `number` on the `<data>` writes the value.

```html
<div class="table">
  <table>
    <caption class="visually-hidden">Expenses</caption>
    <thead>
      <tr><th scope="col">Expense</th><th scope="col" class="number">Amount</th></tr>
    </thead>
    <tbody>
      <tr><th scope="row">Rent</th><td class="number" data-label="Amount:"><data class="number" value="980.00" data-currency="EUR">€980.00</data></td></tr>
      <tr><th scope="row">Hotel in Boston</th><td class="number" data-label="Amount:"><data class="number" value="1245.50" data-currency="USD">$1,245.50</data></td></tr>
      <tr><th scope="row">Refund</th><td class="number" data-label="Amount:"><data class="number" value="-128.75" data-currency="EUR">−€128.75</data></td></tr>
    </tbody>
  </table>
</div>
```

## Language and country

One rule, for numbers and for the [date](date.md) field:

1. A `lang` that says the country wins. This is where the application writes the profile of the person: `<html lang="en-GB">`.
2. Otherwise, the country is the one of the browser, for this language: a page in `en` read in a browser set to `en-GB` is written for the United Kingdom.
3. Otherwise, the language of the page alone.

The closest `lang` counts: a passage in another language writes its numbers in that language.

The server writes the text for the language of the page. When it knows the country too, the script has nothing to change.

## Contract

| Class or attribute | Role |
|---|---|
| `<data class="number">` | Required. Without `class="number"`, the script leaves a `<data>` alone. |
| `value` | Required. The number, with a point for decimals and nothing else: `1245.50`. Its decimals are shown: `1190` gives 1,190, `1190.00` gives 1,190.00. An amount with decimals always has those of its currency: `1245.5` gives €1,245.50. A smaller price keeps its own: `0.0035` gives €0.0035. |
| Text | Required. The same number, written by the server. |
| `data-currency` | Makes it an amount. The code of the currency, in three letters: `EUR`, `USD`, `CHF`. |
| `data-unit` | Makes it a measure: `percent`, `gigabyte`, `millisecond`, `kilometer-per-hour`… These [names](https://tc39.es/ecma402/#table-sanctioned-single-unit-identifiers) are translated: "GB" becomes "Go" in French. Any other text is written after the number as it is. |
| `data-sign` | A difference: with its sign, plus or minus. |
| `data-compact` | Shortened: "1.2M". `data-compact="3"` keeps three digits: "1.25M". |
| `data-to` | A range: its end, written like `value`. |

A number never breaks over two lines. A value that is not a number leaves the text as it is.

## Rules

| Rule | | Check |
|---|---|---|
| **NUM-01** | The same value is written the same way everywhere on the page, charts included. | test |
| **NUM-02** | The currency is the one of the amount, never the one of the person. | test |
| **NUM-03** | The amounts of a column have the same number of decimals: `980.00` next to `1245.50`, not `980`. | review |
| **NUM-04** | A shortened number is for a glance: the exact one is at hand, in a table or on the page of the item. | review |
| **NUM-05** | A percentage is written as it is read: `value="43.5"`, not `0.435`. | review |
| **NUM-06** | A negative amount is not red: its sign is enough. Red says that something is wrong. | review |

## Common mistakes

```html
<!-- Wrong: the value is already written for someone -->
<data class="number" value="1,245.50" data-currency="EUR">€1,245.50</data>

<!-- Wrong: the currency is outside, on the side of one language only -->
€<data class="number" value="1245.50">1,245.50</data>

<!-- Right -->
<data class="number" value="1245.50" data-currency="EUR">€1,245.50</data>
```

## Without JavaScript, with htmx

Without a script, the text of the server stays. Write it for the language of the page, so that the script changes as little as possible. A fragment inserted by htmx is written the same way, with nothing to set. Code of your own that inserts a number, or changes its `value`, then dispatches `htmx:after:swap` on `document`.
