# Dashboard

Gather the charts of a subject, from summary to detail, under the same dates.

- **Use it** to follow an activity or a service: what is happening, then why.
- **Use something else** for a single chart (a simple [page layout](page.md)), or for things to act on ([table](table.md)).

## Example

One part: its title, its main chart and, beside it, what explains it.

```html
<h2>Activity</h2>
<div class="board" data-chart-together>
    <figure class="chart board-main" data-chart="bars">
      <figcaption>
        <h3>Requests per month</h3>
        <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
      </figcaption>
      <div class="chart-table" role="region" tabindex="0" aria-label="Requests per month, as a table">
        <table>
          <thead>
            <tr><th scope="col">Month</th><th scope="col">Successful</th><th scope="col" data-series="fail">Failed</th></tr>
          </thead>
          <tbody>
          <tr><th scope="row" data-short="October">October 2026</th><td><data class="number" value="434545">434,545</data></td><td><data class="number" value="952">952</data></td></tr>
          <tr><th scope="row" data-short="November">November 2026</th><td><data class="number" value="426110">426,110</data></td><td><data class="number" value="930">930</data></td></tr>
          <tr data-partial><th scope="row" data-short="December">December 2026 (in progress)<small>Version 2.4</small></th><td><data class="number" value="381263">381,263</data></td><td><data class="number" value="2053">2,053</data></td></tr>
          </tbody>
        </table>
      </div>
    </figure>
    <section class="board-side">
      <h3>Share of each service</h3>
      <p><data class="number" value="3039" data-unit="gigabyte">3,039 GB</data>, this quarter</p>
      <table class="share">
        <caption class="visually-hidden">Share of each service</caption>
        <tbody>
          <tr data-series="1"><th scope="row">Photos</th><td><data class="number" value="1293" data-unit="gigabyte">1,293 GB</data></td><td><data class="number" value="43" data-unit="percent">43%</data></td></tr>
          <tr data-series="2"><th scope="row">Documents</th><td><data class="number" value="768" data-unit="gigabyte">768 GB</data></td><td><data class="number" value="25" data-unit="percent">25%</data></td></tr>
          <tr data-series="3"><th scope="row">Mail</th><td><data class="number" value="503" data-unit="gigabyte">503 GB</data></td><td><data class="number" value="17" data-unit="percent">17%</data></td></tr>
          <tr data-series="4"><th scope="row">Music</th><td><data class="number" value="266" data-unit="gigabyte">266 GB</data></td><td><data class="number" value="9" data-unit="percent">9%</data></td></tr>
          <tr data-series="other"><th scope="row">Other</th><td><data class="number" value="209" data-unit="gigabyte">209 GB</data></td><td><data class="number" value="7" data-unit="percent">7%</data></td></tr>
        </tbody>
      </table>
    </section>
    <figure class="chart" data-chart="lines">
      <figcaption>
        <h3>Response time per month</h3>
        <p><data class="number" value="95" data-unit="percent">95%</data> of requests, on average</p>
        <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
      </figcaption>
      <div class="chart-table" role="region" tabindex="0" aria-label="Response time per month, as a table">
        <table>
          <thead>
            <tr><th scope="col">Month</th><th scope="col">Time</th></tr>
          </thead>
          <tbody>
          <tr><th scope="row" data-short="October">October 2026</th><td><data class="number" value="206" data-unit="millisecond">206 ms</data></td></tr>
          <tr><th scope="row" data-short="November">November 2026</th><td><data class="number" value="205" data-unit="millisecond">205 ms</data></td></tr>
          <tr data-partial><th scope="row" data-short="December">December 2026 (in progress)<small>Version 2.4</small></th><td><data class="number" value="240" data-unit="millisecond">240 ms</data></td></tr>
          </tbody>
        </table>
      </div>
    </figure>
    <figure class="chart" data-chart="lines">
      <figcaption>
        <h3>People signed in per month</h3>
        <p>Each day, on average</p>
        <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
      </figcaption>
      <div class="chart-table" role="region" tabindex="0" aria-label="People signed in per month, as a table">
        <table>
          <thead>
            <tr><th scope="col">Month</th><th scope="col">People</th></tr>
          </thead>
          <tbody>
          <tr><th scope="row" data-short="October">October 2026</th><td><data class="number" value="53">53</data></td></tr>
          <tr><th scope="row" data-short="November">November 2026</th><td><data class="number" value="53">53</data></td></tr>
          <tr data-partial><th scope="row" data-short="December">December 2026 (in progress)<small>Version 2.4</small></th><td><data class="number" value="53">53</data></td></tr>
          </tbody>
        </table>
      </div>
    </figure>
</div>
```

## Which chart?

| The question | The component |
|---|---|
| Where do things stand? | [Key figures](figures.md) |
| How much, in each period? | [Chart](chart.md) in bars |
| How do measures change? | [Chart](chart.md) in lines |
| Is it the general case, or a few exceptions? | [Chart](chart.md) of a distribution |
| At what time? | [Chart](chart.md) in a grid |
| What weighs the most? | [Ranking](ranking.md) |
| How is a total divided? | [Share of a total](share.md) |
| Is it nearly full? | [Quota](quota.md) |
| Did it go down? | [Uptime](uptime.md) |

## Group by

Nine levels, from the minute to the year, but two or three at a time: those that stay readable for the chosen dates. To see finer, narrow the dates. In bold, the level on opening.

| Dates | Levels offered |
|---|---|
| One hour | **Minute**, 5 minutes |
| One day | 15 minutes, **Hour** |
| One week | **Hour**, Day |
| One quarter | **Day**, Week, Month |
| One year | **Week**, Month, Quarter |
| Several years | **Month**, Quarter, Year |

The server groups, and writes the titles again: "Requests per week". Bars are totals. Lines are averages, per hour below one day, per day beyond: their scale does not depend on the level.

## More examples

In other files. Open one only if you need what it shows:

- [Variants](board-variants.md#variants): The whole width; Without a frame
- [A whole screen](dashboard.md#a-whole-screen)

## Contract

| Class or attribute | Role |
|---|---|
| `<form class="board-top">`, `aria-label` | The title of the page, the grouping, the [period](period.md), and a `no-script` button. |
| `board-by`, `role="radiogroup"`, `aria-labelledby` | Around the words "Group by" and a [segmented control](segmented.md). |
| `<h2>` or `<h3>` | The title of a part, right before its `board`. |
| `<div class="board">` | Required. One surface, cut into cells. One child per cell: the `<figure>` of a [chart](chart.md), or a `<section>` with a title and an optional `<p>`. |
| `board-plain` | Added to `board`: no frame, no ground. |
| `board-main`, `board-side` | On a cell: two thirds, one third. With neither: half. |
| `board-wide` | On a cell: the whole width. |
| `data-chart-together` | On a `board` whose charts have the same periods: what is read on one is read on all. |

When the `board` is less than 700 px wide, the cells go one under the other.

## Rules

| Rule | | Check |
|---|---|---|
| **TDB-01** | A summary, then two to four titled parts. | review |
| **TDB-02** | A part starts with what matters most: one main chart, larger, or two of the same weight. | review |
| **TDB-03** | Nothing is hidden behind a tab. | review |
| **TDB-04** | The dates and the grouping apply to the whole screen. A cell that does not follow them says its own dates: "Uptime, last 90 days". | review |
| **TDB-05** | Two or three levels, never more than 160 bars. | review |
| **TDB-06** | Changing the dates keeps the level if it still exists, otherwise takes the one on opening. | review |
| **TDB-07** | The same total shows at every level. | review |

## Keyboard and screen readers

The titles of the parts make it possible to jump from one to another. Each chart is a single stop of the <kbd>Tab</kbd> key.

## Without JavaScript, with htmx

Without a script, "Apply" sends the form, and the tables are read in the place of the drawings.

With htmx, each choice replaces what follows the settings. The settings stay in place.

```html
<form class="board-top" id="overview-form" method="get" aria-label="Grouping and dates"
      hx-get="/overview" hx-trigger="submit, input delay:300ms" hx-sync="this:replace"
      hx-target="#overview" hx-indicator="#overview" hx-push-url="true">
  <!-- The title, "Group by", the period -->
</form>
<div id="overview"><!-- The key figures and the parts --></div>
```

The response holds the key figures and the parts, then the failure and the levels of the new dates:

```html
<div class="figures">…</div>
<h2>Activity</h2>
<div class="board" data-chart-together>…</div>
<div class="empty" role="alert" data-failed hidden>
  <h2>The data cannot be shown</h2>
  <p>The server did not answer. Your dates are kept.</p>
  <button class="btn" type="submit" form="overview-form" data-busy="Trying again">Try again</button>
</div>
<div id="overview-levels" hx-swap-oob="innerMorph">
  <label><input type="radio" name="group" value="hour" checked>Hour</label>
  <label><input type="radio" name="group" value="day">Day</label>
</div>
```

- `innerMorph` keeps the focus on the level that was just chosen.
- `data-busy`, on the first `<small>` of the key figures, says the [wait](spinner.md); the numbers and the drawings fade.
