# Calendar

See what is planned in a week or a month, and open an event.

- **Use it** for the events of people, rooms or teams, with an hour or over several days.
- **Use something else** to choose a date in a form ([date and time](date.md)), or to say what happened ([timeline](timeline.md)).

## Week

Seven lists, one for each day. From 700 px of room, each event has its place on the hours; below, the days read one under the other; on a phone, one day at a time, chosen in the strip.

```html
<div class="week-frame">
  <nav class="week-days-nav" aria-label="Day of this week">
    <ul>
      <li><a href="#d1"><abbr aria-hidden="true">Sun</abbr><span class="visually-hidden">Sunday </span> <span>14</span></a></li>
      <li><a href="#d2"><abbr aria-hidden="true">Mon</abbr><span class="visually-hidden">Monday </span> <span>15</span></a></li>
      <li><a href="#d3"><abbr aria-hidden="true">Tue</abbr><span class="visually-hidden">Tuesday </span> <span>16</span></a></li>
      <li><a href="#d4" aria-current="date"><abbr aria-hidden="true">Wed</abbr><span class="visually-hidden">Wednesday </span> <span>17</span><span class="visually-hidden">, today</span></a></li>
      <li><a href="#d5"><abbr aria-hidden="true">Thu</abbr><span class="visually-hidden">Thursday </span> <span>18</span></a></li>
      <li><a href="#d6"><abbr aria-hidden="true">Fri</abbr><span class="visually-hidden">Friday </span> <span>19</span></a></li>
      <li><a href="#d7"><abbr aria-hidden="true">Sat</abbr><span class="visually-hidden">Saturday </span> <span>20</span></a></li>
    </ul>
  </nav>
  <div class="week">
    <ul class="week-allday" data-label="All day" aria-label="All day and several days">
      <li class="event" data-series="1" data-day="3" data-days="3" data-row="1"><a href="#week"><strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#briefcase"/></svg>Soil survey</strong><span class="visually-hidden">, Tuesday, March 16 to Thursday, March 18, Work calendar</span></a></li>
    </ul>
    <ol class="week-days" aria-label="Events by day">
      <li class="week-day" id="d1" data-day="1" data-weekend data-past>
        <h2><abbr aria-hidden="true">Sun</abbr><span class="day-full">Sunday, March</span> <span class="day-number">14</span></h2>
        <ol>
          <li class="week-free"><p>Nothing planned</p><a class="btn btn-link" href="#week">Add an event<span class="visually-hidden"> on Sunday</span></a></li>
        </ol>
      </li>
      <li class="week-day" id="d2" data-day="2" data-past>
        <h2><abbr aria-hidden="true">Mon</abbr><span class="day-full">Monday, March</span> <span class="day-number">15</span></h2>
        <ol>
          <li class="event" data-series="3" data-start="09:00" data-end="09:15">
            <a href="#week">
              <strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users"/></svg>Stand-up</strong>
              <span class="event-time"><time datetime="2027-03-15T09:00">9:00</time> <span class="event-to"><span class="event-dash">– </span><time datetime="2027-03-15T09:15">9:15 AM</time></span></span>
              <span class="event-meta"><span class="event-place">Back room</span> <span class="event-cal">Studio<span class="visually-hidden"> calendar</span></span></span>
            </a>
          </li>
          <li class="event" data-series="1" data-start="10:00" data-end="11:30">
            <a href="#week">
              <strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#briefcase"/></svg>Planting plan</strong>
              <span class="event-time"><time datetime="2027-03-15T10:00">10:00</time> <span class="event-to"><span class="event-dash">– </span><time datetime="2027-03-15T11:30">11:30 AM</time></span></span>
              <span class="event-meta"><span class="event-place">Desk</span> <span class="event-cal">Work<span class="visually-hidden"> calendar</span></span></span>
            </a>
          </li>
        </ol>
      </li>
      <li class="week-day" id="d3" data-day="3" data-past>
        <h2><abbr aria-hidden="true">Tue</abbr><span class="day-full">Tuesday, March</span> <span class="day-number">16</span></h2>
        <ol>
          <li class="event week-allday-item" data-series="1">
            <a href="#week">
              <strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#briefcase"/></svg>Soil survey</strong>
              <span class="event-time">Day 1 of 3</span>
              <span class="event-meta"><span class="event-cal">Work<span class="visually-hidden"> calendar</span></span></span>
            </a>
          </li>
          <li class="event" data-series="1" data-start="09:30" data-end="12:00" data-lane="1" data-lanes="2">
            <a href="#week">
              <strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#briefcase"/></svg>Soil pits, north field</strong>
              <span class="event-time"><time datetime="2027-03-16T09:30">9:30 AM</time> <span class="event-to"><span class="event-dash">– </span><time datetime="2027-03-16T12:00">12:00 PM</time></span></span>
              <span class="event-meta"><span class="event-place">Hollow Reach</span> <span class="event-cal">Work<span class="visually-hidden"> calendar</span></span></span>
            </a>
          </li>
          <li class="event" data-series="3" data-start="11:00" data-end="12:00" data-lane="2" data-lanes="2">
            <a href="#week">
              <strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users"/></svg>Call with the engineer</strong>
              <span class="event-time"><time datetime="2027-03-16T11:00">11:00 AM</time> <span class="event-to"><span class="event-dash">– </span><time datetime="2027-03-16T12:00">12:00 PM</time></span></span>
              <span class="event-meta"><span class="event-place">Phone</span> <span class="event-cal">Studio<span class="visually-hidden"> calendar</span></span></span>
            </a>
          </li>
        </ol>
      </li>
      <li class="week-day" id="d4" data-day="4" data-today>
        <h2><abbr aria-hidden="true">Wed</abbr><span class="day-full">Wednesday, March</span> <span class="day-number">17</span> <span class="day-today">Today</span></h2>
        <ol>
          <li class="event week-allday-item" data-series="1">
            <a href="#week">
              <strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#briefcase"/></svg>Soil survey</strong>
              <span class="event-time">Day 2 of 3</span>
              <span class="event-meta"><span class="event-cal">Work<span class="visually-hidden"> calendar</span></span></span>
            </a>
          </li>
          <li class="event" data-series="3" data-start="09:00" data-end="09:15" data-past>
            <a href="#week">
              <strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users"/></svg>Stand-up</strong>
              <span class="event-time"><time datetime="2027-03-17T09:00">9:00</time> <span class="event-to"><span class="event-dash">– </span><time datetime="2027-03-17T09:15">9:15 AM</time></span></span>
              <span class="event-meta"><span class="event-place">Back room</span> <span class="event-cal">Studio<span class="visually-hidden"> calendar</span></span></span>
            </a>
          </li>
          <li class="week-now" data-start="10:45"><span>Now, <time datetime="2027-03-17T10:40">10:40 AM</time></span></li>
          <li class="event" data-series="1" data-start="14:00" data-end="15:30">
            <a href="#week">
              <strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#briefcase"/></svg>Residents’ meeting</strong>
              <span class="event-time"><time datetime="2027-03-17T14:00">2:00</time> <span class="event-to"><span class="event-dash">– </span><time datetime="2027-03-17T15:30">3:30 PM</time></span></span>
              <span class="event-meta"><span class="event-place">Community room</span> <span class="event-cal">Work<span class="visually-hidden"> calendar</span></span></span>
            </a>
          </li>
        </ol>
      </li>
      <li class="week-day" id="d5" data-day="5">
        <h2><abbr aria-hidden="true">Thu</abbr><span class="day-full">Thursday, March</span> <span class="day-number">18</span></h2>
        <ol>
          <li class="event week-allday-item" data-series="1">
            <a href="#week">
              <strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#briefcase"/></svg>Soil survey</strong>
              <span class="event-time">Day 3 of 3</span>
              <span class="event-meta"><span class="event-cal">Work<span class="visually-hidden"> calendar</span></span></span>
            </a>
          </li>
          <li class="event" data-series="3" data-start="11:00" data-end="12:00" data-state="tentative">
            <a href="#week">
              <strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users"/></svg>Portfolio review</strong>
              <span class="event-time"><span class="event-state">Maybe<span class="visually-hidden">, </span></span><time datetime="2027-03-18T11:00">11:00 AM</time> <span class="event-to"><span class="event-dash">– </span><time datetime="2027-03-18T12:00">12:00 PM</time></span></span>
              <span class="event-meta"><span class="event-place">Meeting room</span> <span class="event-cal">Studio<span class="visually-hidden"> calendar</span></span></span>
            </a>
          </li>
        </ol>
      </li>
      <li class="week-day" id="d6" data-day="6">
        <h2><abbr aria-hidden="true">Fri</abbr><span class="day-full">Friday, March</span> <span class="day-number">19</span></h2>
        <ol>
          <li class="event" data-series="3" data-start="15:00" data-end="16:00" data-state="declined">
            <a href="#week">
              <strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users"/></svg>Budget check-in</strong>
              <span class="event-time"><span class="event-state">Declined<span class="visually-hidden">, </span></span><time datetime="2027-03-19T15:00">3:00</time> <span class="event-to"><span class="event-dash">– </span><time datetime="2027-03-19T16:00">4:00 PM</time></span></span>
              <span class="event-meta"><span class="event-place">Meeting room</span> <span class="event-cal">Studio<span class="visually-hidden"> calendar</span></span></span>
            </a>
          </li>
        </ol>
      </li>
      <li class="week-day" id="d7" data-day="7" data-weekend>
        <h2><abbr aria-hidden="true">Sat</abbr><span class="day-full">Saturday, March</span> <span class="day-number">20</span></h2>
        <ol>
          <li class="event" data-series="2" data-start="09:00" data-end="11:00">
            <a href="#week">
              <strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#home"/></svg>Allotment</strong>
              <span class="event-time"><time datetime="2027-03-20T09:00">9:00</time> <span class="event-to"><span class="event-dash">– </span><time datetime="2027-03-20T11:00">11:00 AM</time></span></span>
              <span class="event-meta"><span class="event-place">Plot 14</span> <span class="event-cal">Home<span class="visually-hidden"> calendar</span></span></span>
            </a>
          </li>
        </ol>
      </li>
    </ol>
    <ul class="week-hours" aria-hidden="true">
      <li>7 AM</li>
      <li>8 AM</li>
      <li>9 AM</li>
      <li>10 AM</li>
      <li>11 AM</li>
      <li>12 PM</li>
      <li>1 PM</li>
      <li>2 PM</li>
      <li>3 PM</li>
      <li>4 PM</li>
      <li>5 PM</li>
      <li>6 PM</li>
      <li>7 PM</li>
      <li>8 PM</li>
      <li>9 PM</li>
      <li class="week-now" data-start="10:45">10:40</li>
    </ul>
  </div>
</div>
```

## Month

A table. A narrow day only keeps the icons of its calendars, and the whole cell opens it.

```html
<div class="month-frame">
  <table class="month">
    <caption class="visually-hidden">Two weeks of March 2027. Each day leads to its events.</caption>
    <thead>
      <tr><th scope="col" data-weekend><abbr title="Sunday">Sun</abbr></th><th scope="col"><abbr title="Monday">Mon</abbr></th><th scope="col"><abbr title="Tuesday">Tue</abbr></th><th scope="col"><abbr title="Wednesday">Wed</abbr></th><th scope="col"><abbr title="Thursday">Thu</abbr></th><th scope="col"><abbr title="Friday">Fri</abbr></th><th scope="col" data-weekend><abbr title="Saturday">Sat</abbr></th></tr>
    </thead>
    <tbody>
      <tr>
      <td data-weekend>
        <a class="month-date" href="#week"><time datetime="2027-03-14">14</time><span class="visually-hidden">, Sunday, March, nothing planned</span></a>
      </td>
      <td>
        <a class="month-date" href="#week"><time datetime="2027-03-15">15</time><span class="visually-hidden">, Monday, March, 2 events</span></a>
        <ul>
          <li class="event" data-series="3" data-timed><a href="#week"><strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users"/></svg><time datetime="2027-03-15T09:00">9 AM</time> Stand-up</strong><span class="visually-hidden">, Studio calendar</span></a></li>
          <li class="event" data-series="1" data-timed><a href="#week"><strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#briefcase"/></svg><time datetime="2027-03-15T10:00">10 AM</time> Planting plan</strong><span class="visually-hidden">, Work calendar</span></a></li>
        </ul>
        <span class="month-marks" aria-hidden="true"><span data-series="1"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#briefcase"/></svg></span><span data-series="3"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users"/></svg></span></span>
      </td>
      <td>
        <a class="month-date" href="#week"><time datetime="2027-03-16">16</time><span class="visually-hidden">, Tuesday, March, 3 events</span></a>
        <ul>
          <li class="event" data-series="1" data-span="start" data-days="3"><a href="#week"><strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#briefcase"/></svg><span>Soil survey</span></strong><span class="visually-hidden">, Tuesday, March 16 to Thursday, March 18, Work calendar</span></a></li>
          <li class="event" data-series="1" data-timed><a href="#week"><strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#briefcase"/></svg><time datetime="2027-03-16T09:30">9:30 AM</time> Soil pits</strong><span class="visually-hidden">, Work calendar</span></a></li>
        </ul>
        <a class="month-more" href="#week">+1 more<span class="visually-hidden"> on March 16</span></a>
        <span class="month-marks" aria-hidden="true"><span data-series="1"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#briefcase"/></svg></span><span data-series="3"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users"/></svg></span></span>
      </td>
      <td data-today>
        <a class="month-date" href="#week" aria-current="date"><time datetime="2027-03-17">17</time><span class="visually-hidden">, Wednesday, March, today, 3 events</span></a>
        <ul>
          <li class="event" data-series="1" data-span="middle"><a href="#week"><strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#briefcase"/></svg><span class="visually-hidden">Soil survey</span></strong><span class="visually-hidden">, Tuesday, March 16 to Thursday, March 18, Work calendar</span></a></li>
          <li class="event" data-series="3" data-timed><a href="#week"><strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users"/></svg><time datetime="2027-03-17T09:00">9 AM</time> Stand-up</strong><span class="visually-hidden">, Studio calendar</span></a></li>
        </ul>
        <a class="month-more" href="#week">+1 more<span class="visually-hidden"> on March 17</span></a>
        <span class="month-marks" aria-hidden="true"><span data-series="1"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#briefcase"/></svg></span><span data-series="3"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users"/></svg></span></span>
      </td>
      <td>
        <a class="month-date" href="#week"><time datetime="2027-03-18">18</time><span class="visually-hidden">, Thursday, March, 2 events</span></a>
        <ul>
          <li class="event" data-series="1" data-span="end"><a href="#week"><strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#briefcase"/></svg><span class="visually-hidden">Soil survey</span></strong><span class="visually-hidden">, Tuesday, March 16 to Thursday, March 18, Work calendar</span></a></li>
        </ul>
        <a class="month-more" href="#week">+1 more<span class="visually-hidden"> on March 18</span></a>
        <span class="month-marks" aria-hidden="true"><span data-series="1"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#briefcase"/></svg></span><span data-series="3"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users"/></svg></span></span>
      </td>
      <td>
        <a class="month-date" href="#week"><time datetime="2027-03-19">19</time><span class="visually-hidden">, Friday, March, 1 event</span></a>
        <ul>
          <li class="event" data-series="3" data-timed data-state="declined"><a href="#week"><strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users"/></svg><time datetime="2027-03-19T15:00">3 PM</time> Budget check-in</strong><span class="visually-hidden">, Studio calendar, declined</span></a></li>
        </ul>
        <span class="month-marks" aria-hidden="true"><span data-series="3"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users"/></svg></span></span>
      </td>
      <td data-weekend>
        <a class="month-date" href="#week"><time datetime="2027-03-20">20</time><span class="visually-hidden">, Saturday, March, 1 event</span></a>
        <ul>
          <li class="event" data-series="2" data-timed><a href="#week"><strong class="event-title"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#home"/></svg><time datetime="2027-03-20T09:00">9 AM</time> Allotment</strong><span class="visually-hidden">, Home calendar</span></a></li>
        </ul>
        <span class="month-marks" aria-hidden="true"><span data-series="2"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#home"/></svg></span></span>
      </td>
      </tr>
      <tr>
      <td data-weekend>
        <a class="month-date" href="#week"><time datetime="2027-03-28">28</time><span class="visually-hidden">, Sunday, March, nothing planned</span></a>
      </td>
      <td>
        <a class="month-date" href="#week"><time datetime="2027-03-29">29</time><span class="visually-hidden">, Monday, March, nothing planned</span></a>
      </td>
      <td>
        <a class="month-date" href="#week"><time datetime="2027-03-30">30</time><span class="visually-hidden">, Tuesday, March, nothing planned</span></a>
      </td>
      <td>
        <a class="month-date" href="#week"><time datetime="2027-03-31">31</time><span class="visually-hidden">, Wednesday, March, nothing planned</span></a>
      </td>
      <td data-outside>
        <a class="month-date" href="#week"><time datetime="2027-04-01">1</time><span class="visually-hidden">, Thursday, April, nothing planned</span></a>
      </td>
      <td data-outside>
        <a class="month-date" href="#week"><time datetime="2027-04-02">2</time><span class="visually-hidden">, Friday, April, nothing planned</span></a>
      </td>
      <td data-weekend data-outside>
        <a class="month-date" href="#week"><time datetime="2027-04-03">3</time><span class="visually-hidden">, Saturday, April, nothing planned</span></a>
      </td>
      </tr>
    </tbody>
  </table>
  <div class="month-today">
    <p><a class="link" href="#week">See today</a></p>
  </div>
</div>
```

## Calendars to show

Each calendar has a color, an icon and a name. Unchecking one hides its events in the page, without a script.

```html
<fieldset class="field cal-list">
  <legend>Calendars</legend>
  <label class="check"><input type="checkbox" name="calendar" value="1" checked><span class="cal-key" data-series="1"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#briefcase"/></svg></span><span>Work</span></label>
  <label class="check"><input type="checkbox" name="calendar" value="2" checked><span class="cal-key" data-series="2"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#home"/></svg></span><span>Home</span></label>
  <label class="check"><input type="checkbox" name="calendar" value="3" checked><span class="cal-key" data-series="3"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users"/></svg></span><span>Studio<span class="hint">Shared with 6 people</span></span></label>
</fieldset>
```

## Contract

The server writes the places: the page needs no script.

| Class or element | Role |
|---|---|
| `event` | An entry, on a `<li>`. `data-series`, from 1 to 4, is its calendar. Its link holds the name, the hours, the place, then the name of the calendar. |
| `data-start`, `data-end` | The hours in the week, on 24 hours and rounded to 15 minutes: `09:30`. The text says the exact hour, in the way of the [reader](number.md). |
| `data-lane`, `data-lanes` | Events at the same time share the width: the place of this one, and how many there are. Up to 4. A block is never lower than half an hour: two shorter events that follow each other share the width too. |
| `data-past` | What is over, on an event or on a day. |
| `data-state` | `tentative` or `declined`. Written too, in `event-state`, before the hours. In a month, in the hidden text. |
| `week-frame` | Around `week-days-nav` and `week`. |
| `week-allday` | Events that take the whole day. `data-label` gives the word in front of the strip, `data-day` the first column, `data-days` how many, `data-row` the line, up to 3. |
| `week` | With `data-rows="2"` or `3` when the strip has several lines. |
| `week-day` | A day: `data-day` from 1 to 7 in the order of the reader, `data-weekend`, `data-today`. Its `id` goes from `d1` to `d7`, for the strip of a phone: one week in a page. |
| `week-allday-item` | The same whole-day event, in the list of each of its days, for the narrow forms. |
| `week-now` | The current time, in the list of today and in `week-hours`. |
| `week-free` | On an empty day: a sentence, and a way to add an event. |
| `week-hours` | The hours on the side, from 7 AM to 9 PM. An event before 7 AM or after 10 PM would not show: the week that has one takes `data-hours="all"`, and 24 hours here. An event that goes past midnight is two events. |
| `month` | A `<table>`. On a `<td>`: `data-weekend`, `data-outside` for the days of another month, `data-today`. |
| `month-date` | The number of the day, a link to it. Says how many events there are. |
| `data-timed` | In a month, an event that has an hour: it is quieter. |
| `data-span` | In a month, an event over several days: `start`, `middle`, `end`. On its first cell in each week, `data-days` gives the cells its name may cover. |
| `month-more` | What does not fit: "+2 more". The server counts: when a calendar is hidden, this number does not change. Add `data-submit` to the checkboxes to have the page counted again. |
| `month-marks`, `month-today` | For a narrow month: the icons of the calendars in each day, and what comes under the table. |
| `cal-list`, `cal-key` | The calendars to show, and the mark of one. The `value` of the checkbox is the number of the `data-series`. |

To show other hours in every week, change two numbers in the CSS of the app, and write as many hours in `week-hours`:

```css
.week { --first: 8; --count: 12; }
```

## Rules

| Rule | | Check |
|---|---|---|
| **CAL-01** | A calendar is told by its icon and its name, the color comes second. | review |
| **CAL-02** | The first day of the week and the hours follow the person, like [numbers and dates](number.md). | review |
| **CAL-03** | A declined or tentative event says it in words. A block too short for them keeps its strike or its dashes, and says it to a screen reader. | `check.py`, test |
| **CAL-04** | An event opens a page: it has more to say than a dialog holds, and an address to share. | review |
| **CAL-05** | An event is where its hours say, at any width where the grid shows. | test |
| **CAL-06** | On a phone, today opens first; in another week, its first day. | test |
