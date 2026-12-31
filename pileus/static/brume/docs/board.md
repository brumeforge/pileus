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

## Variants

**The whole width.** `board-wide`, for a chart that covers many periods, or that is alone on its row.

```html
<h2>Storage</h2>
<div class="board">
  <figure class="chart board-wide" data-chart="lines">
    <figcaption>
      <h3>Storage used per month</h3>
      <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
    </figcaption>
    <div class="chart-table" role="region" tabindex="0" aria-label="Storage used per month, as a table">
      <table>
        <thead>
          <tr><th scope="col">Month</th><th scope="col">Storage</th></tr>
        </thead>
        <tbody>
          <tr><th scope="row" data-short="Jan">January 2026</th><td><data class="number" value="702" data-unit="gigabyte">702 GB</data></td></tr>
          <tr><th scope="row" data-short="Feb">February 2026</th><td><data class="number" value="718" data-unit="gigabyte">718 GB</data></td></tr>
          <tr><th scope="row" data-short="Mar">March 2026</th><td><data class="number" value="731" data-unit="gigabyte">731 GB</data></td></tr>
          <tr><th scope="row" data-short="Apr">April 2026</th><td><data class="number" value="749" data-unit="gigabyte">749 GB</data></td></tr>
          <tr><th scope="row" data-short="May">May 2026</th><td><data class="number" value="768" data-unit="gigabyte">768 GB</data></td></tr>
          <tr><th scope="row" data-short="Jun">June 2026</th><td><data class="number" value="781" data-unit="gigabyte">781 GB</data></td></tr>
          <tr><th scope="row" data-short="Jul">July 2026</th><td><data class="number" value="826" data-unit="gigabyte">826 GB</data></td></tr>
          <tr><th scope="row" data-short="Aug">August 2026</th><td><data class="number" value="861" data-unit="gigabyte">861 GB</data></td></tr>
          <tr><th scope="row" data-short="Sep">September 2026</th><td><data class="number" value="884" data-unit="gigabyte">884 GB</data></td></tr>
          <tr><th scope="row" data-short="Oct">October 2026</th><td><data class="number" value="903" data-unit="gigabyte">903 GB</data></td></tr>
          <tr><th scope="row" data-short="Nov">November 2026</th><td><data class="number" value="927" data-unit="gigabyte">927 GB</data></td></tr>
          <tr data-partial><th scope="row" data-short="Dec">December 2026 (in progress)</th><td><data class="number" value="964" data-unit="gigabyte">964 GB</data></td></tr>
        </tbody>
      </table>
    </div>
  </figure>
  <section>
    <h3>Largest groups</h3>
    <p>Storage used, in December</p>
    <table class="ranking">
      <caption class="visually-hidden">Largest groups</caption>
      <tbody>
        <tr><th scope="row">Family</th><td><data class="number" value="402" data-unit="gigabyte">402 GB</data></td></tr>
        <tr><th scope="row">Harbor Association</th><td><data class="number" value="231" data-unit="gigabyte">231 GB</data></td></tr>
        <tr><th scope="row">Morin Garage</th><td><data class="number" value="118" data-unit="gigabyte">118 GB</data></td></tr>
      </tbody>
    </table>
  </section>
  <section>
    <h3>What takes up space</h3>
    <p><data class="number" value="964" data-unit="gigabyte">964 GB</data>, in December</p>
    <table class="share">
      <caption class="visually-hidden">What takes up space</caption>
      <tbody>
        <tr data-series="1"><th scope="row">Photos</th><td><data class="number" value="511" data-unit="gigabyte">511 GB</data></td><td><data class="number" value="53" data-unit="percent">53%</data></td></tr>
        <tr data-series="2"><th scope="row">Documents</th><td><data class="number" value="280" data-unit="gigabyte">280 GB</data></td><td><data class="number" value="29" data-unit="percent">29%</data></td></tr>
        <tr data-series="3"><th scope="row">Mail</th><td><data class="number" value="125" data-unit="gigabyte">125 GB</data></td><td><data class="number" value="13" data-unit="percent">13%</data></td></tr>
        <tr data-series="other"><th scope="row">Other</th><td><data class="number" value="48" data-unit="gigabyte">48 GB</data></td><td><data class="number" value="5" data-unit="percent">5%</data></td></tr>
      </tbody>
    </table>
  </section>
</div>
```

## A whole screen

The settings, a summary in [key figures](figures.md), then titled parts. Everything is visible: nothing hides behind a tab. The site has no server: changing the dates or the grouping there does not change the data. Someone has just chosen "Week".

```html
<body class="page-side">
<a class="skip-link" href="#content">Skip to content</a>
<header class="page-header">
  <a class="brand" href="#home"><img src="/static/logo.svg" width="26" height="26" alt="">Harbor</a>
  <button class="btn" type="button" popovertarget="menu"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#menu-2"/></svg>Menu</button>
  <div class="page-menu" id="menu" popover>
    <nav class="nav" aria-label="Main">
      <ul>
        <li><a href="#activity" aria-current="page"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#activity"/></svg>Overview</a></li>
        <li><a href="#apps"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#apps"/></svg>Services</a></li>
        <li><a href="#file-text"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#file-text"/></svg>Log</a></li>
      </ul>
    </nav>
    <a class="account" href="#account"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#user-circle"/></svg>Camille Roussel</a>
  </div>
</header>
<main id="content">
<form class="board-top" method="get" aria-label="Grouping and dates">
  <h1>Overview</h1>
  <div class="board-by" role="radiogroup" aria-labelledby="overview-by">
    <span id="overview-by">Group by</span>
    <div class="segmented" id="overview-levels">
      <label><input type="radio" name="group" value="day">Day</label>
      <label><input type="radio" name="group" value="week" checked>Week</label>
      <label><input type="radio" name="group" value="month">Month</label>
    </div>
  </div>
  <div class="period" role="group" aria-label="Period" data-max="2026-12-28">
    <input type="hidden" name="hours" data-period-hours value="">
    <button type="button" data-period-step="-1" aria-label="Previous period"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-left"/></svg></button>
    <button type="button" popovertarget="overview-period">
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#calendar"/></svg>
      <span class="period-value">This quarter</span>
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg>
    </button>
    <button type="button" data-period-step="1" aria-label="Next period"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg></button>
    <div class="panel period-panel" popover id="overview-period" role="dialog" aria-label="Choose a period">
      <div class="period-presets">
        <button type="button" data-from="2026-12-28" data-to="2026-12-28" data-hours="13:00-14:00">Last hour</button>
        <button type="button" data-from="2026-12-28" data-to="2026-12-28">Today</button>
        <button type="button" data-from="2026-12-22" data-to="2026-12-28">Last 7 days</button>
        <button type="button" data-from="2026-10-01" data-to="2026-12-31">This quarter</button>
        <button type="button" data-from="2026-01-01" data-to="2026-12-31">This year</button>
        <button type="button" data-from="2022-01-01" data-to="2026-12-31">Last 5 years</button>
      </div>
      <div class="period-custom">
        <div class="period-dates">
          <div class="field"><label for="overview-from">From</label><input class="input" type="date" id="overview-from" name="from" value="2026-10-01"></div>
          <div class="field"><label for="overview-to">To</label><input class="input" type="date" id="overview-to" name="to" value="2026-12-31" aria-describedby="overview-error"></div>
        </div>
        <p class="error" id="overview-error" role="alert"><span hidden>The end date is before the start date</span></p>
        <div class="calendar">
          <button type="button" data-month-step="-1" aria-label="Previous month"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-left"/></svg></button>
          <button type="button" data-month-step="1" aria-label="Next month"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg></button>
        </div>
        <button class="btn btn-primary panel-done" type="button" popovertarget="overview-period" popovertargetaction="hide">View the data</button>
      </div>
    </div>
  </div>
  <button class="btn no-script" type="submit">Apply</button>
</form>
<div id="overview">
  <div class="figures">
    <div><span>Requests</span><strong><data class="number" value="1245853">1,245,853</data></strong><small data-busy="Calculating"><b><data class="number" value="12" data-unit="percent" data-sign>+12%</data></b> compared with last quarter</small></div>
    <div><span>Failed</span><strong><data class="number" value="3935">3,935</data></strong><small><b><data class="number" value="0.32" data-unit="percent">0.32%</data></b> of requests</small></div>
    <div><span>Response time</span><strong><data class="number" value="216" data-unit="millisecond">216 ms</data></strong><small><b class="figures-bad">1 day</b> above the target</small></div>
    <div><span>People per day</span><strong><data class="number" value="53">53</data></strong><small>of 93 accounts</small></div>
  </div>
  <h2>Activity</h2>
  <div class="board" data-chart-together>
    <figure class="chart chart-tall board-main" data-chart="bars">
      <figcaption>
        <h3>Requests per week</h3>
        <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
      </figcaption>
      <div class="chart-table" role="region" tabindex="0" aria-label="Requests per week, as a table">
        <table>
          <thead>
            <tr><th scope="col">Week</th><th scope="col">Successful</th><th scope="col" data-series="fail">Failed</th></tr>
          </thead>
          <tbody>
          <tr data-partial><th scope="row" data-short="Sep 28"><a href="?week=2026-09-28">Week of September 28 (4 days)</a></th><td><data class="number" value="50052">50,052</data></td><td><data class="number" value="108">108</data></td></tr>
          <tr><th scope="row" data-short="Oct 5"><a href="?week=2026-10-05">Week of October 5</a></th><td><data class="number" value="99089">99,089</data></td><td><data class="number" value="222">222</data></td></tr>
          <tr><th scope="row" data-short="Oct 12"><a href="?week=2026-10-12">Week of October 12</a></th><td><data class="number" value="97298">97,298</data></td><td><data class="number" value="210">210</data></td></tr>
          <tr><th scope="row" data-short="Oct 19"><a href="?week=2026-10-19">Week of October 19</a></th><td><data class="number" value="100398">100,398</data></td><td><data class="number" value="225">225</data></td></tr>
          <tr><th scope="row" data-short="Oct 26"><a href="?week=2026-10-26">Week of October 26</a></th><td><data class="number" value="98005">98,005</data></td><td><data class="number" value="207">207</data></td></tr>
          <tr><th scope="row" data-short="Nov 2"><a href="?week=2026-11-02">Week of November 2</a></th><td><data class="number" value="100270">100,270</data></td><td><data class="number" value="221">221</data></td></tr>
          <tr><th scope="row" data-short="Nov 9"><a href="?week=2026-11-09">Week of November 9</a></th><td><data class="number" value="98979">98,979</data></td><td><data class="number" value="199">199</data></td></tr>
          <tr><th scope="row" data-short="Nov 16"><a href="?week=2026-11-16">Week of November 16</a></th><td><data class="number" value="99703">99,703</data></td><td><data class="number" value="230">230</data></td></tr>
          <tr><th scope="row" data-short="Nov 23"><a href="?week=2026-11-23">Week of November 23</a></th><td><data class="number" value="100010">100,010</data></td><td><data class="number" value="221">221</data></td></tr>
          <tr><th scope="row" data-short="Nov 30"><a href="?week=2026-11-30">Week of November 30</a></th><td><data class="number" value="100338">100,338</data></td><td><data class="number" value="216">216</data></td></tr>
          <tr><th scope="row" data-short="Dec 7"><a href="?week=2026-12-07">Week of December 7</a></th><td><data class="number" value="104703">104,703</data></td><td><data class="number" value="219">219</data></td></tr>
          <tr><th scope="row" data-short="Dec 14"><a href="?week=2026-12-14">Week of December 14</a><small>Version 2.4</small></th><td><data class="number" value="96916">96,916</data></td><td><data class="number" value="1457">1,457</data></td></tr>
          <tr><th scope="row" data-short="Dec 21"><a href="?week=2026-12-21">Week of December 21</a></th><td><data class="number" value="89602">89,602</data></td><td><data class="number" value="190">190</data></td></tr>
          <tr data-partial><th scope="row" data-short="Dec 28"><a href="?week=2026-12-28">Week of December 28 (1 day)</a></th><td><data class="number" value="6555">6,555</data></td><td><data class="number" value="10">10</data></td></tr>
          </tbody>
        </table>
      </div>
    </figure>
    <figure class="chart chart-tall board-side" data-chart="lines" data-missing="no full day yet">
      <figcaption>
        <h3>People signed in</h3>
        <p>Each day, on average</p>
        <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
      </figcaption>
      <div class="chart-table" role="region" tabindex="0" aria-label="People signed in, as a table">
        <table>
          <thead>
            <tr><th scope="col">Week</th><th scope="col">People</th></tr>
          </thead>
          <tbody>
          <tr data-partial><th scope="row" data-short="Sep 28">Week of September 28 (4 days)</th><td><data class="number" value="49">49</data></td></tr>
          <tr><th scope="row" data-short="Oct 5">Week of October 5</th><td><data class="number" value="52">52</data></td></tr>
          <tr><th scope="row" data-short="Oct 12">Week of October 12</th><td><data class="number" value="53">53</data></td></tr>
          <tr><th scope="row" data-short="Oct 19">Week of October 19</th><td><data class="number" value="53">53</data></td></tr>
          <tr><th scope="row" data-short="Oct 26">Week of October 26</th><td><data class="number" value="53">53</data></td></tr>
          <tr><th scope="row" data-short="Nov 2">Week of November 2</th><td><data class="number" value="53">53</data></td></tr>
          <tr><th scope="row" data-short="Nov 9">Week of November 9</th><td><data class="number" value="53">53</data></td></tr>
          <tr><th scope="row" data-short="Nov 16">Week of November 16</th><td><data class="number" value="54">54</data></td></tr>
          <tr><th scope="row" data-short="Nov 23">Week of November 23</th><td><data class="number" value="52">52</data></td></tr>
          <tr><th scope="row" data-short="Nov 30">Week of November 30</th><td><data class="number" value="55">55</data></td></tr>
          <tr><th scope="row" data-short="Dec 7">Week of December 7</th><td><data class="number" value="54">54</data></td></tr>
          <tr><th scope="row" data-short="Dec 14">Week of December 14<small>Version 2.4</small></th><td><data class="number" value="53">53</data></td></tr>
          <tr><th scope="row" data-short="Dec 21">Week of December 21</th><td><data class="number" value="50">50</data></td></tr>
          <tr data-partial><th scope="row" data-short="Dec 28">Week of December 28 (1 day)</th><td></td></tr>
          </tbody>
        </table>
      </div>
    </figure>
    <figure class="chart chart-tall board-main" data-chart="lines" data-missing="no full day yet">
      <figcaption>
        <h3>Daily traffic by service</h3>
        <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
      </figcaption>
      <div class="chart-table" role="region" tabindex="0" aria-label="Daily traffic by service, as a table">
        <table>
          <thead>
            <tr><th scope="col">Week</th><th scope="col">Photos</th><th scope="col">Documents</th><th scope="col">Mail</th><th scope="col">Music</th><th scope="col" data-series="other">Other</th></tr>
          </thead>
          <tbody>
          <tr data-partial><th scope="row" data-short="Sep 28">Week of September 28 (4 days)</th><td><data class="number" value="12.3" data-unit="gigabyte">12.3 GB</data></td><td><data class="number" value="7.6" data-unit="gigabyte">7.6 GB</data></td><td><data class="number" value="5.1" data-unit="gigabyte">5.1 GB</data></td><td><data class="number" value="2.7" data-unit="gigabyte">2.7 GB</data></td><td><data class="number" value="2.1" data-unit="gigabyte">2.1 GB</data></td></tr>
          <tr><th scope="row" data-short="Oct 5">Week of October 5</th><td><data class="number" value="13.6" data-unit="gigabyte">13.6 GB</data></td><td><data class="number" value="8.7" data-unit="gigabyte">8.7 GB</data></td><td><data class="number" value="5.8" data-unit="gigabyte">5.8 GB</data></td><td><data class="number" value="3" data-unit="gigabyte">3 GB</data></td><td><data class="number" value="2.4" data-unit="gigabyte">2.4 GB</data></td></tr>
          <tr><th scope="row" data-short="Oct 12">Week of October 12</th><td><data class="number" value="13.6" data-unit="gigabyte">13.6 GB</data></td><td><data class="number" value="8.6" data-unit="gigabyte">8.6 GB</data></td><td><data class="number" value="5.5" data-unit="gigabyte">5.5 GB</data></td><td><data class="number" value="3" data-unit="gigabyte">3 GB</data></td><td><data class="number" value="2.3" data-unit="gigabyte">2.3 GB</data></td></tr>
          <tr><th scope="row" data-short="Oct 19">Week of October 19</th><td><data class="number" value="14" data-unit="gigabyte">14 GB</data></td><td><data class="number" value="8.9" data-unit="gigabyte">8.9 GB</data></td><td><data class="number" value="5.8" data-unit="gigabyte">5.8 GB</data></td><td><data class="number" value="3" data-unit="gigabyte">3 GB</data></td><td><data class="number" value="2.4" data-unit="gigabyte">2.4 GB</data></td></tr>
          <tr><th scope="row" data-short="Oct 26">Week of October 26</th><td><data class="number" value="13.9" data-unit="gigabyte">13.9 GB</data></td><td><data class="number" value="8.8" data-unit="gigabyte">8.8 GB</data></td><td><data class="number" value="5.7" data-unit="gigabyte">5.7 GB</data></td><td><data class="number" value="3" data-unit="gigabyte">3 GB</data></td><td><data class="number" value="2.4" data-unit="gigabyte">2.4 GB</data></td></tr>
          <tr><th scope="row" data-short="Nov 2">Week of November 2</th><td><data class="number" value="14" data-unit="gigabyte">14 GB</data></td><td><data class="number" value="8.8" data-unit="gigabyte">8.8 GB</data></td><td><data class="number" value="5.8" data-unit="gigabyte">5.8 GB</data></td><td><data class="number" value="3" data-unit="gigabyte">3 GB</data></td><td><data class="number" value="2.4" data-unit="gigabyte">2.4 GB</data></td></tr>
          <tr><th scope="row" data-short="Nov 9">Week of November 9</th><td><data class="number" value="14" data-unit="gigabyte">14 GB</data></td><td><data class="number" value="8.8" data-unit="gigabyte">8.8 GB</data></td><td><data class="number" value="5.8" data-unit="gigabyte">5.8 GB</data></td><td><data class="number" value="3" data-unit="gigabyte">3 GB</data></td><td><data class="number" value="2.4" data-unit="gigabyte">2.4 GB</data></td></tr>
          <tr><th scope="row" data-short="Nov 16">Week of November 16</th><td><data class="number" value="14.1" data-unit="gigabyte">14.1 GB</data></td><td><data class="number" value="8.8" data-unit="gigabyte">8.8 GB</data></td><td><data class="number" value="5.8" data-unit="gigabyte">5.8 GB</data></td><td><data class="number" value="3" data-unit="gigabyte">3 GB</data></td><td><data class="number" value="2.4" data-unit="gigabyte">2.4 GB</data></td></tr>
          <tr><th scope="row" data-short="Nov 23">Week of November 23</th><td><data class="number" value="13.8" data-unit="gigabyte">13.8 GB</data></td><td><data class="number" value="8.8" data-unit="gigabyte">8.8 GB</data></td><td><data class="number" value="5.8" data-unit="gigabyte">5.8 GB</data></td><td><data class="number" value="3" data-unit="gigabyte">3 GB</data></td><td><data class="number" value="2.4" data-unit="gigabyte">2.4 GB</data></td></tr>
          <tr><th scope="row" data-short="Nov 30">Week of November 30</th><td><data class="number" value="14.1" data-unit="gigabyte">14.1 GB</data></td><td><data class="number" value="8.9" data-unit="gigabyte">8.9 GB</data></td><td><data class="number" value="5.8" data-unit="gigabyte">5.8 GB</data></td><td><data class="number" value="3" data-unit="gigabyte">3 GB</data></td><td><data class="number" value="2.4" data-unit="gigabyte">2.4 GB</data></td></tr>
          <tr><th scope="row" data-short="Dec 7">Week of December 7</th><td><data class="number" value="14.6" data-unit="gigabyte">14.6 GB</data></td><td><data class="number" value="9.3" data-unit="gigabyte">9.3 GB</data></td><td><data class="number" value="6" data-unit="gigabyte">6 GB</data></td><td><data class="number" value="3.2" data-unit="gigabyte">3.2 GB</data></td><td><data class="number" value="2.5" data-unit="gigabyte">2.5 GB</data></td></tr>
          <tr><th scope="row" data-short="Dec 14">Week of December 14<small>Version 2.4</small></th><td><data class="number" value="15.1" data-unit="gigabyte">15.1 GB</data></td><td><data class="number" value="8.7" data-unit="gigabyte">8.7 GB</data></td><td><data class="number" value="5.6" data-unit="gigabyte">5.6 GB</data></td><td><data class="number" value="3" data-unit="gigabyte">3 GB</data></td><td><data class="number" value="2.4" data-unit="gigabyte">2.4 GB</data></td></tr>
          <tr><th scope="row" data-short="Dec 21">Week of December 21</th><td><data class="number" value="22" data-unit="gigabyte">22 GB</data></td><td><data class="number" value="7.8" data-unit="gigabyte">7.8 GB</data></td><td><data class="number" value="5.3" data-unit="gigabyte">5.3 GB</data></td><td><data class="number" value="2.8" data-unit="gigabyte">2.8 GB</data></td><td><data class="number" value="2.1" data-unit="gigabyte">2.1 GB</data></td></tr>
          <tr data-partial><th scope="row" data-short="Dec 28">Week of December 28 (1 day)</th><td></td><td></td><td></td><td></td><td></td></tr>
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
  </div>
  <h2>Quality of service</h2>
  <div class="board" data-chart-together>
    <figure class="chart" data-chart="bars">
      <figcaption>
        <h3>Failed requests per week</h3>
        <p><data class="number" value="0.32" data-unit="percent">0.32%</data> of all requests</p>
        <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
      </figcaption>
      <div class="chart-table" role="region" tabindex="0" aria-label="Failed requests per week, as a table">
        <table>
          <thead>
            <tr><th scope="col">Week</th><th scope="col" data-series="fail">Failed</th></tr>
          </thead>
          <tbody>
          <tr data-partial><th scope="row" data-short="Sep 28">Week of September 28 (4 days)</th><td><data class="number" value="108">108</data></td></tr>
          <tr><th scope="row" data-short="Oct 5">Week of October 5</th><td><data class="number" value="222">222</data></td></tr>
          <tr><th scope="row" data-short="Oct 12">Week of October 12</th><td><data class="number" value="210">210</data></td></tr>
          <tr><th scope="row" data-short="Oct 19">Week of October 19</th><td><data class="number" value="225">225</data></td></tr>
          <tr><th scope="row" data-short="Oct 26">Week of October 26</th><td><data class="number" value="207">207</data></td></tr>
          <tr><th scope="row" data-short="Nov 2">Week of November 2</th><td><data class="number" value="221">221</data></td></tr>
          <tr><th scope="row" data-short="Nov 9">Week of November 9</th><td><data class="number" value="199">199</data></td></tr>
          <tr><th scope="row" data-short="Nov 16">Week of November 16</th><td><data class="number" value="230">230</data></td></tr>
          <tr><th scope="row" data-short="Nov 23">Week of November 23</th><td><data class="number" value="221">221</data></td></tr>
          <tr><th scope="row" data-short="Nov 30">Week of November 30</th><td><data class="number" value="216">216</data></td></tr>
          <tr><th scope="row" data-short="Dec 7">Week of December 7</th><td><data class="number" value="219">219</data></td></tr>
          <tr><th scope="row" data-short="Dec 14">Week of December 14<small>Version 2.4</small></th><td><data class="number" value="1457">1,457</data></td></tr>
          <tr><th scope="row" data-short="Dec 21">Week of December 21</th><td><data class="number" value="190">190</data></td></tr>
          <tr data-partial><th scope="row" data-short="Dec 28">Week of December 28 (1 day)</th><td><data class="number" value="10">10</data></td></tr>
          </tbody>
        </table>
      </div>
    </figure>
    <figure class="chart" data-chart="lines" data-limit="400" data-missing="no full day yet">
      <figcaption>
        <h3>Response time</h3>
        <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
      </figcaption>
      <div class="chart-table" role="region" tabindex="0" aria-label="Response time, as a table">
        <table>
          <caption>Target: <data class="number" value="400" data-unit="millisecond">400 ms</data></caption>
          <thead>
            <tr><th scope="col">Week</th><th scope="col">95% of requests</th><th scope="col">Median</th></tr>
          </thead>
          <tbody>
          <tr data-partial><th scope="row" data-short="Sep 28">Week of September 28 (4 days)</th><td><data class="number" value="207" data-unit="millisecond">207 ms</data></td><td><data class="number" value="88" data-unit="millisecond">88 ms</data></td></tr>
          <tr><th scope="row" data-short="Oct 5">Week of October 5</th><td><data class="number" value="204" data-unit="millisecond">204 ms</data></td><td><data class="number" value="88" data-unit="millisecond">88 ms</data></td></tr>
          <tr><th scope="row" data-short="Oct 12">Week of October 12</th><td><data class="number" value="206" data-unit="millisecond">206 ms</data></td><td><data class="number" value="88" data-unit="millisecond">88 ms</data></td></tr>
          <tr><th scope="row" data-short="Oct 19">Week of October 19</th><td><data class="number" value="207" data-unit="millisecond">207 ms</data></td><td><data class="number" value="88" data-unit="millisecond">88 ms</data></td></tr>
          <tr><th scope="row" data-short="Oct 26">Week of October 26</th><td><data class="number" value="205" data-unit="millisecond">205 ms</data></td><td><data class="number" value="88" data-unit="millisecond">88 ms</data></td></tr>
          <tr><th scope="row" data-short="Nov 2">Week of November 2</th><td><data class="number" value="204" data-unit="millisecond">204 ms</data></td><td><data class="number" value="88" data-unit="millisecond">88 ms</data></td></tr>
          <tr><th scope="row" data-short="Nov 9">Week of November 9</th><td><data class="number" value="205" data-unit="millisecond">205 ms</data></td><td><data class="number" value="88" data-unit="millisecond">88 ms</data></td></tr>
          <tr><th scope="row" data-short="Nov 16">Week of November 16</th><td><data class="number" value="205" data-unit="millisecond">205 ms</data></td><td><data class="number" value="88" data-unit="millisecond">88 ms</data></td></tr>
          <tr><th scope="row" data-short="Nov 23">Week of November 23</th><td><data class="number" value="205" data-unit="millisecond">205 ms</data></td><td><data class="number" value="88" data-unit="millisecond">88 ms</data></td></tr>
          <tr><th scope="row" data-short="Nov 30">Week of November 30</th><td><data class="number" value="206" data-unit="millisecond">206 ms</data></td><td><data class="number" value="88" data-unit="millisecond">88 ms</data></td></tr>
          <tr><th scope="row" data-short="Dec 7">Week of December 7</th><td><data class="number" value="204" data-unit="millisecond">204 ms</data></td><td><data class="number" value="88" data-unit="millisecond">88 ms</data></td></tr>
          <tr><th scope="row" data-short="Dec 14">Week of December 14<small>Version 2.4</small></th><td><data class="number" value="308" data-unit="millisecond">308 ms</data></td><td><data class="number" value="113" data-unit="millisecond">113 ms</data></td></tr>
          <tr><th scope="row" data-short="Dec 21">Week of December 21</th><td><data class="number" value="237" data-unit="millisecond">237 ms</data></td><td><data class="number" value="104" data-unit="millisecond">104 ms</data></td></tr>
          <tr data-partial><th scope="row" data-short="Dec 28">Week of December 28 (1 day)</th><td></td><td></td></tr>
          </tbody>
        </table>
      </div>
    </figure>
    <section class="board-main">
      <h3>Uptime, last 90 days</h3>
      <p>Orange: slow. Red, taller line: down.</p>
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
    </section>
    <section class="board-side">
      <h3>Slowest pages</h3>
      <p>Response time, <data class="number" value="95" data-unit="percent">95%</data> of requests</p>
      <table class="ranking">
        <caption class="visually-hidden">Slowest pages</caption>
        <tbody>
          <tr><th scope="row"><a href="?page=search">Search in the albums</a></th><td><data class="number" value="1840" data-unit="millisecond">1,840 ms</data></td></tr>
          <tr><th scope="row"><a href="?page=import">Import of a shared folder</a></th><td><data class="number" value="1310" data-unit="millisecond">1,310 ms</data></td></tr>
          <tr><th scope="row"><a href="?page=preview">Preview of a document</a></th><td><data class="number" value="640" data-unit="millisecond">640 ms</data></td></tr>
          <tr><th scope="row"><a href="?page=messages">List of messages</a></th><td><data class="number" value="285" data-unit="millisecond">285 ms</data></td></tr>
          <tr><th scope="row"><a href="?page=home">Home</a></th><td><data class="number" value="120" data-unit="millisecond">120 ms</data></td></tr>
        </tbody>
      </table>
    </section>
  </div>
  <h2>Usage and resources</h2>
  <div class="board">
    <figure class="chart board-main" data-chart="heat" data-unit="requests per hour" data-less="Less" data-more="More">
      <figcaption>
        <h3>When the service is used</h3>
        <p>Requests per hour, on average</p>
        <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
      </figcaption>
      <div class="chart-table" role="region" tabindex="0" aria-label="When the service is used, as a table">
        <table>
          <thead>
            <tr><th scope="col">Day</th><th scope="col" data-short="12 AM">12 AM to 3 AM</th><th scope="col" data-short="3 AM">3 AM to 6 AM</th><th scope="col" data-short="6 AM">6 AM to 9 AM</th><th scope="col" data-short="9 AM">9 AM to 12 PM</th><th scope="col" data-short="12 PM">12 PM to 3 PM</th><th scope="col" data-short="3 PM">3 PM to 6 PM</th><th scope="col" data-short="6 PM">6 PM to 9 PM</th><th scope="col" data-short="9 PM">9 PM to 12 AM</th></tr>
          </thead>
          <tbody>
            <tr><th scope="row" data-short="Mon">Monday</th><td><data class="number" value="38">38</data></td><td><data class="number" value="30">30</data></td><td><data class="number" value="410">410</data></td><td><data class="number" value="1180">1,180</data></td><td><data class="number" value="1120">1,120</data></td><td><data class="number" value="940">940</data></td><td><data class="number" value="520">520</data></td><td><data class="number" value="480">480</data></td></tr>
            <tr><th scope="row" data-short="Tue">Tuesday</th><td><data class="number" value="36">36</data></td><td><data class="number" value="31">31</data></td><td><data class="number" value="420">420</data></td><td><data class="number" value="1210">1,210</data></td><td><data class="number" value="1090">1,090</data></td><td><data class="number" value="960">960</data></td><td><data class="number" value="540">540</data></td><td><data class="number" value="470">470</data></td></tr>
            <tr><th scope="row" data-short="Wed">Wednesday</th><td><data class="number" value="40">40</data></td><td><data class="number" value="29">29</data></td><td><data class="number" value="400">400</data></td><td><data class="number" value="1190">1,190</data></td><td><data class="number" value="1130">1,130</data></td><td><data class="number" value="900">900</data></td><td><data class="number" value="610">610</data></td><td><data class="number" value="500">500</data></td></tr>
            <tr><th scope="row" data-short="Thu">Thursday</th><td><data class="number" value="35">35</data></td><td><data class="number" value="32">32</data></td><td><data class="number" value="430">430</data></td><td><data class="number" value="1160">1,160</data></td><td><data class="number" value="1080">1,080</data></td><td><data class="number" value="930">930</data></td><td><data class="number" value="530">530</data></td><td><data class="number" value="490">490</data></td></tr>
            <tr><th scope="row" data-short="Fri">Friday</th><td><data class="number" value="41">41</data></td><td><data class="number" value="30">30</data></td><td><data class="number" value="390">390</data></td><td><data class="number" value="1090">1,090</data></td><td><data class="number" value="980">980</data></td><td><data class="number" value="720">720</data></td><td><data class="number" value="480">480</data></td><td><data class="number" value="560">560</data></td></tr>
            <tr><th scope="row" data-short="Sat">Saturday</th><td><data class="number" value="52">52</data></td><td><data class="number" value="28">28</data></td><td><data class="number" value="90">90</data></td><td><data class="number" value="380">380</data></td><td><data class="number" value="420">420</data></td><td><data class="number" value="440">440</data></td><td><data class="number" value="620">620</data></td><td><data class="number" value="780">780</data></td></tr>
            <tr><th scope="row" data-short="Sun">Sunday</th><td><data class="number" value="49">49</data></td><td><data class="number" value="27">27</data></td><td><data class="number" value="70">70</data></td><td><data class="number" value="340">340</data></td><td><data class="number" value="450">450</data></td><td><data class="number" value="460">460</data></td><td><data class="number" value="640">640</data></td><td><data class="number" value="700">700</data></td></tr>
          </tbody>
        </table>
      </div>
    </figure>
    <section class="board-side">
      <h3>Resources</h3>
      <p>As of December 28, 2:00 PM</p>
      <div class="quota">
        <label for="quota-memory">Memory</label>
        <p><strong><data class="number" value="11.2">11.2</data></strong> of <data class="number" value="32" data-unit="gigabyte">32 GB</data></p>
        <meter id="quota-memory" min="0" max="32" low="24" high="28.8" optimum="0" value="11.2">11.2 of 32 GB</meter>
      </div>
      <div class="quota">
        <label for="quota-storage">Storage</label>
        <p><strong><data class="number" value="964">964</data></strong> of <data class="number" value="1200" data-unit="gigabyte">1,200 GB</data></p>
        <meter id="quota-storage" min="0" max="1200" low="900" high="1080" optimum="0" value="964">964 of 1,200 GB</meter>
      </div>
      <div class="quota">
        <label for="quota-backups">Remote backups</label>
        <p><strong><data class="number" value="471.6">471.6</data></strong> of <data class="number" value="500" data-unit="gigabyte">500 GB</data></p>
        <meter id="quota-backups" min="0" max="500" low="375" high="450" optimum="0" value="471.6">471.6 of 500 GB</meter>
        <small>Full in about 9 days</small>
      </div>
    </section>
  </div>
</div>
</main>
</body>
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

## Contract

| Class or attribute | Role |
|---|---|
| `<form class="board-top">`, `aria-label` | The title of the page, the grouping, the [period](period.md), and a `no-script` button. |
| `board-by`, `role="radiogroup"`, `aria-labelledby` | Around the words "Group by" and a [segmented control](segmented.md). |
| `<h2>` or `<h3>` | The title of a part, right before its `board`. |
| `<div class="board">` | Required. One surface, cut into cells. One child per cell: the `<figure>` of a [chart](chart.md), or a `<section>` with a title and an optional `<p>`. |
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
