# Date and time: more examples

The contract and the rules are in [Date and time](date.md): read it first.

## Variants

**A date and a time.** Two fields, each with its label, in a `<fieldset>`.

```html
<fieldset class="field">
  <legend>Start of the workshop</legend>
  <div class="date-time">
    <div>
      <label for="start-day">Day</label>
      <div class="date">
        <input class="input" type="date" id="start-day" name="start-day" value="2027-01-23" aria-describedby="start-words" required>
        <span class="date-words" id="start-words"></span>
        <button type="button" popovertarget="start-calendar" aria-label="Open the calendar"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#calendar"/></svg></button>
        <div class="panel date-panel" popover id="start-calendar" role="dialog" aria-label="Start of the workshop">
          <div class="calendar">
            <button type="button" data-month-step="-1" aria-label="Previous month"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-left"/></svg></button>
            <button type="button" data-month-step="1" aria-label="Next month"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg></button>
          </div>
        </div>
      </div>
    </div>
    <div>
      <label for="start-hour">Time</label>
      <input class="input input-time" type="time" id="start-hour" name="start-hour" value="14:30" required>
    </div>
  </div>
</fieldset>
```

**A time alone.**

```html
<div class="field">
  <label for="reminder">Reminder time</label>
  <input class="input input-time" type="time" id="reminder" name="reminder" value="18:45" required>
</div>
```

**A known date.** Three text fields, without a calendar or a script: going back sixty years month by month makes no sense.

```html
<fieldset class="field" aria-describedby="birth-hint">
  <legend>Date of birth</legend>
  <p class="hint" id="birth-hint">For example 3 27 1958.</p>
  <div class="date-parts">
    <div><label for="birth-month">Month</label><input class="input" id="birth-month" name="birth-month" inputmode="numeric" autocomplete="bday-month" required></div>
    <div><label for="birth-day">Day</label><input class="input" id="birth-day" name="birth-day" inputmode="numeric" autocomplete="bday-day" required></div>
    <div><label for="birth-year">Year</label><input class="input" id="birth-year" name="birth-year" inputmode="numeric" autocomplete="bday-year" required></div>
  </div>
</fieldset>
```

## States

**In error.** Only the wrong part has `aria-invalid`, and the message names it.

```html
<fieldset class="field" aria-describedby="member-hint">
  <legend>Date of birth</legend>
  <p class="hint" id="member-hint">For example 3 27 1958.</p>
  <div class="date-parts">
    <div><label for="member-month">Month</label><input class="input" id="member-month" name="member-month" inputmode="numeric" autocomplete="bday-month" value="2" required></div>
    <div><label for="member-day">Day</label><input class="input" id="member-day" name="member-day" inputmode="numeric" autocomplete="bday-day" value="31" required aria-invalid="true" aria-describedby="member-error"></div>
    <div><label for="member-year">Year</label><input class="input" id="member-year" name="member-year" inputmode="numeric" autocomplete="bday-year" value="1958" required></div>
  </div>
  <p class="error" id="member-error">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
    Correct the day: February 1958 has 28 days
  </p>
</fieldset>
```

**Out of bounds.** The error gives the bound again.

```html
<div class="field">
  <label for="renewal">End of the membership</label>
  <p class="hint" id="renewal-hint">December 31, 2027 at the latest.</p>
  <div class="date">
    <input class="input" type="date" id="renewal" name="renewal" value="2028-01-15" min="2026-12-29" max="2027-12-31" required aria-invalid="true" aria-describedby="renewal-hint renewal-words renewal-error">
    <span class="date-words" id="renewal-words"></span>
    <button type="button" popovertarget="renewal-calendar" aria-label="Open the calendar"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#calendar"/></svg></button>
    <div class="panel date-panel" popover id="renewal-calendar" role="dialog" aria-label="End of the membership">
      <div class="calendar">
        <button type="button" data-month-step="-1" aria-label="Previous month"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-left"/></svg></button>
        <button type="button" data-month-step="1" aria-label="Next month"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg></button>
      </div>
    </div>
  </div>
  <p class="error" id="renewal-error">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
    Choose a date up to December 31, 2027
  </p>
</div>
```

`disabled` and `readonly` go on the `<input>`: the button of the calendar disappears.

**Unavailable.** The hint says why.

```html
<div class="field">
  <label for="payment">Payment date</label>
  <p class="hint" id="payment-hint">Set by the treasurer.</p>
  <div class="date">
    <input class="input" type="date" id="payment" name="payment" value="2027-02-01" disabled aria-describedby="payment-hint payment-words">
    <span class="date-words" id="payment-words"></span>
    <button type="button" popovertarget="payment-calendar" aria-label="Open the calendar"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#calendar"/></svg></button>
    <div class="panel date-panel" popover id="payment-calendar" role="dialog" aria-label="Payment date">
      <div class="calendar">
        <button type="button" data-month-step="-1" aria-label="Previous month"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-left"/></svg></button>
        <button type="button" data-month-step="1" aria-label="Next month"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg></button>
      </div>
    </div>
  </div>
</div>
```

**Read only.** For a date that can no longer change, but is still useful to copy.

```html
<div class="field">
  <label for="joined">Member since</label>
  <p class="hint" id="joined-hint">Set when the membership was accepted.</p>
  <div class="date">
    <input class="input" type="date" id="joined" name="joined" value="2026-11-14" readonly aria-describedby="joined-hint joined-words">
    <span class="date-words" id="joined-words"></span>
    <button type="button" popovertarget="joined-calendar" aria-label="Open the calendar"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#calendar"/></svg></button>
    <div class="panel date-panel" popover id="joined-calendar" role="dialog" aria-label="Member since">
      <div class="calendar">
        <button type="button" data-month-step="-1" aria-label="Previous month"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-left"/></svg></button>
        <button type="button" data-month-step="1" aria-label="Next month"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg></button>
      </div>
    </div>
  </div>
</div>
```
