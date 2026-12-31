# Table: variants and states

The contract and the rules are in [Table](table.md): read it first.

## Variants and states

**Simple.** Without selection or pages, the table is enough, in a `<div>`. A column of numbers carries `number`, on the header and on each cell.

```html
<div class="table">
  <table>
    <caption class="visually-hidden">Groups</caption>
    <thead>
      <tr><th scope="col">Name</th><th scope="col" class="number">People</th><th scope="col">Created</th></tr>
    </thead>
    <tbody>
      <tr><th scope="row"><a href="#example">Friends</a></th><td class="number" data-label="People:"><data class="number" value="11">11</data></td><td data-label="Created on"><time datetime="2025-01-12">Jan 12, 2025</time></td></tr>
      <tr><th scope="row"><a href="#example">Media</a></th><td class="number" data-label="People:"><data class="number" value="8">8</data></td><td data-label="Created on"><time datetime="2026-06-19">Jun 19, 2026</time></td></tr>
    </tbody>
  </table>
</div>
```

**With an avatar.** Before the name, to recognize a person or a group at a glance.

```html
<div class="table">
  <table>
    <caption class="visually-hidden">People of the Friends group</caption>
    <thead>
      <tr><th scope="col">Name</th><th scope="col">Last sign-in</th></tr>
    </thead>
    <tbody>
      <tr><th scope="row"><span class="avatar" aria-hidden="true">SM</span><a href="#example">Sacha Morel</a><small>sacha@example.org</small></th><td data-label="Seen:"><time datetime="2026-12-12">Dec 12, 2026</time></td></tr>
      <tr><th scope="row"><span class="avatar" aria-hidden="true">JP</span><a href="#example">Jeanne Petit</a><small>jeanne@example.org</small></th><td data-label="Seen:">Never</td></tr>
    </tbody>
  </table>
</div>
```

**Without a frame.** `table-plain` removes the frame and the ground of the header, and lines the text up with the title of the page. For reading on the page of an item, above all when several tables follow each other.

```html
<div class="table table-plain">
  <table>
    <caption class="visually-hidden">Last sign-ins</caption>
    <thead>
      <tr><th scope="col">Application</th><th scope="col">Device</th><th scope="col">Date</th></tr>
    </thead>
    <tbody>
      <tr><th scope="row"><a href="#example">Photos</a></th><td>Office computer</td><td><time datetime="2026-12-28T09:12">Today, 9:12 AM</time></td></tr>
      <tr><th scope="row"><a href="#example">Shared documents</a></th><td>Phone</td><td><time datetime="2026-12-27T21:03">Yesterday, 9:03 PM</time></td></tr>
    </tbody>
  </table>
</div>
```

**With sums.** In a `<tfoot>`, under the lines they add up. `table-sum` marks the rows that count: the total, what is left to pay.

```html
<div class="table table-plain">
  <table>
    <caption class="visually-hidden">Lines of order 2417</caption>
    <thead>
      <tr><th scope="col">Item</th><th scope="col" class="number">Quantity</th><th scope="col" class="number">Unit price</th><th scope="col" class="number">Amount</th></tr>
    </thead>
    <tbody>
      <tr><th scope="row">Oak board<small>Planed, 8 ft</small></th><td class="number" data-label="Quantity">6</td><td class="number" data-label="Each">$41.00</td><td class="number">$246.00</td></tr>
      <tr><th scope="row">Workshop labor</th><td class="number" data-label="Quantity">3 h</td><td class="number" data-label="Each">$52.00</td><td class="number">$156.00</td></tr>
    </tbody>
    <tfoot>
      <tr><th scope="row" colspan="3">Subtotal</th><td class="number">$402.00</td></tr>
      <tr><th scope="row" colspan="3">Sales tax, 5%</th><td class="number">$20.10</td></tr>
      <tr class="table-sum"><th scope="row" colspan="3">Total</th><td class="number">$422.10</td></tr>
      <tr><th scope="row" colspan="3">Deposit paid</th><td class="number">−$120.00</td></tr>
      <tr class="table-sum"><th scope="row" colspan="3">Left to pay</th><td class="number">$302.10</td></tr>
    </tfoot>
  </table>
</div>
```

**One level per row.** `table-levels` gives each row its level, among the same two to four: one column for each, and nothing to open. On a narrow screen, the levels go under the name, written out. For two or three rows, take groups of [radio buttons](check.md); for more than four levels, a list in each row.

```html
<form class="form" method="post" novalidate>
  <div class="table table-plain table-levels">
    <table>
      <caption class="visually-hidden">Level of each group</caption>
      <thead>
        <tr><th scope="col">Group</th><th scope="col">No access</th><th scope="col">Read</th><th scope="col">Write</th><th scope="col">Manage</th></tr>
      </thead>
      <tbody>
        <tr>
          <th scope="row">Board of directors<small>14 people</small></th>
          <td><label class="check"><input type="radio" name="board" value="none"><span>No access<span class="visually-hidden"> for Board of directors</span></span></label></td>
          <td><label class="check"><input type="radio" name="board" value="read"><span>Read<span class="visually-hidden"> for Board of directors</span></span></label></td>
          <td><label class="check"><input type="radio" name="board" value="write"><span>Write<span class="visually-hidden"> for Board of directors</span></span></label></td>
          <td><label class="check"><input type="radio" name="board" value="manage" checked><span>Manage<span class="visually-hidden"> for Board of directors</span></span></label></td>
        </tr>
        <tr>
          <th scope="row">Volunteers<small>86 people</small></th>
          <td><label class="check"><input type="radio" name="volunteers" value="none"><span>No access<span class="visually-hidden"> for Volunteers</span></span></label></td>
          <td><label class="check"><input type="radio" name="volunteers" value="read" checked><span>Read<span class="visually-hidden"> for Volunteers</span></span></label></td>
          <td><label class="check"><input type="radio" name="volunteers" value="write"><span>Write<span class="visually-hidden"> for Volunteers</span></span></label></td>
          <td><label class="check"><input type="radio" name="volunteers" value="manage"><span>Manage<span class="visually-hidden"> for Volunteers</span></span></label></td>
        </tr>
        <tr>
          <th scope="row">Treasury<small>3 people</small></th>
          <td><label class="check"><input type="radio" name="treasury" value="none"><span>No access<span class="visually-hidden"> for Treasury</span></span></label></td>
          <td><label class="check"><input type="radio" name="treasury" value="read"><span>Read<span class="visually-hidden"> for Treasury</span></span></label></td>
          <td><label class="check"><input type="radio" name="treasury" value="write" checked><span>Write<span class="visually-hidden"> for Treasury</span></span></label></td>
          <td><label class="check"><input type="radio" name="treasury" value="manage"><span>Manage<span class="visually-hidden"> for Treasury</span></span></label></td>
        </tr>
        <tr>
          <th scope="row">Summer trainees of the workshop, second year<small>9 people</small></th>
          <td><label class="check"><input type="radio" name="trainees" value="none" checked><span>No access<span class="visually-hidden"> for Summer trainees of the workshop, second year</span></span></label></td>
          <td><label class="check"><input type="radio" name="trainees" value="read"><span>Read<span class="visually-hidden"> for Summer trainees of the workshop, second year</span></span></label></td>
          <td><label class="check"><input type="radio" name="trainees" value="write"><span>Write<span class="visually-hidden"> for Summer trainees of the workshop, second year</span></span></label></td>
          <td><label class="check"><input type="radio" name="trainees" value="manage"><span>Manage<span class="visually-hidden"> for Summer trainees of the workshop, second year</span></span></label></td>
        </tr>
        <tr>
          <th scope="row">Owners<small>They always manage everything</small></th>
          <td><label class="check"><input type="radio" name="owners" value="none" disabled><span>No access<span class="visually-hidden"> for Owners</span></span></label></td>
          <td><label class="check"><input type="radio" name="owners" value="read" disabled><span>Read<span class="visually-hidden"> for Owners</span></span></label></td>
          <td><label class="check"><input type="radio" name="owners" value="write" disabled><span>Write<span class="visually-hidden"> for Owners</span></span></label></td>
          <td><label class="check"><input type="radio" name="owners" value="manage" checked disabled><span>Manage<span class="visually-hidden"> for Owners</span></span></label></td>
        </tr>
      </tbody>
    </table>
  </div>
  <div class="actions">
    <button class="btn btn-primary" type="submit">Save the levels</button>
  </div>
</form>
```

**Filtered, in the middle of a long list.** Above the table, `results` carries the count and the link that removes the [filters](filters.md). Below, both arrows lead somewhere, and a `<span>` takes the place of the skipped pages.

```html
<div class="results">
  <p role="status">371 of <data class="number" value="1208">1,208</data> sign-ins</p>
  <a class="link" href="?sort=date">Remove the filters</a>
</div>
<div class="table">
  <table>
    <caption class="visually-hidden">Sign-ins</caption>
    <thead>
      <tr>
        <th scope="col">Person</th>
        <th scope="col">Application</th>
        <th scope="col" aria-sort="ascending"><a id="sort-date" href="?application=photos&amp;sort=-date">Date<svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#arrow-up"/></svg></a></th>
      </tr>
    </thead>
    <tbody>
      <tr><th scope="row"><a href="#example">Noé Lambert</a></th><td>Photos</td><td><time datetime="2026-03-02">Mar 2, 2026</time></td></tr>
      <tr><th scope="row"><a href="#example">Camille Roussel</a></th><td>Photos</td><td><time datetime="2026-03-04">Mar 4, 2026</time></td></tr>
    </tbody>
  </table>
  <nav class="table-pages" aria-label="Pages of sign-ins">
    <p>101 to 120 of 371</p>
    <div class="pages">
      <a id="signins-previous" href="?application=photos&amp;sort=date&amp;page=5" rel="prev" aria-label="Previous page"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-left"/></svg></a>
      <a id="signins-1" href="?application=photos&amp;sort=date&amp;page=1" aria-label="Page 1">1</a>
      <span>…</span>
      <a id="signins-5" href="?application=photos&amp;sort=date&amp;page=5" aria-label="Page 5">5</a>
      <a id="signins-6" href="?application=photos&amp;sort=date&amp;page=6" aria-current="page" aria-label="Page 6">6</a>
      <a id="signins-7" href="?application=photos&amp;sort=date&amp;page=7" aria-label="Page 7">7</a>
      <span>…</span>
      <a id="signins-19" href="?application=photos&amp;sort=date&amp;page=19" aria-label="Page 19">19</a>
      <a id="signins-next" href="?application=photos&amp;sort=date&amp;page=7" rel="next" aria-label="Next page"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg></a>
    </div>
  </nav>
</div>
```

The example shows only two of the twenty rows of the page.

**Grouped.** One `<tbody>` per group, opened by a row that names it, says how many it holds and, if the column adds up, its subtotal. The row stays at the top of the screen while the group goes by. Above the table, `results` carries the count, the total and the choice of the grouping.

```html
<form id="spending-filters" method="get"></form>
<div class="results">
  <p role="status">41 expenses <span>Total: <strong><data class="number" value="1284.30" data-currency="EUR">€1,284.30</data></strong></span></p>
  <label class="results-group">Group by
    <select class="input" id="spending-group" name="group" form="spending-filters" data-submit>
      <option value="">None</option>
      <optgroup label="By date">
        <option value="day">Day</option>
        <option value="week">Week</option>
        <option value="month" selected>Month</option>
        <option value="quarter">Quarter</option>
        <option value="year">Year</option>
      </optgroup>
      <optgroup label="By criterion">
        <option value="category">Category</option>
        <option value="payer">Paid by</option>
      </optgroup>
    </select>
  </label>
</div>
<div class="table">
  <table>
    <caption class="visually-hidden">Expenses by month</caption>
    <thead>
      <tr><th scope="col">Expense</th><th scope="col">Paid by</th><th scope="col">Date</th><th scope="col" class="number">Amount</th></tr>
    </thead>
    <tbody>
      <tr class="table-group"><th scope="rowgroup" colspan="3">December 2026 <span>2 expenses</span></th><td class="number"><data class="number" value="71.88" data-currency="EUR">€71.88</data></td></tr>
      <tr><th scope="row"><a href="#example">Lenoir Grocery</a><small>Groceries</small></th><td>Théo</td><td><time datetime="2026-12-26">Dec 26, 2026</time></td><td class="number"><data class="number" value="29.64" data-currency="EUR">€29.64</data></td></tr>
      <tr><th scope="row"><a href="#example">Halles Market</a><small>Groceries</small></th><td>Louis</td><td><time datetime="2026-12-26">Dec 26, 2026</time></td><td class="number"><data class="number" value="42.24" data-currency="EUR">€42.24</data></td></tr>
    </tbody>
    <tbody>
      <tr class="table-group"><th scope="rowgroup" colspan="3">November 2026 <span>39 expenses</span></th><td class="number"><data class="number" value="1212.42" data-currency="EUR">€1,212.42</data></td></tr>
      <tr><th scope="row"><a href="#example">Vasseur &amp; Sons Joinery</a><small>Renovation</small></th><td>Camille</td><td><time datetime="2026-11-29">Nov 29, 2026</time></td><td class="number"><data class="number" value="480.00" data-currency="EUR">€480.00</data></td></tr>
    </tbody>
  </table>
</div>
```

The example shows only one of the 39 rows of November.

**With rows that open.** The name opens the row in place: its details are in the row that follows. For a few facts to read from one row to the next, without losing the list: a log, runs, mailings. Use the page of the item instead for what can be changed, is shared by an address or is longer than a screen, and the [disclosure](disclosure.md) outside a table.

```html
<div class="table">
  <table>
    <caption class="visually-hidden">Runs</caption>
    <thead>
      <tr><th scope="col">Task</th><th scope="col">Started</th><th scope="col">Duration</th><th scope="col">Result</th></tr>
    </thead>
    <tbody>
      <tr>
        <th scope="row" aria-label="Off-site copy"><details open><summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg><span>Off-site copy<small>Every night</small></span></summary></details></th>
        <td><time datetime="2026-12-29T03:30">Today, 3:30 AM</time></td>
        <td data-label="Duration:">2 min</td>
        <td><span class="badge badge-danger">Failed</span></td>
      </tr>
      <tr class="table-detail">
        <td colspan="4">
          <p>The destination is full: <data class="number" value="3.2" data-unit="gigabyte">3.2 GB</data> more is needed. The files already copied are kept.</p>
          <dl class="facts">
            <div><dt>Destination</dt><dd><code>sftp://vault.example.org/home</code></dd></div>
            <div><dt>Copied before it stopped</dt><dd><data class="number" value="11208">11,208</data> of <data class="number" value="18204">18,204</data> files</dd></div>
            <div><dt>Next try</dt><dd>Tomorrow at 3:30 AM</dd></div>
          </dl>
          <a class="link" href="#example">Open the full log</a>
        </td>
      </tr>
      <tr>
        <th scope="row" aria-label="Photo backup"><details><summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg><span>Photo backup<small>Every night</small></span></summary></details></th>
        <td><time datetime="2026-12-29T02:00">Today, 2:00 AM</time></td>
        <td data-label="Duration:">14 min</td>
        <td>Successful</td>
      </tr>
      <tr class="table-detail">
        <td colspan="4">
          <dl class="facts">
            <div><dt>Content</dt><dd>214 changed files, <data class="number" value="1.8" data-unit="gigabyte">1.8 GB</data></dd></div>
            <div><dt>Started by</dt><dd>The nightly schedule</dd></div>
          </dl>
        </td>
      </tr>
      <tr>
        <th scope="row">Cleanup of old versions<small>Every Monday</small></th>
        <td><time datetime="2026-12-28T04:00">Yesterday, 4:00 AM</time></td>
        <td data-label="Duration:">None</td>
        <td>Skipped</td>
      </tr>
    </tbody>
  </table>
</div>
```

A row that has nothing more to show has no arrow: its name stays in line with the others. Several rows can stay open.

**With rows that open, a selection, groups and a menu.** Selecting a row tints its details too. A run in progress cannot run again: its checkbox is disabled.

```html
<form class="table" method="post">
  <div class="table-bar">
    <p role="status" data-one="1 run selected" data-other="{n} runs selected">3 runs</p>
    <div class="actions">
      <button class="btn" type="submit">Run again</button>
    </div>
  </div>
  <table>
    <caption class="visually-hidden">Runs by day</caption>
    <thead>
      <tr>
        <th scope="col" class="table-select"><label class="check"><input type="checkbox" data-select-all><span class="visually-hidden">Select all on this page</span></label></th>
        <th scope="col">Task</th>
        <th scope="col" aria-sort="descending"><a id="sort-started" href="?sort=started">Started<svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#arrow-down"/></svg></a></th>
        <th scope="col">Result</th>
        <th scope="col" class="table-menu"><span class="visually-hidden">Actions</span></th>
      </tr>
    </thead>
    <tbody>
      <tr class="table-group"><th scope="rowgroup" colspan="5">Today <span>2 runs</span></th></tr>
      <tr>
        <td class="table-select"><label class="check"><input type="checkbox" name="run" value="mail" disabled><span class="visually-hidden">Select Mail archive</span></label></td>
        <th scope="row">Mail archive<small>Every morning</small></th>
        <td><time datetime="2026-12-29T09:00">9:00 AM</time></td>
        <td><span class="badge badge-info">In progress</span></td>
        <td class="table-menu">
          <button class="btn btn-quiet btn-icon" type="button" popovertarget="run-mail" aria-label="Actions for Mail archive"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#dots"/></svg></button>
          <div class="menu" id="run-mail" popover>
            <ul>
              <li><button type="button" autofocus><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#player-pause"/></svg>Pause the task</button></li>
            </ul>
          </div>
        </td>
      </tr>
      <tr>
        <td class="table-select"><label class="check"><input type="checkbox" name="run" value="documents" checked><span class="visually-hidden">Select Document copy</span></label></td>
        <th scope="row" aria-label="Document copy"><details open><summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg><span>Document copy<small>Every night</small></span></summary></details></th>
        <td><time datetime="2026-12-29T03:30">3:30 AM</time></td>
        <td><span class="badge badge-danger">Failed</span></td>
        <td class="table-menu">
          <button class="btn btn-quiet btn-icon" type="button" popovertarget="run-documents" aria-label="Actions for Document copy"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#dots"/></svg></button>
          <div class="menu" id="run-documents" popover>
            <ul>
              <li><button type="button" autofocus><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#player-play"/></svg>Run the task again</button></li>
              <li><button type="button"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#player-pause"/></svg>Pause the task</button></li>
            </ul>
          </div>
        </td>
      </tr>
      <tr class="table-detail">
        <td colspan="5">
          <p>The destination did not respond after three tries.</p>
        </td>
      </tr>
    </tbody>
    <tbody>
      <tr class="table-group"><th scope="rowgroup" colspan="5">Yesterday <span>1 run</span></th></tr>
      <tr>
        <td class="table-select"><label class="check"><input type="checkbox" name="run" value="music"><span class="visually-hidden">Select Music backup</span></label></td>
        <th scope="row" aria-label="Music backup"><details><summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg><span>Music backup<small>Every night</small></span></summary></details></th>
        <td><time datetime="2026-12-28T02:00">2:00 AM</time></td>
        <td>Successful</td>
        <td class="table-menu">
          <button class="btn btn-quiet btn-icon" type="button" popovertarget="run-music" aria-label="Actions for Music backup"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#dots"/></svg></button>
          <div class="menu" id="run-music" popover>
            <ul>
              <li><button type="button" autofocus><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#player-play"/></svg>Run the task again</button></li>
              <li><button type="button"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#player-pause"/></svg>Pause the task</button></li>
            </ul>
          </div>
        </td>
      </tr>
      <tr class="table-detail">
        <td colspan="5">
          <dl class="facts">
            <div><dt>Content</dt><dd>214 changed files, <data class="number" value="1.8" data-unit="gigabyte">1.8 GB</data></dd></div>
            <div><dt>Started by</dt><dd>The nightly schedule</dd></div>
          </dl>
        </td>
      </tr>
    </tbody>
  </table>
</form>
```

**With rows that open, and details loaded on opening.** Three states, written in the row of the details: the wait, the failure, nothing to show. The HTML that loads the details is given [with htmx](table.md#without-javascript-with-htmx).

```html
<div class="table">
  <table>
    <caption class="visually-hidden">Mailings</caption>
    <thead>
      <tr><th scope="col">Mailing</th><th scope="col">Date</th></tr>
    </thead>
    <tbody>
      <tr>
        <th scope="row" aria-label="December reminder"><details open><summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg><span>December reminder<small>By email</small></span></summary></details></th>
        <td><time datetime="2026-12-29">Dec 29, 2026</time></td>
      </tr>
      <tr class="table-detail">
        <td colspan="2">
          <p class="spinner" role="status">Loading the details</p>
          <a class="link no-script" href="?open=december">See the details</a>
        </td>
      </tr>
      <tr>
        <th scope="row" aria-label="November reminder"><details open><summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg><span>November reminder<small>By email</small></span></summary></details></th>
        <td><time datetime="2026-11-29">Nov 29, 2026</time></td>
      </tr>
      <tr class="table-detail">
        <td colspan="2">
          <p role="alert" data-failed>The details cannot be shown: the server did not respond. <a href="?open=november">Try again</a></p>
        </td>
      </tr>
      <tr>
        <th scope="row" aria-label="October reminder"><details open><summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg><span>October reminder<small>By email</small></span></summary></details></th>
        <td><time datetime="2026-10-29">Oct 29, 2026</time></td>
      </tr>
      <tr class="table-detail">
        <td colspan="2">
          <p class="muted">No reply received.</p>
        </td>
      </tr>
    </tbody>
  </table>
</div>
```

**With rows that open, without a frame.**

```html
<div class="table table-plain">
  <table>
    <caption class="visually-hidden">Latest copies</caption>
    <thead>
      <tr><th scope="col">Copy</th><th scope="col">Date</th></tr>
    </thead>
    <tbody>
      <tr>
        <th scope="row" aria-label="To the office"><details open><summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg><span>To the office<small>Once a month</small></span></summary></details></th>
        <td><time datetime="2026-12-01">Dec 1, 2026</time></td>
      </tr>
      <tr class="table-detail">
        <td colspan="2">
          <dl class="facts">
            <div><dt>Content</dt><dd>214 changed files, <data class="number" value="1.8" data-unit="gigabyte">1.8 GB</data></dd></div>
            <div><dt>Started by</dt><dd>The nightly schedule</dd></div>
          </dl>
        </td>
      </tr>
      <tr>
        <th scope="row" aria-label="To the attic"><details><summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg><span>To the attic<small>Once a year</small></span></summary></details></th>
        <td><time datetime="2026-01-04">Jan 4, 2026</time></td>
      </tr>
      <tr class="table-detail">
        <td colspan="2">
          <dl class="facts">
            <div><dt>Content</dt><dd>214 changed files, <data class="number" value="1.8" data-unit="gigabyte">1.8 GB</data></dd></div>
            <div><dt>Started by</dt><dd>The nightly schedule</dd></div>
          </dl>
        </td>
      </tr>
    </tbody>
  </table>
</div>
```

**Waiting.** The rows turn gray and the header stays sharp. When the wait starts on a page already shown, the gray only appears after one second, or at once if animations are reduced. Gray alone is not enough: a sentence takes the place of the count, see the [spinner](spinner.md).

```html
<div class="table" aria-busy="true">
  <table>
    <caption class="visually-hidden">Albums</caption>
    <thead>
      <tr><th scope="col">Name</th><th scope="col">Added</th></tr>
    </thead>
    <tbody>
      <tr><th scope="row"><a href="#example">Vacation</a></th><td data-label="Added on"><time datetime="2026-08-24">Aug 24, 2026</time></td></tr>
    </tbody>
  </table>
</div>
```
