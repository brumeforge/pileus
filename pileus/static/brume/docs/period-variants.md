# Period: variants

The contract and the rules are in [Period](period.md): read it first.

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
