# Chart

Show how a measure changes, spreads or compares over time.

- **Use it** when the shape matters more than each value: a rise, a peak, a dip, a habit.
- **Use something else** to look up an exact value ([table](table.md)), or for two or three numbers (a sentence).

The application writes a table. `charts.js` draws it, and "View as table" brings it back. It is separate from `brume.js`, so that only the pages with charts load it, after `brume.js`, which it needs:

```html
<script src="/static/brume/charts.min.js"></script>
```

## Example

Bars: how much, in each period. The parts of one total are stacked.

```html
<figure class="chart" data-chart="bars">
  <figcaption>
    <h3>Requests per day</h3>
    <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
  </figcaption>
  <div class="chart-table" role="region" tabindex="0" aria-label="Requests per day, as a table">
    <table>
      <thead>
        <tr><th scope="col">Day</th><th scope="col">Successful</th><th scope="col" data-series="fail">Failed</th></tr>
      </thead>
      <tbody>
        <tr><th scope="row" data-short="Dec 14"><a href="?day=2026-12-14">Monday, December 14</a></th><td><data class="number" value="15859">15,859</data></td><td><data class="number" value="31">31</data></td></tr>
        <tr><th scope="row" data-short="Dec 15"><a href="?day=2026-12-15">Tuesday, December 15</a></th><td><data class="number" value="16212">16,212</data></td><td><data class="number" value="28">28</data></td></tr>
        <tr><th scope="row" data-short="Dec 16"><a href="?day=2026-12-16">Wednesday, December 16</a></th><td><data class="number" value="14640">14,640</data></td><td><data class="number" value="340">340</data></td></tr>
        <tr><th scope="row" data-short="Dec 17"><a href="?day=2026-12-17">Thursday, December 17</a><small>Version 2.4</small></th><td><data class="number" value="12093">12,093</data></td><td><data class="number" value="1117">1,117</data></td></tr>
        <tr><th scope="row" data-short="Dec 18"><a href="?day=2026-12-18">Friday, December 18</a></th><td><data class="number" value="14425">14,425</data></td><td><data class="number" value="45">45</data></td></tr>
        <tr><th scope="row" data-short="Dec 19"><a href="?day=2026-12-19">Saturday, December 19</a></th><td><data class="number" value="10106">10,106</data></td><td><data class="number" value="14">14</data></td></tr>
        <tr><th scope="row" data-short="Dec 20"><a href="?day=2026-12-20">Sunday, December 20</a></th><td><data class="number" value="10632">10,632</data></td><td><data class="number" value="18">18</data></td></tr>
        <tr><th scope="row" data-short="Dec 21"><a href="?day=2026-12-21">Monday, December 21</a></th><td><data class="number" value="15610">15,610</data></td><td><data class="number" value="30">30</data></td></tr>
        <tr><th scope="row" data-short="Dec 22"><a href="?day=2026-12-22">Tuesday, December 22</a></th><td><data class="number" value="15894">15,894</data></td><td><data class="number" value="26">26</data></td></tr>
        <tr><th scope="row" data-short="Dec 23"><a href="?day=2026-12-23">Wednesday, December 23</a></th><td><data class="number" value="16777">16,777</data></td><td><data class="number" value="33">33</data></td></tr>
        <tr><th scope="row" data-short="Dec 24"><a href="?day=2026-12-24">Thursday, December 24</a></th><td><data class="number" value="13019">13,019</data></td><td><data class="number" value="21">21</data></td></tr>
        <tr><th scope="row" data-short="Dec 25"><a href="?day=2026-12-25">Friday, December 25</a></th><td><data class="number" value="8101">8,101</data></td><td><data class="number" value="9">9</data></td></tr>
        <tr><th scope="row" data-short="Dec 26"><a href="?day=2026-12-26">Saturday, December 26</a></th><td><data class="number" value="8248">8,248</data></td><td><data class="number" value="12">12</data></td></tr>
        <tr><th scope="row" data-short="Dec 27"><a href="?day=2026-12-27">Sunday, December 27</a></th><td><data class="number" value="9025">9,025</data></td><td><data class="number" value="15">15</data></td></tr>
        <tr data-partial><th scope="row" data-short="Dec 28"><a href="?day=2026-12-28">Monday, December 28 (in progress)</a></th><td><data class="number" value="6510">6,510</data></td><td><data class="number" value="10">10</data></td></tr>
      </tbody>
    </table>
  </div>
</figure>
```

## Variants and states

**Lines.** How one or more measures change. A missing value breaks the line. `data-limit` draws a target, and the `<caption>` gives its text.

```html
<figure class="chart" data-chart="lines" data-limit="400" data-missing="not measured">
  <figcaption>
    <h3>Response time</h3>
    <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
  </figcaption>
  <div class="chart-table" role="region" tabindex="0" aria-label="Response time, as a table">
    <table>
      <caption>Target: <data class="number" value="400" data-unit="millisecond">400 ms</data></caption>
      <thead>
        <tr><th scope="col">Day</th><th scope="col">95% of requests</th><th scope="col">Median</th></tr>
      </thead>
      <tbody>
        <tr><th scope="row" data-short="Dec 14">Monday, December 14</th><td><data class="number" value="212" data-unit="millisecond">212 ms</data></td><td><data class="number" value="92" data-unit="millisecond">92 ms</data></td></tr>
        <tr><th scope="row" data-short="Dec 15">Tuesday, December 15</th><td><data class="number" value="208" data-unit="millisecond">208 ms</data></td><td><data class="number" value="90" data-unit="millisecond">90 ms</data></td></tr>
        <tr><th scope="row" data-short="Dec 16">Wednesday, December 16</th><td><data class="number" value="236" data-unit="millisecond">236 ms</data></td><td><data class="number" value="97" data-unit="millisecond">97 ms</data></td></tr>
        <tr><th scope="row" data-short="Dec 17">Thursday, December 17</th><td><data class="number" value="431" data-unit="millisecond">431 ms</data></td><td><data class="number" value="128" data-unit="millisecond">128 ms</data></td></tr>
        <tr><th scope="row" data-short="Dec 18">Friday, December 18</th><td><data class="number" value="284" data-unit="millisecond">284 ms</data></td><td><data class="number" value="104" data-unit="millisecond">104 ms</data></td></tr>
        <tr><th scope="row" data-short="Dec 19">Saturday, December 19</th><td><data class="number" value="205" data-unit="millisecond">205 ms</data></td><td><data class="number" value="88" data-unit="millisecond">88 ms</data></td></tr>
        <tr><th scope="row" data-short="Dec 20">Sunday, December 20</th><td><data class="number" value="199" data-unit="millisecond">199 ms</data></td><td><data class="number" value="86" data-unit="millisecond">86 ms</data></td></tr>
        <tr><th scope="row" data-short="Dec 21">Monday, December 21</th><td><data class="number" value="210" data-unit="millisecond">210 ms</data></td><td><data class="number" value="91" data-unit="millisecond">91 ms</data></td></tr>
        <tr><th scope="row" data-short="Dec 22">Tuesday, December 22</th><td></td><td></td></tr>
        <tr><th scope="row" data-short="Dec 23">Wednesday, December 23</th><td></td><td></td></tr>
        <tr><th scope="row" data-short="Dec 24">Thursday, December 24</th><td><data class="number" value="214" data-unit="millisecond">214 ms</data></td><td><data class="number" value="93" data-unit="millisecond">93 ms</data></td></tr>
        <tr><th scope="row" data-short="Dec 25">Friday, December 25</th><td><data class="number" value="188" data-unit="millisecond">188 ms</data></td><td><data class="number" value="84" data-unit="millisecond">84 ms</data></td></tr>
        <tr><th scope="row" data-short="Dec 26">Saturday, December 26</th><td><data class="number" value="191" data-unit="millisecond">191 ms</data></td><td><data class="number" value="85" data-unit="millisecond">85 ms</data></td></tr>
        <tr><th scope="row" data-short="Dec 27">Sunday, December 27</th><td><data class="number" value="196" data-unit="millisecond">196 ms</data></td><td><data class="number" value="87" data-unit="millisecond">87 ms</data></td></tr>
        <tr data-partial><th scope="row" data-short="Dec 28">Monday, December 28 (in progress)</th><td><data class="number" value="204" data-unit="millisecond">204 ms</data></td><td><data class="number" value="90" data-unit="millisecond">90 ms</data></td></tr>
      </tbody>
    </table>
  </div>
</figure>
```

**Next to the previous period.** `data-series="previous"`: a mark across each bar, or a dashed line.

```html
<figure class="chart" data-chart="bars">
  <figcaption>
    <h3>Spending per month</h3>
    <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
  </figcaption>
  <div class="chart-table" role="region" tabindex="0" aria-label="Spending per month, as a table">
    <table>
      <thead>
        <tr><th scope="col">Month</th><th scope="col">2026</th><th scope="col" data-series="previous">2025</th></tr>
      </thead>
      <tbody>
        <tr><th scope="row" data-short="Jan">January 2026</th><td><data class="number" value="1610" data-currency="EUR">€1,610</data></td><td><data class="number" value="1580" data-currency="EUR">€1,580</data></td></tr>
        <tr><th scope="row" data-short="Feb">February 2026</th><td><data class="number" value="1545" data-currency="EUR">€1,545</data></td><td><data class="number" value="1490" data-currency="EUR">€1,490</data></td></tr>
        <tr><th scope="row" data-short="Mar">March 2026</th><td><data class="number" value="1390" data-currency="EUR">€1,390</data></td><td><data class="number" value="1420" data-currency="EUR">€1,420</data></td></tr>
        <tr><th scope="row" data-short="Apr">April 2026</th><td><data class="number" value="1322" data-currency="EUR">€1,322</data></td><td><data class="number" value="1295" data-currency="EUR">€1,295</data></td></tr>
        <tr><th scope="row" data-short="May">May 2026</th><td><data class="number" value="1348" data-currency="EUR">€1,348</data></td><td><data class="number" value="1410" data-currency="EUR">€1,410</data></td></tr>
        <tr><th scope="row" data-short="Jun">June 2026</th><td><data class="number" value="1405" data-currency="EUR">€1,405</data></td><td><data class="number" value="1380" data-currency="EUR">€1,380</data></td></tr>
        <tr><th scope="row" data-short="Jul">July 2026</th><td><data class="number" value="2060" data-currency="EUR">€2,060</data></td><td><data class="number" value="1870" data-currency="EUR">€1,870</data></td></tr>
        <tr><th scope="row" data-short="Aug">August 2026</th><td><data class="number" value="1985" data-currency="EUR">€1,985</data></td><td><data class="number" value="1905" data-currency="EUR">€1,905</data></td></tr>
        <tr><th scope="row" data-short="Sep">September 2026</th><td><data class="number" value="1475" data-currency="EUR">€1,475</data></td><td><data class="number" value="1440" data-currency="EUR">€1,440</data></td></tr>
        <tr><th scope="row" data-short="Oct">October 2026</th><td><data class="number" value="1366" data-currency="EUR">€1,366</data></td><td><data class="number" value="1420" data-currency="EUR">€1,420</data></td></tr>
        <tr><th scope="row" data-short="Nov">November 2026</th><td><data class="number" value="1420" data-currency="EUR">€1,420</data></td><td><data class="number" value="1455" data-currency="EUR">€1,455</data></td></tr>
        <tr data-partial><th scope="row" data-short="Dec">December 2026 (in progress)</th><td><data class="number" value="1190" data-currency="EUR">€1,190</data></td><td><data class="number" value="1690" data-currency="EUR">€1,690</data></td></tr>
      </tbody>
    </table>
  </div>
</figure>
```

With lines, the previous period is dashed. Here, an empty `data-short` leaves one label every six hours, and the hours to come have no value yet.

```html
<figure class="chart" data-chart="lines" data-missing="not yet">
  <figcaption>
    <h3>Response time today</h3>
    <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
  </figcaption>
  <div class="chart-table" role="region" tabindex="0" aria-label="Response time today, as a table">
    <table>
      <thead>
        <tr><th scope="col">Hour</th><th scope="col">Today</th><th scope="col" data-series="previous">Yesterday</th></tr>
      </thead>
      <tbody>
        <tr><th scope="row" data-short="12 AM">12 AM to 1 AM</th><td><data class="number" value="182" data-unit="millisecond">182 ms</data></td><td><data class="number" value="184" data-unit="millisecond">184 ms</data></td></tr>
        <tr><th scope="row" data-short="">1 AM to 2 AM</th><td><data class="number" value="176" data-unit="millisecond">176 ms</data></td><td><data class="number" value="179" data-unit="millisecond">179 ms</data></td></tr>
        <tr><th scope="row" data-short="">2 AM to 3 AM</th><td><data class="number" value="171" data-unit="millisecond">171 ms</data></td><td><data class="number" value="173" data-unit="millisecond">173 ms</data></td></tr>
        <tr><th scope="row" data-short="">3 AM to 4 AM</th><td><data class="number" value="174" data-unit="millisecond">174 ms</data></td><td><data class="number" value="172" data-unit="millisecond">172 ms</data></td></tr>
        <tr><th scope="row" data-short="">4 AM to 5 AM</th><td><data class="number" value="180" data-unit="millisecond">180 ms</data></td><td><data class="number" value="178" data-unit="millisecond">178 ms</data></td></tr>
        <tr><th scope="row" data-short="">5 AM to 6 AM</th><td><data class="number" value="188" data-unit="millisecond">188 ms</data></td><td><data class="number" value="190" data-unit="millisecond">190 ms</data></td></tr>
        <tr><th scope="row" data-short="6 AM">6 AM to 7 AM</th><td><data class="number" value="205" data-unit="millisecond">205 ms</data></td><td><data class="number" value="211" data-unit="millisecond">211 ms</data></td></tr>
        <tr><th scope="row" data-short="">7 AM to 8 AM</th><td><data class="number" value="231" data-unit="millisecond">231 ms</data></td><td><data class="number" value="228" data-unit="millisecond">228 ms</data></td></tr>
        <tr><th scope="row" data-short="">8 AM to 9 AM</th><td><data class="number" value="262" data-unit="millisecond">262 ms</data></td><td><data class="number" value="249" data-unit="millisecond">249 ms</data></td></tr>
        <tr><th scope="row" data-short="">9 AM to 10 AM</th><td><data class="number" value="284" data-unit="millisecond">284 ms</data></td><td><data class="number" value="263" data-unit="millisecond">263 ms</data></td></tr>
        <tr><th scope="row" data-short="">10 AM to 11 AM</th><td><data class="number" value="291" data-unit="millisecond">291 ms</data></td><td><data class="number" value="270" data-unit="millisecond">270 ms</data></td></tr>
        <tr><th scope="row" data-short="">11 AM to 12 PM</th><td><data class="number" value="279" data-unit="millisecond">279 ms</data></td><td><data class="number" value="266" data-unit="millisecond">266 ms</data></td></tr>
        <tr><th scope="row" data-short="12 PM">12 PM to 1 PM</th><td><data class="number" value="268" data-unit="millisecond">268 ms</data></td><td><data class="number" value="251" data-unit="millisecond">251 ms</data></td></tr>
        <tr><th scope="row" data-short="">1 PM to 2 PM</th><td><data class="number" value="274" data-unit="millisecond">274 ms</data></td><td><data class="number" value="258" data-unit="millisecond">258 ms</data></td></tr>
        <tr data-partial><th scope="row" data-short="">2 PM to 3 PM (in progress)</th><td><data class="number" value="266" data-unit="millisecond">266 ms</data></td><td><data class="number" value="262" data-unit="millisecond">262 ms</data></td></tr>
        <tr><th scope="row" data-short="">3 PM to 4 PM</th><td></td><td><data class="number" value="255" data-unit="millisecond">255 ms</data></td></tr>
        <tr><th scope="row" data-short="">4 PM to 5 PM</th><td></td><td><data class="number" value="247" data-unit="millisecond">247 ms</data></td></tr>
        <tr><th scope="row" data-short="">5 PM to 6 PM</th><td></td><td><data class="number" value="236" data-unit="millisecond">236 ms</data></td></tr>
        <tr><th scope="row" data-short="6 PM">6 PM to 7 PM</th><td></td><td><data class="number" value="229" data-unit="millisecond">229 ms</data></td></tr>
        <tr><th scope="row" data-short="">7 PM to 8 PM</th><td></td><td><data class="number" value="224" data-unit="millisecond">224 ms</data></td></tr>
        <tr><th scope="row" data-short="">8 PM to 9 PM</th><td></td><td><data class="number" value="218" data-unit="millisecond">218 ms</data></td></tr>
        <tr><th scope="row" data-short="">9 PM to 10 PM</th><td></td><td><data class="number" value="207" data-unit="millisecond">207 ms</data></td></tr>
        <tr><th scope="row" data-short="">10 PM to 11 PM</th><td></td><td><data class="number" value="196" data-unit="millisecond">196 ms</data></td></tr>
        <tr><th scope="row" data-short="">11 PM to 12 AM</th><td></td><td><data class="number" value="188" data-unit="millisecond">188 ms</data></td></tr>
      </tbody>
    </table>
  </div>
</figure>
```

**Negative values.** The bars go below zero. Nothing to add.

```html
<figure class="chart" data-chart="bars">
  <figcaption>
    <h3>Left over per month</h3>
    <p>Deposits minus spending</p>
    <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
  </figcaption>
  <div class="chart-table" role="region" tabindex="0" aria-label="Left over per month, as a table">
    <table>
      <thead>
        <tr><th scope="col">Month</th><th scope="col">Left over</th></tr>
      </thead>
      <tbody>
        <tr><th scope="row" data-short="Jan">January 2026</th><td><data class="number" value="295" data-currency="EUR">€295</data></td></tr>
        <tr><th scope="row" data-short="Feb">February 2026</th><td><data class="number" value="360" data-currency="EUR">€360</data></td></tr>
        <tr><th scope="row" data-short="Mar">March 2026</th><td><data class="number" value="515" data-currency="EUR">€515</data></td></tr>
        <tr><th scope="row" data-short="Apr">April 2026</th><td><data class="number" value="583" data-currency="EUR">€583</data></td></tr>
        <tr><th scope="row" data-short="May">May 2026</th><td><data class="number" value="557" data-currency="EUR">€557</data></td></tr>
        <tr><th scope="row" data-short="Jun">June 2026</th><td><data class="number" value="500" data-currency="EUR">€500</data></td></tr>
        <tr><th scope="row" data-short="Jul">July 2026</th><td><data class="number" value="-155" data-currency="EUR">−€155</data></td></tr>
        <tr><th scope="row" data-short="Aug">August 2026</th><td><data class="number" value="-80" data-currency="EUR">−€80</data></td></tr>
        <tr><th scope="row" data-short="Sep">September 2026</th><td><data class="number" value="430" data-currency="EUR">€430</data></td></tr>
        <tr><th scope="row" data-short="Oct">October 2026</th><td><data class="number" value="539" data-currency="EUR">€539</data></td></tr>
        <tr><th scope="row" data-short="Nov">November 2026</th><td><data class="number" value="485" data-currency="EUR">€485</data></td></tr>
        <tr data-partial><th scope="row" data-short="Dec">December 2026 (in progress)</th><td><data class="number" value="715" data-currency="EUR">€715</data></td></tr>
      </tbody>
    </table>
  </div>
</figure>
```

**Series that stand for a state.** `data-series="warning"` for what needs a look, `data-series="fail"` for what failed.

```html
<figure class="chart" data-chart="bars">
  <figcaption>
    <h3>Backups per day</h3>
    <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
  </figcaption>
  <div class="chart-table" role="region" tabindex="0" aria-label="Backups per day, as a table">
    <table>
      <thead>
        <tr><th scope="col">Day</th><th scope="col">Successful</th><th scope="col" data-series="warning">Late</th><th scope="col" data-series="fail">Failed</th></tr>
      </thead>
      <tbody>
        <tr><th scope="row" data-short="Dec 22">Tuesday, December 22</th><td><data class="number" value="14">14</data></td><td><data class="number" value="0">0</data></td><td><data class="number" value="0">0</data></td></tr>
        <tr><th scope="row" data-short="Dec 23">Wednesday, December 23</th><td><data class="number" value="13">13</data></td><td><data class="number" value="1">1</data></td><td><data class="number" value="0">0</data></td></tr>
        <tr><th scope="row" data-short="Dec 24">Thursday, December 24</th><td><data class="number" value="14">14</data></td><td><data class="number" value="0">0</data></td><td><data class="number" value="0">0</data></td></tr>
        <tr><th scope="row" data-short="Dec 25">Friday, December 25</th><td><data class="number" value="11">11</data></td><td><data class="number" value="1">1</data></td><td><data class="number" value="2">2</data></td></tr>
        <tr><th scope="row" data-short="Dec 26">Saturday, December 26</th><td><data class="number" value="12">12</data></td><td><data class="number" value="2">2</data></td><td><data class="number" value="0">0</data></td></tr>
        <tr><th scope="row" data-short="Dec 27">Sunday, December 27</th><td><data class="number" value="14">14</data></td><td><data class="number" value="0">0</data></td><td><data class="number" value="0">0</data></td></tr>
        <tr data-partial><th scope="row" data-short="Dec 28">Monday, December 28 (in progress)</th><td><data class="number" value="9">9</data></td><td><data class="number" value="1">1</data></td><td><data class="number" value="0">0</data></td></tr>
      </tbody>
    </table>
  </div>
</figure>
```

**Several series, on the main chart.** `data-series="1"` to `"4"` keep the color of a series from one chart to another, `other` groups the rest in gray. `chart-tall` gives the drawing more height.

```html
<figure class="chart chart-tall" data-chart="bars">
  <figcaption>
    <h3>Storage added per week</h3>
    <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
  </figcaption>
  <div class="chart-table" role="region" tabindex="0" aria-label="Storage added per week, as a table">
    <table>
      <thead>
        <tr><th scope="col">Week</th><th scope="col" data-series="1">Photos</th><th scope="col" data-series="2">Documents</th><th scope="col" data-series="3">Mail</th><th scope="col" data-series="4">Music</th><th scope="col" data-series="other">Other</th></tr>
      </thead>
      <tbody>
        <tr><th scope="row" data-short="Nov 2">Week of November 2</th><td><data class="number" value="42" data-unit="gigabyte">42 GB</data></td><td><data class="number" value="18" data-unit="gigabyte">18 GB</data></td><td><data class="number" value="9" data-unit="gigabyte">9 GB</data></td><td><data class="number" value="6" data-unit="gigabyte">6 GB</data></td><td><data class="number" value="4" data-unit="gigabyte">4 GB</data></td></tr>
        <tr><th scope="row" data-short="Nov 9">Week of November 9</th><td><data class="number" value="38" data-unit="gigabyte">38 GB</data></td><td><data class="number" value="21" data-unit="gigabyte">21 GB</data></td><td><data class="number" value="8" data-unit="gigabyte">8 GB</data></td><td><data class="number" value="5" data-unit="gigabyte">5 GB</data></td><td><data class="number" value="5" data-unit="gigabyte">5 GB</data></td></tr>
        <tr><th scope="row" data-short="Nov 16">Week of November 16</th><td><data class="number" value="45" data-unit="gigabyte">45 GB</data></td><td><data class="number" value="17" data-unit="gigabyte">17 GB</data></td><td><data class="number" value="10" data-unit="gigabyte">10 GB</data></td><td><data class="number" value="6" data-unit="gigabyte">6 GB</data></td><td><data class="number" value="4" data-unit="gigabyte">4 GB</data></td></tr>
        <tr><th scope="row" data-short="Nov 23">Week of November 23</th><td><data class="number" value="40" data-unit="gigabyte">40 GB</data></td><td><data class="number" value="19" data-unit="gigabyte">19 GB</data></td><td><data class="number" value="9" data-unit="gigabyte">9 GB</data></td><td><data class="number" value="7" data-unit="gigabyte">7 GB</data></td><td><data class="number" value="3" data-unit="gigabyte">3 GB</data></td></tr>
        <tr><th scope="row" data-short="Nov 30">Week of November 30</th><td><data class="number" value="47" data-unit="gigabyte">47 GB</data></td><td><data class="number" value="20" data-unit="gigabyte">20 GB</data></td><td><data class="number" value="8" data-unit="gigabyte">8 GB</data></td><td><data class="number" value="5" data-unit="gigabyte">5 GB</data></td><td><data class="number" value="5" data-unit="gigabyte">5 GB</data></td></tr>
        <tr><th scope="row" data-short="Dec 7">Week of December 7</th><td><data class="number" value="44" data-unit="gigabyte">44 GB</data></td><td><data class="number" value="23" data-unit="gigabyte">23 GB</data></td><td><data class="number" value="11" data-unit="gigabyte">11 GB</data></td><td><data class="number" value="6" data-unit="gigabyte">6 GB</data></td><td><data class="number" value="4" data-unit="gigabyte">4 GB</data></td></tr>
        <tr><th scope="row" data-short="Dec 14">Week of December 14</th><td><data class="number" value="52" data-unit="gigabyte">52 GB</data></td><td><data class="number" value="16" data-unit="gigabyte">16 GB</data></td><td><data class="number" value="9" data-unit="gigabyte">9 GB</data></td><td><data class="number" value="5" data-unit="gigabyte">5 GB</data></td><td><data class="number" value="3" data-unit="gigabyte">3 GB</data></td></tr>
        <tr><th scope="row" data-short="Dec 21">Week of December 21</th><td><data class="number" value="78" data-unit="gigabyte">78 GB</data></td><td><data class="number" value="12" data-unit="gigabyte">12 GB</data></td><td><data class="number" value="7" data-unit="gigabyte">7 GB</data></td><td><data class="number" value="9" data-unit="gigabyte">9 GB</data></td><td><data class="number" value="4" data-unit="gigabyte">4 GB</data></td></tr>
      </tbody>
    </table>
  </div>
</figure>
```

**Distribution.** The general case, or a few exceptions? One bar per range, with no space between them.

```html
<figure class="chart" data-chart="histogram">
  <figcaption>
    <h3>Distribution of response times</h3>
    <p>Requests this week</p>
    <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
  </figcaption>
  <div class="chart-table" role="region" tabindex="0" aria-label="Distribution of response times, as a table">
    <table>
      <thead>
        <tr><th scope="col">Duration</th><th scope="col">Requests</th></tr>
      </thead>
      <tbody>
        <tr><th scope="row" data-short="0">0 to 50 ms</th><td><data class="number" value="4120">4,120</data></td></tr>
        <tr><th scope="row" data-short="50">50 to 100 ms</th><td><data class="number" value="21800">21,800</data></td></tr>
        <tr><th scope="row" data-short="100">100 to 150 ms<small>Median</small></th><td><data class="number" value="38400">38,400</data></td></tr>
        <tr><th scope="row" data-short="150">150 to 200 ms</th><td><data class="number" value="24100">24,100</data></td></tr>
        <tr><th scope="row" data-short="200">200 to 250 ms</th><td><data class="number" value="11600">11,600</data></td></tr>
        <tr><th scope="row" data-short="250">250 to 300 ms</th><td><data class="number" value="6300">6,300</data></td></tr>
        <tr><th scope="row" data-short="300">300 to 350 ms<small>95%</small></th><td><data class="number" value="3900">3,900</data></td></tr>
        <tr><th scope="row" data-short="350">350 to 400 ms</th><td><data class="number" value="2100">2,100</data></td></tr>
        <tr><th scope="row" data-short="400">400 to 450 ms</th><td><data class="number" value="1240">1,240</data></td></tr>
        <tr><th scope="row" data-short="450">450 to 500 ms</th><td><data class="number" value="760">760</data></td></tr>
        <tr><th scope="row" data-short="500">500 to 550 ms</th><td><data class="number" value="540">540</data></td></tr>
        <tr><th scope="row" data-short="550+">550 ms and over</th><td><data class="number" value="410">410</data></td></tr>
      </tbody>
    </table>
  </div>
</figure>
```

**Grid.** At what time? Two entries, such as the days and the hours: the darker, the more there is.

```html
<figure class="chart" data-chart="heat" data-unit="requests per hour" data-less="Less" data-more="More">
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
```

A cell with no measure stays empty, with an outline: it does not pass for a zero.

```html
<figure class="chart" data-chart="heat" data-unit="slow requests" data-missing="not measured" data-less="Less" data-more="More">
  <figcaption>
    <h3>Slow requests by service</h3>
    <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
  </figcaption>
  <div class="chart-table" role="region" tabindex="0" aria-label="Slow requests by service, as a table">
    <table>
      <thead>
        <tr><th scope="col">Service</th><th scope="col" data-short="Jul">July</th><th scope="col" data-short="Aug">August</th><th scope="col" data-short="Sep">September</th><th scope="col" data-short="Oct">October</th><th scope="col" data-short="Nov">November</th><th scope="col" data-short="Dec">December</th></tr>
      </thead>
      <tbody>
        <tr><th scope="row" data-short="Photos">Photos</th><td><data class="number" value="12">12</data></td><td><data class="number" value="9">9</data></td><td><data class="number" value="14">14</data></td><td><data class="number" value="31">31</data></td><td><data class="number" value="18">18</data></td><td><data class="number" value="11">11</data></td></tr>
        <tr><th scope="row" data-short="Docs">Documents</th><td><data class="number" value="4">4</data></td><td><data class="number" value="6">6</data></td><td><data class="number" value="0">0</data></td><td><data class="number" value="8">8</data></td><td><data class="number" value="5">5</data></td><td><data class="number" value="3">3</data></td></tr>
        <tr><th scope="row" data-short="Mail">Mail</th><td></td><td></td><td></td><td><data class="number" value="7">7</data></td><td><data class="number" value="2">2</data></td><td><data class="number" value="0">0</data></td></tr>
      </tbody>
    </table>
  </div>
</figure>
```

**Nothing to show, waiting, failure.** An [empty state](empty.md) or a [spinner](spinner.md) takes the place of the drawing, at the same height. The title of the chart is enough for the empty state. The failure repeats it: it replaces everything else.

```html
<figure class="chart">
  <figcaption><h3>Failed requests</h3></figcaption>
  <div class="empty">
    <p>No failed requests between December 1 and 28.</p>
    <a class="btn" href="?days=90">View the last 90 days</a>
  </div>
</figure>
```

```html
<figure class="chart">
  <figcaption><h3>Traffic by service</h3></figcaption>
  <p class="spinner" role="status">Calculating the traffic</p>
  <div class="empty" role="alert" data-failed hidden>
    <h3>Traffic by service</h3>
    <p>The data could not be read.</p>
    <a class="btn" href="?">Try again</a>
  </div>
  <a class="no-script" href="?traffic">Calculate the traffic</a>
</figure>
```

The same failure, once it shows:

```html
<figure class="chart">
  <div class="empty" role="alert">
    <h3>Traffic by service</h3>
    <p>The data could not be read.</p>
    <a class="btn" href="?">Try again</a>
  </div>
</figure>
```

## Contract

| Class or attribute | Role |
|---|---|
| `<figure class="chart">` | Required. `chart-tall` as well for the main chart and its neighbors on the same row. |
| `data-chart` | Required, except when there is nothing to draw. `bars`, `lines`, `histogram` or `heat`. |
| `<figcaption>` | Required. A title, `<h2>`, `<h3>` or `<h4>`, which also names the drawing. An optional `<p>` says more about the measure. |
| `data-chart-switch`, `hidden` | Required, on the "View as table" button: the text of the other state. The script shows the button. |
| `chart-table`, `role="region"`, `tabindex="0"`, `aria-label` | Required, around the table, which scrolls when it is long. |
| `<thead>` | One row only. The first cell names the periods, each of the next ones a series. The legend is made from it. |
| `data-series` | On the header of a series, what it stands for: `fail`, `warning`, `other`, `previous`, or `1` to `4` to keep its color from one chart to another. Without it, the colors follow the order. |
| `<data class="number">` | In each cell: a [number or an amount](number.md). The axis and the total above the tallest bar are written like the first one, with its currency or its unit. An empty cell: no measure. |
| `data-value` | On a cell without a `<data>`, the older way: the number, with a decimal point. The application then writes the text itself, and `data-unit` on the `<figure>` gives the unit of the axis, always after the number. |
| `data-short` | On the header of a row or a column: the short text of the axis. Empty: no text at that place. |
| `<small>` | In the header of a row: an event, marked with a vertical line. |
| `<a>` | In the header of a row: a click on the drawing leads there. |
| `data-partial` | On the row of an incomplete period: pale bar, dotted line. The header says it too. |
| `data-unit` | For a grid, the name of what is counted. |
| `data-limit`, `<caption>` | A target, and its text in the caption of the table: "Target: 400 ms". |
| `data-missing` | What to read for an empty cell. Required if there can be some. |
| `data-less`, `data-more` | For a grid: both ends of the scale. |

## Rules

| Rule | | Check |
|---|---|---|
| **GRA-01** | The title names the measure, and the period when it is a total: "Response time", "Requests per day". | review |
| **GRA-02** | Four series at most, then "Other", in gray. | `check.py`, review |
| **GRA-03** | A series keeps its color everywhere. Red and orange are reserved for failures and warnings. | review |
| **GRA-04** | The scale always starts from zero. A single scale per chart. | test |
| **GRA-05** | A missing measure is not a zero: the cell stays empty. | test |
| **GRA-06** | Bars show totals, lines show averages. The current day does not count in the average of its week or its month. | review |
| **GRA-07** | No pie chart: two close shares cannot be compared in it. Use a [share of a total](share.md). | review |
| **GRA-08** | The table holds everything that the drawing says. | test |
| **GRA-09** | The axis, the bars, the values and the table write an amount the same way. | test |

## Keyboard and screen readers

- The drawing is a single stop of the <kbd>Tab</kbd> key. The arrows go from one period to another, <kbd>Home</kbd> and <kbd>End</kbd> to both ends, <kbd>Esc</kbd> closes the values. <kbd>Enter</kbd> follows the link of the row; a click with <kbd>Ctrl</kbd> opens it in another tab.
- In a grid, the up and down arrows change the day.
- It is announced as a slider, with its title and, at each place, the period and all its values.
- With a finger, a touch shows the values without following the link, which is in the table.

## Without JavaScript, with htmx

Without a script, the table is read in the place of the drawing, at the same height.

A response replaces the whole `<figure>`, or what holds it. A chart that arrives after the page:

```html
<figure class="chart" hx-get="/charts/traffic" hx-trigger="load" hx-swap="outerHTML">
  <figcaption><h3>Traffic by service</h3></figcaption>
  <p class="spinner" role="status">Calculating the traffic</p>
  <div class="empty" role="alert" data-failed hidden>
    <h3>Traffic by service</h3>
    <p>The data could not be read.</p>
    <a class="btn" href="?">Try again</a>
  </div>
</figure>
```

For a chart that updates, `data-busy` on the `<p>` of the `<figcaption>` gives the sentence of the [wait](spinner.md), and the old drawing fades, after one second. `hx-indicator` targets the `<figure>`.
