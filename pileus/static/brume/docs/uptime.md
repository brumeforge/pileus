# Uptime

Show, day after day, what went down.

- **Use it** to compare services over one to three months: which one goes down, when, how many times.
- **Use something else** for the history of a single service ([timeline](timeline.md)), or for its current state ([badge](badge.md)).

The lines are drawn by `charts.js`, to load as for a [chart](chart.md).

## Example

The page only gives the incidents: every other day went well.

```html
<ul class="uptime" aria-label="Last 90 days" data-from="2026-09-30" data-to="2026-12-28" data-fine="No incident">
  <li>
    <strong>Photos</strong>
    <ol>
      <li data-state="warning"><time datetime="2026-12-17">Thursday, December 17</time>: <span>Slow for 35 minutes</span></li>
      <li data-state="fail"><time datetime="2026-12-18">Friday, December 18</time>: <span>Down for 42 minutes</span></li>
    </ol>
    <p><data class="number" value="99.94" data-unit="percent">99.94%</data></p>
  </li>
  <li>
    <strong>Documents</strong>
    <ol>
      <li data-state="fail"><time datetime="2026-10-21">Wednesday, October 21</time>: <span>Down for 1 hour 50 minutes</span></li>
      <li data-state="warning"><time datetime="2026-11-08">Sunday, November 8</time>: <span>Slow for 1 hour 10 minutes</span></li>
      <li data-state="fail"><time datetime="2026-12-18">Friday, December 18</time>: <span>Down for 42 minutes</span></li>
    </ol>
    <p><data class="number" value="99.81" data-unit="percent">99.81%</data></p>
  </li>
  <li>
    <strong>Mail</strong>
    <p><data class="number" value="100" data-unit="percent">100%</data></p>
  </li>
</ul>
```

## Contract

| Class or attribute | Role |
|---|---|
| `<ul class="uptime">`, `aria-label` | Required. The text names the length of time. One `<li>` per service. |
| `data-from`, `data-to` | Required. The first and the last day, included, in the form `YYYY-MM-DD`. |
| `data-fine` | Required. What is read for a day without an incident. |
| `<strong>` | Required. The name of the service. |
| `<ol>` | The incidents, from the oldest to the most recent. Absent if there are none. |
| `data-state` | Required, on each incident: `warning` for a slowdown, `fail` for an outage. |
| `<time datetime="…">`, then `<span>` | Required, in each incident. The day, then what happened and for how long. |
| `<p>` | Required. The time up, in percent. |

When room is short, a line stands for several days, and shows the worst of them.

## Rules

| Rule | | Check |
|---|---|---|
| **DIS-01** | A day without an incident stays quiet: only the exception has a color. | test |
| **DIS-02** | An outage is taller than a slowdown: the color is not enough. | test |
| **DIS-03** | An incident says how long it lasted. | review |
| **DIS-04** | If some days were not measured, a sentence above says so: they would pass for good days. | review |

## Keyboard and screen readers

Each service is a single stop of the <kbd>Tab</kbd> key. The arrows go from one line to the next, <kbd>Home</kbd> and <kbd>End</kbd> to the two ends. The day and the incident are announced.

## Without JavaScript, with htmx

Without a script, the incidents are read as a list. A response replaces the whole list.
