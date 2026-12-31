# Date and time

Enter a date, a time or both, in a form.

- **Use it** for a value that the form saves: a deadline, an appointment, a birth.
- **Use something else** to choose what a list or a chart shows ([period](period.md)), for fixed time slots ([select](field.md)), or for a few durations such as "7 days" or "30 days" ([radio buttons](check.md)).

It all starts with one question: is the person **looking for** the date, or do they already **know** it?

| The date | Examples | What it takes |
|---|---|---|
| Close, and chosen | deadline, appointment, reminder | `date`, with a calendar |
| Known, and typed | birth, date on a paper | `date-parts`, three fields |

A start and an end to save are two `date` fields, not a period.

## Example

```html
<div class="field">
  <label for="closing">Registration deadline</label>
  <p class="hint" id="closing-hint">December 29, 2027 at the latest.</p>
  <div class="date">
    <input class="input" type="date" id="closing" name="closing" value="2027-01-15" min="2026-12-29" max="2027-12-29" aria-describedby="closing-hint closing-words" required>
    <span class="date-words" id="closing-words"></span>
    <button type="button" popovertarget="closing-calendar" aria-label="Open the calendar"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#calendar"/></svg></button>
    <div class="panel date-panel" popover id="closing-calendar" role="dialog" aria-label="Registration deadline">
      <div class="calendar">
        <button type="button" data-month-step="-1" aria-label="Previous month"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-left"/></svg></button>
        <button type="button" data-month-step="1" aria-label="Next month"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg></button>
      </div>
    </div>
  </div>
</div>
```

The script draws the calendar and writes the day in words: a date that was misunderstood shows at once.

## More examples

In other files. Open one only if you need what it shows:

- [Variants](date-variants.md#variants): A date and a time; A time alone; A known date
- [States](date-variants.md#states): In error; Out of bounds; Unavailable; Read only

## Contract

The [field](field.md) gives the label, the hint and the error. To these are added:

| Class or attribute | Role |
|---|---|
| `<div class="date">` | Required around a date to choose. Holds, in this order: the `<input type="date">`, `date-words`, the button and its panel. |
| `value`, `min`, `max` | Written `YYYY-MM-DD`, or `HH:MM` for a time. Out of bounds, the days of the calendar are grayed out. |
| `date-words` | Empty: the script writes the day in it. Its `id` is in `aria-describedby`, after the one of the hint. |
| `popovertarget`, `popover id="…"` | The button and the panel it opens, with the same `id`. The panel has `role="dialog"` and the name of the field. |
| `calendar` | The two month buttons. The script adds the month. |
| `input-time` | Required on an `<input type="time">`, with `input`. Its width follows what the browser writes: "02:30 PM" fits whole. |
| `date-time` | One `<div>` for the day, one for the time. They stack when room is short. |
| `date-parts` | One `<div>` for each part, in the order of the language: month, day, year in American English; day, month, year in French. |
| `autocomplete="bday-day"`, `bday-month`, `bday-year` | For the birth of the person who fills in the form, and no one else. |

### What the person sees, what the server receives

The browser writes a date in the language of its menus: in a browser in English, a page in French would show `01/15/2027` and `02:30 PM`. On a computer, the script therefore follows the language of the page (`<html lang>`), for the country set in the browser.

| Page | Browser | Date | Time | First day of the week |
|---|---|---|---|---|
| `fr` | in English | `15/01/2027` | `14:30` | Monday |
| `en` | `en-GB` | `15/01/2027` | `14:30` | Monday |
| `en` | `en-US` | `01/15/2027` | the browser's, often `02:30 PM` | Sunday |

A `lang` that says the country, such as `en-GB`, wins over the browser. A browser that lists no form of the language of the page gives no country: `en` then counts as the United States, `fr` as France. A phone keeps its own calendar and settings. In a browser that does not know the first day of the week of a country, the calendar starts on Monday.

The form always sends `2027-01-15` and `14:30`. For that, the script keeps the `<input>` of the page, hidden, and puts over it a text field that has no `name`. An application therefore reads and changes its `<input>` as usual, by its `id`, and dispatches `change` after changing it.

An incomplete or impossible entry, such as `02/31/2027`, leaves with the form as it is: the server refuses it, and sends it back in `value` to be corrected.

## Rules

| Rule | | Check |
|---|---|---|
| **DAT-01** | A date that the person knows is typed, without a calendar. | review |
| **DAT-02** | All that the calendar does can also be done by typing. | test |
| **DAT-03** | A bound is written in the hint, not only in `min` or `max`. | review |
| **DAT-04** | The date and the time each have their own field and label. | review |
| **DAT-05** | On a page in French, the order is day, month, year, and the hours run to 24, whatever the browser. The server always receives the same form. | test |
| **DAT-06** | The server accepts "3", "03" and "March" for a known month. | review |
| **DAT-07** | The focus does not jump by itself from one part to the next. | review |
| **DAT-08** | If people do not all live in the same place, the hint gives the time zone: "Paris (UTC+1)". | review |

## Keyboard and screen readers

- A date is typed `01/15/2027`, `1 15 27` or `01152027`, in the order that the field shows. Where the hours run to 24, a time is typed `14:30`, `14h30` or `1430`. The field tidies it up when one leaves it. Pasting works.
- The button opens the calendar and puts the focus in it, on the chosen day, otherwise on today. The arrows go from one day or week to another, <kbd>Home</kbd> and <kbd>End</kbd> to the ends of the week as the calendar shows it, <kbd>Page Up</kbd> and <kbd>Page Down</kbd> to the month before or after.
- <kbd>Enter</kbd> chooses the day and closes. <kbd>Esc</kbd> closes without changing anything. The focus returns to the button.
- Each day is read in full: "Friday, January 15, 2027". The day in words is read with the field.

## Without JavaScript, with htmx

Without a script, the field is the one of the browser, with its own calendar. The button and the day in words do not show.

There is nothing to set for a field inserted later, nor for an answer that changes the form in place. The `hx-…` attributes go on the `<form>` or on the `<input>`: it dispatches `input` and `change` when the date is complete, not at each digit.
