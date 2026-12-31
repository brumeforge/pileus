# Key figures

Say where things stand in a few numbers, before any chart.

- **Use it** at the top of a [dashboard](board.md) or of the page of an item: two to five numbers, each with what is needed to judge it.
- **Use something else** to describe a thing ([fact list](facts.md)), or to show a change over time ([chart](chart.md)).

## Example

```html
<div class="figures">
  <div>
    <span>Requests</span>
    <strong><data class="number" value="1245853">1,245,853</data></strong>
    <small><b><data class="number" value="12" data-unit="percent" data-sign>+12%</data></b> compared with last quarter</small>
  </div>
  <div>
    <span>Failed</span>
    <strong><data class="number" value="3935">3,935</data></strong>
    <small><b><data class="number" value="0.32" data-unit="percent">0.32%</data></b> of requests</small>
  </div>
  <div>
    <span>Response time</span>
    <strong><data class="number" value="216" data-unit="millisecond">216 ms</data></strong>
    <small><b class="figures-bad">1 day</b> above the target</small>
  </div>
  <div>
    <span>People per day</span>
    <strong><data class="number" value="53">53</data></strong>
    <small>out of 93 accounts</small>
  </div>
</div>
```

## Variants and states

**With a trend.** A line in the room of a word, drawn by `charts.js`, to load as for a [chart](chart.md). When room is short, it goes away and the number stays.

```html
<div class="figures">
  <div>
    <span>Spent in December</span>
    <strong><data class="number" value="1190" data-currency="EUR">€1,190</data></strong>
    <span data-trend="1610 1545 1390 1322 1348 1405 2060 1985 1475 1366 1420 1190"></span>
    <small>the month is not over</small>
  </div>
  <div>
    <span>Left in December</span>
    <strong><data class="number" value="715" data-currency="EUR">€715</data></strong>
    <span data-trend="295 360 515 583 557 500 -155 -80 430 539 485 715"></span>
    <small><b><data class="number" value="230" data-currency="EUR" data-sign>+€230</data></b> compared with November</small>
  </div>
</div>
```

**A trend in a table.** Which way each row is going.

```html
<div class="table">
  <table>
    <caption class="visually-hidden">Expenses by category</caption>
    <thead>
      <tr><th scope="col">Category</th><th scope="col">Over the year</th><th scope="col" class="number">December</th></tr>
    </thead>
    <tbody>
      <tr><th scope="row">Groceries</th><td data-label="Over the year:"><span data-trend="540 565 552 571 590 560 548 530 575 588 601 512"></span></td><td class="number" data-label="December:"><data class="number" value="512" data-currency="EUR">€512</data></td></tr>
      <tr><th scope="row">Energy</th><td data-label="Over the year:"><span data-trend="310 295 240 180 120 90 85 88 110 160 230 290"></span></td><td class="number" data-label="December:"><data class="number" value="290" data-currency="EUR">€290</data></td></tr>
    </tbody>
  </table>
</div>
```

**A number that leads to its detail.** An `<a>` in place of the `<div>`.

```html
<div class="figures">
  <a href="?state=failed"><span>Failed backups</span><strong><data class="number" value="2">2</data></strong><small>since yesterday</small></a>
  <a href="?state=late"><span>Late backups</span><strong><data class="number" value="0">0</data></strong><small>out of 14 scheduled</small></a>
</div>
```

**Updating.** The numbers fade, and the first `<small>` says what is under way. With htmx, nothing of this is written by hand: see [below](#without-javascript-with-htmx).

```html
<div class="htmx-request">
  <div class="figures">
    <div><span>Requests</span><strong><data class="number" value="1245853">1,245,853</data></strong><small role="status" data-busy="Updating"><span class="spinner">Updating</span></small></div>
    <div><span>Failed</span><strong><data class="number" value="3935">3,935</data></strong><small><b><data class="number" value="0.32" data-unit="percent">0.32%</data></b> of requests</small></div>
  </div>
</div>
```

## Contract

| Class or attribute | Role |
|---|---|
| `<div class="figures">` | Required. One `<div>`, or one `<a>`, per number. |
| `<span>`, first child | Required. The name of the number. |
| `<strong>` | Required. The [number or the amount](number.md), with its unit. On a phone, a cell holds about twelve characters: leave out the cents, or shorten with `data-compact`. |
| `<small>` | Required. What is needed to judge: a comparison, a share, a target. `<b>` for what matters. |
| `figures-bad` | On the `<b>` of a number that calls for action. |
| `data-trend` | Optional, on an empty `<span>`, after the `<strong>` or in the cell of a table: numbers separated by spaces, with a point for decimals, from the oldest to the most recent. |

## Rules

| Rule | | Check |
|---|---|---|
| **CHI-01** | A number never comes alone: under it, what is needed to judge it. | `check.py`, review |
| **CHI-02** | The comparison says with what: "compared with last quarter". | review |
| **CHI-03** | A rise is neither green nor red: only an anomaly takes a color. | review |
| **CHI-04** | These numbers are not tabs: they do not change what the page shows. | review |
| **CHI-05** | A trend goes with a written number. Its scale does not start at zero: it gives the direction, not the size. | review |

## Without JavaScript, with htmx

Everything can be read without a script, except the trend. During an update, the numbers fade after one second if `hx-indicator` points to what contains them. `data-busy`, on the first `<small>`, gives the sentence of the [wait](spinner.md).
