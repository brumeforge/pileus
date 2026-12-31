# Share of a total

Show how a total is divided.

- **Use it** for two to five parts of the same whole: the traffic by service, the expenses by person.
- **Use something else** when there are more parts, or when they do not make a whole ([ranking](ranking.md)), or for a place that fills up ([quota](quota.md)).

The strip is drawn by `charts.js`, to load as for a [chart](chart.md).

## Example

```html
<table class="share">
  <caption class="visually-hidden">Traffic of each service</caption>
  <tbody>
    <tr data-series="1"><th scope="row">Photos</th><td><data class="number" value="1293" data-unit="gigabyte">1,293 GB</data></td><td><data class="number" value="43" data-unit="percent">43%</data></td></tr>
    <tr data-series="2"><th scope="row">Documents</th><td><data class="number" value="768" data-unit="gigabyte">768 GB</data></td><td><data class="number" value="25" data-unit="percent">25%</data></td></tr>
    <tr data-series="3"><th scope="row">Mail</th><td><data class="number" value="503" data-unit="gigabyte">503 GB</data></td><td><data class="number" value="17" data-unit="percent">17%</data></td></tr>
    <tr data-series="4"><th scope="row">Music</th><td><data class="number" value="266" data-unit="gigabyte">266 GB</data></td><td><data class="number" value="9" data-unit="percent">9%</data></td></tr>
    <tr data-series="other"><th scope="row">Other</th><td><data class="number" value="209" data-unit="gigabyte">209 GB</data></td><td><data class="number" value="7" data-unit="percent">7%</data></td></tr>
  </tbody>
</table>
```

## Contract

| Class or attribute | Role |
|---|---|
| `<table class="share">` | Required. |
| `<caption class="visually-hidden">` | Required. Names the table. The visible title and the total are above. |
| `data-series` | Required, on each row: `1` to `4`, or `other`. The same value as in the [charts](chart.md) nearby. |
| `<data class="number">` | Required, in the second cell: the [number or the amount](number.md). The strip has its proportions. |
| Third cell | The share, in percent, written the same way. |
| `data-value` | On a second cell without a `<data>`, the older way: the number, with a point for decimals. |

## Rules

| Rule | | Check |
|---|---|---|
| **REP-01** | Four named parts at most, then "Other", in gray and last. | `check.py`, review |
| **REP-02** | From the largest to the smallest, except "Other". | review |
| **REP-03** | The amount and the percentage are written: the color only connects them to the strip. | review |
| **REP-04** | The strip follows the order, the colors and the proportions of the table. | test |

## Without JavaScript, with htmx

Without a script, the table is read without the strip. A response replaces the element that contains the table, not the table alone: the strip is just before it.
