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

## More examples

In other files. Open one only if you need what it shows:

- [Variants and states](table-variants.md#variants-and-states): Simple; With an avatar; Without a frame; With sums; One level per row; Filtered, in the middle of a long list; Grouped; With rows that open; With rows that open, a selection, groups and a menu; With rows that open, and details loaded on opening; With rows that open, without a frame; Waiting

## Contract

| Class or attribute | Role |
|---|---|
| `table` | Required, around the table. On the `<form>` that sends the selection, otherwise on a `<div>`. |
| `table-plain` | Optional, with `table`. Without a frame. Never with a selection. |
| `table-levels` | Optional, with `table` and `table-plain`. One level to choose in each row. |
| `<label class="check">` | Required in each cell of `table-levels`, with a radio button and a `<span>`: the level, then the name of the row in a `visually-hidden`, "Read for Volunteers". The radio buttons of a row share their `name`. |
| `<th scope="row"><code>` | Optional. The name of a file, a command: whole beside the text of the other cells. |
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
| **TAB-25** | In a table of levels, each row arrives with one level ticked, "No access" included. | `check.py` |
| **TAB-26** | The levels go from the least to the most. One button saves them all. A row that cannot change keeps its radio buttons, `disabled`, and says why under its name. | review |

## Keyboard and screen readers

Tab goes through the checkboxes and the links. Space ticks, Enter does nothing on a checkbox. The count and the actions stay on the screen as long as rows are selected, without covering the element that has the focus. On a narrow screen, the actions show below the rows, but Tab reaches them first. The count is announced at each change. `aria-sort` announces the sorted column and its direction.

In a table of levels, Tab goes from one row to the next, and the arrows change the level. Each one is read with the name of its row: "Read for Volunteers".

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
