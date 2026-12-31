# Chart

Show how a measure changes, spreads or compares over time.

- **Use it** when the shape matters more than each value: a rise, a peak, a dip, a habit.
- **Use something else** to look up an exact value ([table](table.md)), or for two or three numbers (a sentence).

The application writes a table. `charts.js` draws it, and "View as table" brings it back. It is separate from `brume.js`, so that only the pages with charts load it, after `brume.js`, which it needs:

```html
<script src="/static/brume/charts.min.js"></script>
```

## Example

Bars: how much, in each period. The parts of one total are stacked.

```html
<figure class="chart" data-chart="bars">
  <figcaption>
    <h3>Requests per day</h3>
    <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
  </figcaption>
  <div class="chart-table" role="region" tabindex="0" aria-label="Requests per day, as a table">
    <table>
      <thead>
        <tr><th scope="col">Day</th><th scope="col">Successful</th><th scope="col" data-series="fail">Failed</th></tr>
      </thead>
      <tbody>
        <tr><th scope="row" data-short="Dec 14"><a href="?day=2026-12-14">Monday, December 14</a></th><td><data class="number" value="15859">15,859</data></td><td><data class="number" value="31">31</data></td></tr>
        <tr><th scope="row" data-short="Dec 15"><a href="?day=2026-12-15">Tuesday, December 15</a></th><td><data class="number" value="16212">16,212</data></td><td><data class="number" value="28">28</data></td></tr>
        <tr><th scope="row" data-short="Dec 16"><a href="?day=2026-12-16">Wednesday, December 16</a></th><td><data class="number" value="14640">14,640</data></td><td><data class="number" value="340">340</data></td></tr>
        <tr><th scope="row" data-short="Dec 17"><a href="?day=2026-12-17">Thursday, December 17</a><small>Version 2.4</small></th><td><data class="number" value="12093">12,093</data></td><td><data class="number" value="1117">1,117</data></td></tr>
        <tr><th scope="row" data-short="Dec 18"><a href="?day=2026-12-18">Friday, December 18</a></th><td><data class="number" value="14425">14,425</data></td><td><data class="number" value="45">45</data></td></tr>
        <tr><th scope="row" data-short="Dec 19"><a href="?day=2026-12-19">Saturday, December 19</a></th><td><data class="number" value="10106">10,106</data></td><td><data class="number" value="14">14</data></td></tr>
        <tr><th scope="row" data-short="Dec 20"><a href="?day=2026-12-20">Sunday, December 20</a></th><td><data class="number" value="10632">10,632</data></td><td><data class="number" value="18">18</data></td></tr>
        <tr><th scope="row" data-short="Dec 21"><a href="?day=2026-12-21">Monday, December 21</a></th><td><data class="number" value="15610">15,610</data></td><td><data class="number" value="30">30</data></td></tr>
        <tr><th scope="row" data-short="Dec 22"><a href="?day=2026-12-22">Tuesday, December 22</a></th><td><data class="number" value="15894">15,894</data></td><td><data class="number" value="26">26</data></td></tr>
        <tr><th scope="row" data-short="Dec 23"><a href="?day=2026-12-23">Wednesday, December 23</a></th><td><data class="number" value="16777">16,777</data></td><td><data class="number" value="33">33</data></td></tr>
        <tr><th scope="row" data-short="Dec 24"><a href="?day=2026-12-24">Thursday, December 24</a></th><td><data class="number" value="13019">13,019</data></td><td><data class="number" value="21">21</data></td></tr>
        <tr><th scope="row" data-short="Dec 25"><a href="?day=2026-12-25">Friday, December 25</a></th><td><data class="number" value="8101">8,101</data></td><td><data class="number" value="9">9</data></td></tr>
        <tr><th scope="row" data-short="Dec 26"><a href="?day=2026-12-26">Saturday, December 26</a></th><td><data class="number" value="8248">8,248</data></td><td><data class="number" value="12">12</data></td></tr>
        <tr><th scope="row" data-short="Dec 27"><a href="?day=2026-12-27">Sunday, December 27</a></th><td><data class="number" value="9025">9,025</data></td><td><data class="number" value="15">15</data></td></tr>
        <tr data-partial><th scope="row" data-short="Dec 28"><a href="?day=2026-12-28">Monday, December 28 (in progress)</a></th><td><data class="number" value="6510">6,510</data></td><td><data class="number" value="10">10</data></td></tr>
      </tbody>
    </table>
  </div>
</figure>
```

## More examples

In other files. Open one only if you need what it shows:

- [Variants and states](chart-variants.md#variants-and-states): Lines; Next to the previous period; Negative values; Series that stand for a state; Several series, on the main chart; Distribution; Grid; Nothing to show, waiting, failure

## Contract

| Class or attribute | Role |
|---|---|
| `<figure class="chart">` | Required. `chart-tall` as well for the main chart and its neighbors on the same row. |
| `data-chart` | Required, except when there is nothing to draw. `bars`, `lines`, `histogram` or `heat`. |
| `<figcaption>` | Required. A title, `<h2>`, `<h3>` or `<h4>`, which also names the drawing. An optional `<p>` says more about the measure. |
| `data-chart-switch`, `hidden` | Required, on the "View as table" button: the text of the other state. The script shows the button. |
| `chart-table`, `role="region"`, `tabindex="0"`, `aria-label` | Required, around the table, which scrolls when it is long. |
| `<thead>` | One row only. The first cell names the periods, each of the next ones a series. The legend is made from it. |
| `data-series` | On the header of a series, what it stands for: `fail`, `warning`, `other`, `previous`, or `1` to `4` to keep its color from one chart to another. Without it, the colors follow the order. |
| `<data class="number">` | In each cell: a [number or an amount](number.md). The axis and the total above the tallest bar are written like the first one, with its currency or its unit. An empty cell: no measure. |
| `data-value` | On a cell without a `<data>`, the older way: the number, with a decimal point. The application then writes the text itself, and `data-unit` on the `<figure>` gives the unit of the axis, always after the number. |
| `data-short` | On the header of a row or a column: the short text of the axis. Empty: no text at that place. |
| `<small>` | In the header of a row: an event, marked with a vertical line. |
| `<a>` | In the header of a row: a click on the drawing leads there. |
| `data-partial` | On the row of an incomplete period: pale bar, dotted line. The header says it too. |
| `data-unit` | For a grid, the name of what is counted. |
| `data-limit`, `<caption>` | A target, and its text in the caption of the table: "Target: 400 ms". |
| `data-missing` | What to read for an empty cell. Required if there can be some. |
| `data-less`, `data-more` | For a grid: both ends of the scale. |

## Rules

| Rule | | Check |
|---|---|---|
| **GRA-01** | The title names the measure, and the period when it is a total: "Response time", "Requests per day". | review |
| **GRA-02** | Four series at most, then "Other", in gray. | `check.py`, review |
| **GRA-03** | A series keeps its color everywhere. Red and orange are reserved for failures and warnings. | review |
| **GRA-04** | The scale always starts from zero. A single scale per chart. | test |
| **GRA-05** | A missing measure is not a zero: the cell stays empty. | test |
| **GRA-06** | Bars show totals, lines show averages. The current day does not count in the average of its week or its month. | review |
| **GRA-07** | No pie chart: two close shares cannot be compared in it. Use a [share of a total](share.md). | review |
| **GRA-08** | The table holds everything that the drawing says. | test |
| **GRA-09** | The axis, the bars, the values and the table write an amount the same way. | test |

## Keyboard and screen readers

- The drawing is a single stop of the <kbd>Tab</kbd> key. The arrows go from one period to another, <kbd>Home</kbd> and <kbd>End</kbd> to both ends, <kbd>Esc</kbd> closes the values. <kbd>Enter</kbd> follows the link of the row; a click with <kbd>Ctrl</kbd> opens it in another tab.
- In a grid, the up and down arrows change the day.
- It is announced as a slider, with its title and, at each place, the period and all its values.
- With a finger, a touch shows the values without following the link, which is in the table.

## Without JavaScript, with htmx

Without a script, the table is read in the place of the drawing, at the same height.

A response replaces the whole `<figure>`, or what holds it. A chart that arrives after the page:

```html
<figure class="chart" hx-get="/charts/traffic" hx-trigger="load" hx-swap="outerHTML">
  <figcaption><h3>Traffic by service</h3></figcaption>
  <p class="spinner" role="status">Calculating the traffic</p>
  <div class="empty" role="alert" data-failed hidden>
    <h3>Traffic by service</h3>
    <p>The data could not be read.</p>
    <a class="btn" href="?">Try again</a>
  </div>
</figure>
```

For a chart that updates, `data-busy` on the `<p>` of the `<figcaption>` gives the sentence of the [wait](spinner.md), and the old drawing fades, after one second. `hx-indicator` targets the `<figure>`.
