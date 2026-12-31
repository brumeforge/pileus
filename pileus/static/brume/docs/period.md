# Period

Choose the dates that a list or a chart looks between.

- **Use it** above a dated list, a log or a chart, alone or among the [filters](filters.md).
- **Use something else** for two to four fixed durations ([segmented control](segmented.md)), or for a value to save in a form, even with a start and an end ([date](date.md)).

## Example

```html
<form method="get" aria-label="Period of the expenses">
  <div class="period" role="group" aria-label="Period" data-max="2026-12-28">
    <button type="button" data-period-step="-1" aria-label="Previous period"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-left"/></svg></button>
    <button type="button" popovertarget="spending-period">
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#calendar"/></svg>
      <span class="period-value">This year</span>
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg>
    </button>
    <button type="button" data-period-step="1" aria-label="Next period"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg></button>
    <div class="panel period-panel" popover id="spending-period" role="dialog" aria-label="Choose a period">
      <div class="period-presets">
        <button type="button" data-from="2026-12-28" data-to="2026-12-28">Today</button>
        <button type="button" data-from="2026-12-22" data-to="2026-12-28">Last 7 days</button>
        <button type="button" data-from="2026-11-29" data-to="2026-12-28">Last 30 days</button>
        <button type="button" data-from="2026-12-01" data-to="2026-12-31">This month</button>
        <button type="button" data-from="2026-11-01" data-to="2026-11-30">Last month</button>
        <button type="button" data-from="2026-01-01" data-to="2026-12-31">This year</button>
        <button type="button" data-from="2025-01-01" data-to="2025-12-31">Last year</button>
        <button type="button" data-from="" data-to="">All time</button>
      </div>
      <div class="period-custom">
        <div class="period-dates">
          <div class="field"><label for="spending-from">From</label><input class="input" type="date" id="spending-from" name="from" value="2026-01-01"></div>
          <div class="field"><label for="spending-to">To</label><input class="input" type="date" id="spending-to" name="to" value="2026-12-31" aria-describedby="spending-error"></div>
        </div>
        <p class="error" id="spending-error" role="alert"><span hidden>The end date is before the start date</span></p>
        <div class="calendar">
          <button type="button" data-month-step="-1" aria-label="Previous month"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-left"/></svg></button>
          <button type="button" data-month-step="1" aria-label="Next month"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg></button>
        </div>
        <button class="btn btn-primary panel-done" type="button" popovertarget="spending-period" popovertargetaction="hide">See the expenses</button>
      </div>
    </div>
  </div>
  <button class="btn no-script" type="submit">Apply</button>
</form>
```

The script draws the calendar and keeps the text of the button up to date: the name of the shortcut, otherwise the month or the year, otherwise the two dates. If the end is before the start, the error shows under the dates and the period does not change.

On a computer, the two dates are written in the language of the page and for the country of the browser, as in the [date](date.md) field: "31/12/2026" in French, even in a browser in English. The server always receives `2026-12-31`. A phone follows its own settings.

The calendar, on a phone too, starts the week as in that country: on Sunday in the United States, on Monday in France, and on Monday where the [browser does not know](https://brumeforge.github.io/design-system/docs/browser-support.md). A shortcut about weeks, such as "This week", must start on the same day, and the server works out its dates. With such a shortcut, say the country in `<html lang>`, `en-US` or `fr-FR`: the calendar and the server then agree.

## Variants

**The last hour.** For measurements taken every minute. A shortcut holds hours on top of its dates, and a hidden field sends them. The arrows then move from one hour to the next, even at midnight. Any other choice gives whole days again.

```html
<form method="get" aria-label="Period of the measurements">
  <div class="period" role="group" aria-label="Period" data-max="2026-12-28">
    <input type="hidden" name="hours" data-period-hours value="13:00-14:00">
    <button type="button" data-period-step="-1" aria-label="Previous period"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-left"/></svg></button>
    <button type="button" popovertarget="metrics-period">
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#calendar"/></svg>
      <span class="period-value">Last hour</span>
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg>
    </button>
    <button type="button" data-period-step="1" aria-label="Next period"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg></button>
    <div class="panel period-panel" popover id="metrics-period" role="dialog" aria-label="Choose a period">
      <div class="period-presets">
        <button type="button" data-from="2026-12-28" data-to="2026-12-28" data-hours="13:00-14:00">Last hour</button>
        <button type="button" data-from="2026-12-28" data-to="2026-12-28">Today</button>
        <button type="button" data-from="2026-12-22" data-to="2026-12-28">Last 7 days</button>
        <button type="button" data-from="2026-10-01" data-to="2026-12-31">This quarter</button>
      </div>
      <div class="period-custom">
        <div class="period-dates">
          <div class="field"><label for="metrics-from">From</label><input class="input" type="date" id="metrics-from" name="from" value="2026-12-28"></div>
          <div class="field"><label for="metrics-to">To</label><input class="input" type="date" id="metrics-to" name="to" value="2026-12-28" aria-describedby="metrics-error"></div>
        </div>
        <p class="error" id="metrics-error" role="alert"><span hidden>The end date is before the start date</span></p>
        <div class="calendar">
          <button type="button" data-month-step="-1" aria-label="Previous month"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-left"/></svg></button>
          <button type="button" data-month-step="1" aria-label="Next month"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg></button>
        </div>
        <button class="btn btn-primary panel-done" type="button" popovertarget="metrics-period" popovertargetaction="hide">See the measurements</button>
      </div>
    </div>
  </div>
  <button class="btn no-script" type="submit">Apply</button>
</form>
```

**Dates to come.** Without `data-max`, the future is open. The arrows are optional: here, the shortcuts are enough.

```html
<form method="get" aria-label="Period of the bookings">
  <div class="period" role="group" aria-label="Period">
    <button type="button" popovertarget="bookings-period">
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#calendar"/></svg>
      <span class="period-value">Next 7 days</span>
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg>
    </button>
    <div class="panel period-panel" popover id="bookings-period" role="dialog" aria-label="Choose a period">
      <div class="period-presets">
        <button type="button" data-from="2026-12-28" data-to="2026-12-28">Today</button>
        <button type="button" data-from="2026-12-28" data-to="2027-01-03">Next 7 days</button>
        <button type="button" data-from="2026-12-28" data-to="2027-01-26">Next 30 days</button>
        <button type="button" data-from="2026-12-28" data-to="">All to come</button>
      </div>
      <div class="period-custom">
        <div class="period-dates">
          <div class="field"><label for="bookings-from">From</label><input class="input" type="date" id="bookings-from" name="from" value="2026-12-28"></div>
          <div class="field"><label for="bookings-to">To</label><input class="input" type="date" id="bookings-to" name="to" value="2027-01-03" aria-describedby="bookings-error"></div>
        </div>
        <p class="error" id="bookings-error" role="alert"><span hidden>The end date is before the start date</span></p>
        <div class="calendar">
          <button type="button" data-month-step="-1" aria-label="Previous month"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-left"/></svg></button>
          <button type="button" data-month-step="1" aria-label="Next month"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg></button>
        </div>
        <button class="btn btn-primary panel-done" type="button" popovertarget="bookings-period" popovertargetaction="hide">See the bookings</button>
      </div>
    </div>
  </div>
  <button class="btn no-script" type="submit">Apply</button>
</form>
```

**Sent at once.** `data-submit` on the form sends it as soon as the choice is made. Here, the page loads again with the dates in its address; an application also writes them back in the fields. The fragment in `action` brings the reader back to the same place.

```html
<form method="get" action="#visits" id="visits" aria-label="Period of the visits" data-submit>
  <div class="period" role="group" aria-label="Period" data-max="2026-12-28">
    <button type="button" data-period-step="-1" aria-label="Previous period"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-left"/></svg></button>
    <button type="button" popovertarget="visits-period">
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#calendar"/></svg>
      <span class="period-value">Last 7 days</span>
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg>
    </button>
    <button type="button" data-period-step="1" aria-label="Next period"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg></button>
    <div class="panel period-panel" popover id="visits-period" role="dialog" aria-label="Choose a period">
      <div class="period-presets">
        <button type="button" data-from="2026-12-28" data-to="2026-12-28">Today</button>
        <button type="button" data-from="2026-12-22" data-to="2026-12-28">Last 7 days</button>
        <button type="button" data-from="2026-11-29" data-to="2026-12-28">Last 30 days</button>
      </div>
      <div class="period-custom">
        <div class="period-dates">
          <div class="field"><label for="visits-from">From</label><input class="input" type="date" id="visits-from" name="from" value="2026-12-22"></div>
          <div class="field"><label for="visits-to">To</label><input class="input" type="date" id="visits-to" name="to" value="2026-12-28" aria-describedby="visits-error"></div>
        </div>
        <p class="error" id="visits-error" role="alert"><span hidden>The end date is before the start date</span></p>
        <div class="calendar">
          <button type="button" data-month-step="-1" aria-label="Previous month"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-left"/></svg></button>
          <button type="button" data-month-step="1" aria-label="Next month"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg></button>
        </div>
        <button class="btn btn-primary panel-done" type="button" popovertarget="visits-period" popovertargetaction="hide">See the visits</button>
      </div>
    </div>
  </div>
  <button class="btn no-script" type="submit">Apply</button>
</form>
```

## Contract

| Class or attribute | Role |
|---|---|
| `period`, `role="group"`, `aria-label` | Required, around the whole. |
| `data-max` | Last day that can be chosen, most often today. Without it, the future is open. |
| `data-period-step="-1"`, `"1"` | The arrows. They move to the next month, year or duration on either side. Optional, always in pairs. |
| `popovertarget`, `popover id="…"` | The button and the panel it opens, with the same `id`. |
| `period-value` | What is chosen. The server writes it too, for the page without a script. |
| `data-from`, `data-to` | On each shortcut: its dates, worked out by the server, written `YYYY-MM-DD`. Empty: no limit. |
| `data-hours` | Optional, on a shortcut: its hours, written `13:00-14:00`, the end not included. The first one belongs to `data-from`, the second one to `data-to`. |
| `<input type="hidden" data-period-hours>` | Required with `data-hours`: the chosen hours, or nothing. Its `name` goes to the server. |
| `<input type="date">`, the first then the second | The start and the end, both included. Their `name`s go to the server. |
| `error`, with a `<span hidden>` | The text to show when the end is before the start. |
| `calendar` | The two month buttons. The script adds the calendar. |
| `panel-done` | Closes the panel on a phone, the only place where it shows. |
| `data-submit` | Optional, on the `<form>`: sends it as soon as the choice is made. To remove when htmx takes care of it. |
| `no-script` | A button that serves and shows only without a script. |

A month or a year under way runs to its last day, even one to come: the arrow thus goes back a whole month or year. Any other duration stops at `data-max`.

## Rules

| Rule | | Check |
|---|---|---|
| **PER-01** | The button always says which period is looked at. A dated list has one from the start. | test |
| **PER-02** | A period is not a filter: "Remove the filters" leaves it alone. | review |
| **PER-03** | All that the calendar does can also be done by typing the dates. | test |
| **PER-04** | The shortcuts go from the shortest to the longest, eight at most. | `check.py`, review |
| **PER-05** | An end before the start is never sent. | test |
| **PER-06** | The address holds the dates, not the name of the shortcut: the shared link shows the same thing tomorrow. | review |
| **PER-07** | An hour stops at the last whole minute: a measurement under way would look like a drop. | review |
| **PER-08** | A date half typed does not change the period. When one leaves the field, what is not a date gives way to the previous one. | test |

## Keyboard and screen readers

- In the calendar, the arrows go from one day or week to another, <kbd>Home</kbd> and <kbd>End</kbd> to the ends of the week as the calendar shows it, <kbd>Page Up</kbd> and <kbd>Page Down</kbd> to the month before or after. <kbd>Enter</kbd> chooses the first day, then the second one, in any order.
- <kbd>Esc</kbd> closes the panel and gives the focus back to the button.
- Each day is read in full: "Saturday, December 12, 2026".

## Without JavaScript, with htmx

Without a script, the panel opens on the two dates, and "Apply" sends the form. The arrows, the shortcuts and the calendar do not show.

With htmx, a choice dispatches `input` from the start field, as typing does: `hx-trigger="submit, input delay:300ms"` on the `<form>` is enough.
