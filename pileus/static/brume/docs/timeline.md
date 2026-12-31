# Timeline

Tell what happened to one thing, in order.

- **Use it** on the page of a backup, an access, a request: what happened, when, by whom.
- **Use something else** for a log to search, sort or compare ([table](table.md)), or when each item has its actions ([row list](rows.md)).

## Example

The most recent event is at the top. Each day has its title and its list.

```html
<div class="timeline">
  <h3>Today</h3>
  <ol>
    <li>
      <time datetime="2026-12-29T09:12">9:12 AM</time>
      <div>
        <p><strong>Backup restarted</strong> <span class="badge badge-info">In progress</span></p>
        <p>By Camille Roussel</p>
      </div>
    </li>
    <li>
      <time datetime="2026-12-29T03:12">3:12 AM</time>
      <div>
        <p><strong>Backup</strong> <span class="badge badge-danger">Failed</span></p>
        <p>The remote disk was 6.2 GB short. <a href="#example">Read the report</a></p>
      </div>
    </li>
  </ol>
  <h3>Yesterday</h3>
  <ol>
    <li>
      <time datetime="2026-12-28T18:40">6:40 PM</time>
      <div>
        <p><strong>Retention raised from 30 to 90 days</strong></p>
        <p>By Anne-Sophie Vandenbroucke-Delacourt</p>
      </div>
    </li>
    <li>
      <time datetime="2026-12-28T03:08">3:08 AM</time>
      <div>
        <p><strong>Backup finished</strong></p>
        <p>18,190 files, 96.4 GB</p>
      </div>
    </li>
  </ol>
</div>
```

## Variants and states

**Events far apart.** When two events rarely fall on the same day, a single list, without a title. The date takes the place of the hour, which goes under it.

```html
<div class="timeline">
  <ol>
    <li>
      <time datetime="2026-12-12T14:05">Dec 12, 2026<small>2:05 PM</small></time>
      <div>
        <p><strong>Access given back to Noé Lambert</strong></p>
        <p>By Camille Roussel</p>
      </div>
    </li>
    <li>
      <time datetime="2026-10-03T09:41">Oct 3, 2026<small>9:41 AM</small></time>
      <div>
        <p><strong>Access removed from Noé Lambert</strong></p>
        <p>By Camille Roussel</p>
      </div>
    </li>
  </ol>
</div>
```

**With a state.** The dot takes the color of the [badge](badge.md). Without a badge, it is gray.

```html
<div class="timeline">
  <ol>
    <li>
      <time datetime="2026-12-29T09:12">9:12 AM</time>
      <div><p><strong>File check</strong> <span class="badge badge-info">In progress</span></p></div>
    </li>
    <li>
      <time datetime="2026-12-29T08:55">8:55 AM</time>
      <div><p><strong>Remote disk</strong> <span class="badge badge-success">Restored</span></p></div>
    </li>
    <li>
      <time datetime="2026-12-29T03:15">3:15 AM</time>
      <div><p><strong>Remote disk</strong> <span class="badge badge-danger">Unreachable</span></p></div>
    </li>
    <li>
      <time datetime="2026-12-29T03:02">3:02 AM</time>
      <div><p><strong>Remote disk</strong> <span class="badge badge-warning">Almost full</span></p></div>
    </li>
    <li>
      <time datetime="2026-12-29T03:00">3:00 AM</time>
      <div><p><strong>Backup started</strong></p></div>
    </li>
  </ol>
</div>
```

**With a link.** What happened can lead to its page.

```html
<div class="timeline">
  <ol>
    <li>
      <time datetime="2026-12-29T09:41">9:41 AM</time>
      <div>
        <p><strong><a href="#example">Report sent</a></strong></p>
        <p>To Sacha Morel</p>
      </div>
    </li>
    <li>
      <time datetime="2026-12-29T09:30">9:30 AM</time>
      <div><p><strong><a href="#example">Restore finished</a></strong></p></div>
    </li>
  </ol>
</div>
```

**With earlier events.** A [link](link.md) under the timeline, on its own line.

```html
<div class="timeline">
  <ol>
    <li>
      <time datetime="2026-12-29T03:08">3:08 AM</time>
      <div>
        <p><strong>Backup finished</strong></p>
        <p>18,204 files, 96.6 GB</p>
      </div>
    </li>
    <li>
      <time datetime="2026-12-29T03:00">3:00 AM</time>
      <div><p><strong>Backup started</strong></p></div>
    </li>
  </ol>
</div>
<a class="link" href="#example">Show earlier events</a>
```

## Contract

| Class or attribute | Role |
|---|---|
| `<div class="timeline">` | Required. |
| A title | One per day, before its list. `<h2>`, `<h3>` or `<h4>` depending on the page: the look does not change. None when the events are far apart. |
| `<ol>` | Required. One `<li>` per event. |
| `<time datetime="…">` | Required, first child of the `<li>`. The hour under the title of a day, otherwise the date. |
| `<small>` | In the `<time>` of a date: the hour. |
| `<div>` | Required, after the `<time>`. One or more `<p>`. |
| `<strong>` | Required, in the first `<p>`. What happened. It can hold a [link](link.md). |
| `badge` | Optional, after the `<strong>`. The state, which also gives its color to the dot: no class to add. |
| The next `<p>` elements | Optional. Who, how many, why, in gray. |
| `<a class="link">` | Optional, right after the timeline. Leads to the earlier events. |

The column of hours is as wide as the longest one. A text that is too long wraps, without being cut.

## Rules

| Rule | | Check |
|---|---|---|
| **TIM-01** | A timeline is about one thing, the one of the page. The events of several things go in a table. | review |
| **TIM-02** | The most recent at the top, for days as for hours. | review |
| **TIM-03** | Only an exception, or what is in progress, carries a badge. The ordinary is written in full: "Backup finished". | review |
| **TIM-04** | With a badge, the title names the thing and the badge gives its state, without repeating it: "Backup", then "Failed". | review |
| **TIM-05** | One badge per event at most. | `check.py`, review |
| **TIM-06** | The dot has the same size for every event, and the color of the badge. | test |
| **TIM-07** | "Today" and "Yesterday", then the date: "Sunday, December 27". Add the year if it is not the current one. | review |
| **TIM-08** | An exact hour, never "2 hours ago": it would become wrong on a page left open. | `check.py`, review |
| **TIM-09** | Twenty events at most, then a [link](link.md) "Show earlier events" under the timeline. | `check.py`, review |
| **TIM-10** | Without any event, an [empty state](empty.md) takes the place. | review |

## Keyboard and screen readers

The titles of the days let people jump from one day to another. The hour is read before the event. The thread and the dots are not announced: the badge already gives the state.

An event added while the person looks at the page is not announced. If the person is waiting for it, say so with a [message](message.md).

## Without JavaScript, with htmx

Nothing needs a script. "Show earlier events" is a link to a page that shows them. With htmx, the response adds `<li>` elements to the last list if it continues the same day, otherwise a title and a list. The link then stays in its place, to keep the focus. With the last batch, it goes away: move the focus to the first event added, with `tabindex="-1" autofocus`.
