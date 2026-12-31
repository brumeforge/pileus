# Calendar: month

The contract and the rules are in [Calendar](agenda.md): read it first.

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
