# Table

Compare similar items, sort them, and select several to act on.

- **Use it** when one searches a list or compares its columns: people, groups, sign-ins.
- **Use something else** for a few items that each have their own actions ([row list](rows.md)), or when there is nothing to show ([empty state](empty.md)). The [filters](filters.md) go above.

## Example

```html
<form id="people-filters" method="get"></form>
<form class="table" method="post">
  <div class="table-bar">
    <p role="status" data-one="1 person selected" data-other="{n} people selected">93 people</p>
    <div class="actions">
      <button class="btn" type="submit" name="action" value="groups">Edit groups</button>
      <button class="btn" type="submit" name="action" value="suspend">Suspend</button>
    </div>
  </div>
  <table>
    <caption class="visually-hidden">People</caption>
    <thead>
      <tr>
        <th scope="col" class="table-select"><label class="check"><input type="checkbox" data-select-all><span class="visually-hidden">Select all on this page</span></label></th>
        <th scope="col"><a id="sort-name" href="?sort=name">Name<svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#arrows-sort"/></svg></a></th>
        <th scope="col">Groups</th>
        <th scope="col" aria-sort="descending"><a id="sort-seen" href="?sort=seen">Last sign-in<svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#arrow-down"/></svg></a></th>
        <th scope="col">Status</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td class="table-select"><label class="check"><input type="checkbox" name="person" value="camille"><span class="visually-hidden">Select Camille Roussel</span></label></td>
        <th scope="row"><a href="#example">Camille Roussel</a><small>camille@example.org</small></th>
        <td><span class="tag">Family</span> <span class="tag">Administration</span></td>
        <td data-label="Seen:"><time datetime="2026-12-28T09:12">Today, 9:12 AM</time></td>
        <td>Active</td>
      </tr>
      <tr>
        <td class="table-select"><label class="check"><input type="checkbox" name="person" value="sacha"><span class="visually-hidden">Select Sacha Morel</span></label></td>
        <th scope="row"><a href="#example">Sacha Morel</a><small>sacha@example.org</small></th>
        <td><span class="tag">Friends</span></td>
        <td data-label="Seen:"><time datetime="2026-12-12">Dec 12, 2026</time></td>
        <td><span class="badge badge-warning">No second factor</span></td>
      </tr>
      <tr>
        <td class="table-select"><label class="check"><input type="checkbox" name="person" value="anne-sophie"><span class="visually-hidden">Select Anne-Sophie Vandenbroucke-Delacourt</span></label></td>
        <th scope="row"><a href="#example">Anne-Sophie Vandenbroucke-Delacourt</a><small>anne-sophie@example.org</small></th>
        <td><span class="tag">Family</span> <span class="tag">Media</span></td>
        <td data-label="Seen:"><time datetime="2026-12-10">Dec 10, 2026</time></td>
        <td>Active</td>
      </tr>
      <tr>
        <td class="table-select"><label class="check"><input type="checkbox" name="person" value="jeanne"><span class="visually-hidden">Select Jeanne Petit</span></label></td>
        <th scope="row"><a href="#example">Jeanne Petit</a><small>jeanne@example.org</small></th>
        <td><span class="tag">Friends</span></td>
        <td data-label="Seen:">Never</td>
        <td><span class="badge badge-info">Invited</span></td>
      </tr>
    </tbody>
  </table>
  <nav class="table-pages" aria-label="Pages">
    <p>1 to 20 of 93</p>
    <select class="input" id="people-size" name="size" form="people-filters" data-submit aria-label="Rows per page">
      <option value="20">20 per page</option>
      <option value="50">50 per page</option>
      <option value="100">100 per page</option>
    </select>
    <div class="pages">
      <button type="button" id="page-previous" aria-disabled="true" aria-label="Previous page"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-left"/></svg></button>
      <a id="page-1" href="?page=1" aria-current="page" aria-label="Page 1">1</a>
      <a id="page-2" href="?page=2" aria-label="Page 2">2</a>
      <a id="page-3" href="?page=3" aria-label="Page 3">3</a>
      <a id="page-4" href="?page=4" aria-label="Page 4">4</a>
      <a id="page-5" href="?page=5" aria-label="Page 5">5</a>
      <a id="page-next" href="?page=2" rel="next" aria-label="Next page"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg></a>
    </div>
  </nav>
</form>
```

The example shows only four of the twenty rows of the page.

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

**With rows that open, and details loaded on opening.** Three states, written in the row of the details: the wait, the failure, nothing to show. The HTML that loads the details is [below](#without-javascript-with-htmx).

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

## Contract

| Class or attribute | Role |
|---|---|
| `table` | Required, around the table. On the `<form>` that sends the selection, otherwise on a `<div>`. |
| `table-plain` | Optional, with `table`. Without a frame. Never with a selection. |
| `<caption class="visually-hidden">` | Required. Names the table. |
| `<th scope="col">`, `<th scope="row">` | Required. The second one is the cell that names the row. |
| `avatar` | Optional, first child of the cell that names the row. See the [avatar](avatar.md). Never in a table with rows that open. |
| `<small>` | Optional, after the name: a second level of text. |
| `data-label` | On a cell that makes no sense without its header. The text shows as it is before the value on a narrow screen, punctuation included: "Seen:", "Created on". |
| `<details>` | Optional, alone in the cell that names the row: the row opens. It holds only `<summary>`: the `chevron-right` icon, then a `<span>` with the name and, if there is one, its `<small>`. No link or button inside. |
| `aria-label` | Required with `<details>`, on its `<th>`: the name of the row, without the second level of text. Otherwise Firefox gives the row no name. |
| `open` | On this `<details>`: the row arrives open. |
| `table-detail` | Required with `<details>`, on the `<tr>` that follows the row. It holds a single `<td>`, whose `colspan` counts all the columns, checkbox and menu included. Inside: a `<p>`, a [fact list](facts.md), a [link](link.md). No table. |
| `number` | Column of numbers, aligned to the right. Inside, a `<data class="number">` writes the [number or the amount](number.md) the way of the person. |
| `<tfoot>` | Optional. The sums, one per row: a `<th scope="row" colspan="…">` that covers all the columns but the last, then the amount. Without `colspan`, the row sums each column, and its cells line up like the others. |
| `table-sum` | On the `<tr>` of a total, in `<tfoot>`. |
| `table-bar` | Bar at the top: the count, then the actions. Required with a selection. |
| `<tbody>` and `table-group` | One `<tbody>` per group, and its first row. It holds a `<th scope="rowgroup" colspan="…">`, with the number in a `<span>`, then the cell of the subtotal if there is one. |
| `results` | Optional, above the table: the count in a `role="status"`, the link that removes the filters, the choice of the grouping. With a selection, the count stays in the bar of the table. |
| `results-group` | The `<label>` of the choice of the grouping. Its select carries `form` and `data-submit`, like the one for the number of rows. |
| `role="status"`, `data-one`, `data-other` | The count at rest, then its two forms when rows are selected. `{n}` is replaced by the number. The server always writes the count at rest, even if it sends back rows already selected. |
| `actions` | [Button group](actions.md). In the bar, it stays hidden as long as no row is selected. |
| `table-select` | First cell of each row, header included. It holds the checkbox and its label, nothing else. A row that cannot be selected keeps its checkbox, `disabled`, and "Select all" leaves it out. |
| `table-menu` | Optional. Last cell of each row, header included. It holds the "⋯" button and its [action menu](menu.md). |
| `data-select-all` | Required with a selection, on the checkbox of the header. `brume.js` ticks the rows and keeps the count. |
| `aria-sort` | On the header of the sorted column, and only there: `ascending` or `descending`. |
| `table-pages` | Bar at the bottom: the position, the number of rows per page if it can be chosen, then the pages. |
| `<select class="input" name="size">` | Optional. `form` carries the `id` of the form of the [filters](filters.md), to keep them; without filters, the one of an empty form, placed outside the table as in the example. |
| `data-submit` | Required on this `<select>`. `brume.js` sends the form when it changes. |
| `pages` | Arrow, numbers, arrow. Each number is a link, with `aria-label="Page 5"`. A `<span>…</span>` takes the place of the skipped pages: 1 … 5 6 7 … 19. |
| `rel="prev"`, `rel="next"` | Required on the arrows. An arrow that leads nowhere becomes a `<button type="button" aria-disabled="true">`, with the same `id`. |
| `aria-current="page"` | On the number of the page shown. |
| `aria-busy="true"` | Draws the wait. With htmx, `hx-indicator` replaces it. |

The icon of the sort says the present state: `arrows-sort` for a column that can be sorted, `arrow-up` or `arrow-down` for the sorted column. The link of the sorted column reverses the order.

## On a narrow screen

Under 660 px wide, measured on the table and not on the screen, each row becomes a block: the name, then the other cells one after the other. The header only shows the checkbox and the columns that can be sorted, and the bottom only the arrows and the current page. Under 480 px, the choice of the number of rows disappears: there is no room. Nothing has to be added to the HTML, except `data-label`.

Above 660 px, a `number` cell never wraps: the other columns leave it the room. Write a number and its unit there, not a sentence; a `<small>` under the number does wrap. In a block, the last `number` cell goes at the end of the line it shares, or at the start of its own.

When a row is selected, the count stays at the top and the actions show at the bottom of the screen, under the thumb.

## Rules

| Rule | | Check |
|---|---|---|
| **TAB-01** | The first column names the row. It leads to the page of the item or opens the row, never both: in a table with rows that open, the link to that page is in the details. | review |
| **TAB-02** | Sort, filters and page are in the URL. The links of the sort and of the pages therefore carry the current filters and the number of rows. | review |
| **TAB-03** | "Select all" covers the page shown, and the number selected is always visible. | `check.py`, test |
| **TAB-05** | Rows of 48 px, or 56 px when the cell carries two levels of text: the name, then the detail in gray. | review |
| **TAB-06** | Changing the page, the sort or a filter empties the selection. | review |
| **TAB-07** | Sorting or filtering goes back to the first page, and covers the whole list. | review |
| **TAB-08** | The normal state is written in plain text. Only an exception carries a [badge](badge.md). | review |
| **TAB-09** | A cell without a value says a word: "Never", "None". | `check.py`, review |
| **TAB-10** | Five columns at most, not counting checkbox and menu. The rest is on the page of the item. | `check.py`, review |
| **TAB-11** | Two actions at most in the bar. On a phone, they stay at the bottom of the screen and must not fill it. | `check.py`, review |
| **TAB-12** | Seven places at most between the arrows: the first page, the last one, the current one and its neighbors, the gaps. Beyond seven pages, always seven places, so that the arrows do not move. | `check.py`, review |
| **TAB-13** | A single page: no bar at the bottom. | review |
| **TAB-14** | Rows per page: three choices, 20, 50 and 100, 20 by default. Changing it goes back to the first page. Offer it only if the list is longer than 20 rows. | review |
| **TAB-15** | With a frame for the list that fills the screen, without a frame for reading on the page of an item. | review |
| **TAB-16** | The number and the subtotal of a group cover the whole group, even if it goes on over another page. Its title is then repeated there, followed by "(continued)". | review |
| **TAB-17** | Grouping sorts by group first, then by the chosen sort. The choice is in the URL and goes back to the first page. | review |
| **TAB-18** | The first choice is "None". The dates come next, from the shortest to the longest, then the criteria. | review |
| **TAB-19** | Selecting a row moves nothing: it stays under the finger. | test |
| **TAB-20** | The details complete the row: what is needed to choose or act stays in the columns. A failure can be seen without opening. | review |
| **TAB-21** | A row without details has no arrow. When this is only known on opening, a sentence says so: "No reply received." | review |
| **TAB-22** | Opening a row does not close the others: no `name` attribute. | `check.py`, test |
| **TAB-23** | The details are for reading, not for editing. Beyond about ten facts, they give the essentials and a link to the page of the item. | review |
| **TAB-24** | The details follow their row in the sort. Changing the sort, a filter or the page closes the rows. | review |

## Keyboard and screen readers

Tab goes through the checkboxes and the links. Space ticks, Enter does nothing on a checkbox. The count and the actions stay on the screen as long as rows are selected, without covering the element that has the focus. On a narrow screen, the actions show below the rows, but Tab reaches them first. The count is announced at each change. `aria-sort` announces the sorted column and its direction.

On a name that opens its row, Enter or Space opens and closes. The focus stays on the name, and its state, open or closed, comes from the browser. Tab then goes to the menu of the row, then to the details; as long as the row is closed, it skips the details.

## Without JavaScript, with htmx

Without a script, the sort and the pages are links, the checkboxes and the actions work. "Select all" and the number of rows per page are hidden, and the count does not change. The server always checks the list it receives: it can be empty.

Enter on a checkbox then sends the first action: an action that can do harm always goes through a confirmation.

A row opens without a script.

With htmx, replace the whole `table` element, never the rows alone: the count would be wrong. Keep the `id`s of the links of the sort and of the pages, otherwise the focus is lost. To show the wait, target the `table` element with `hx-indicator`, and put `data-busy` on the count. The count and the failure are in the part that `hx-target` targets: see the [spinner](spinner.md#without-javascript-with-htmx). The complete assembly, with the filters and the empty state, is on the page of the [filters](filters.md#without-javascript-with-htmx).

Details that take long to get are loaded at the first opening. `hx-target` targets the cell of the details, which holds the wait and the failure in advance:

```html
<tr>
  <th scope="row" aria-label="…"><details hx-get="/runs/42/detail" hx-trigger="toggle once" hx-target="#run-42"><summary>…</summary></details></th>
  <td>Successful</td>
</tr>
<tr class="table-detail">
  <td colspan="2" id="run-42">
    <p class="spinner" role="status">Loading the details</p>
    <p role="alert" data-failed hidden>The details cannot be shown: the server did not respond. <a href="?sort=started&amp;page=2&amp;open=42">Try again</a></p>
    <a class="link no-script" href="?sort=started&amp;page=2&amp;open=42">See the details</a>
  </td>
</tr>
```

The response holds only the details, without `<tr>` or `<td>`, or the sentence that says there are none. The failure does not have to be sent back: the request goes only once.

The server writes the address of the two links: the current filters, sort and page, then `open`. It sends back the list with this row open and its details already written, without `hx-get`.
