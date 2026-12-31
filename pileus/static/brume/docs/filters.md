# Filters

Narrow a list down to what one is looking for.

- **Use it** above a [table](table.md), with a [period](period.md) if people look for a date. Buttons for everyone. A [bar](filters-variants.md#bar-for-experts) for administration and for people who filter all day.
- **Use something else** for two to four short options, when they are the only filter of the list, with or without a search field ([segmented control](segmented.md)). Under ten items, put nothing.

## Example

Up to four filters: each one has its button, which says what is chosen.

```html
<form class="filters" method="get" role="search" aria-label="People">
  <div class="filters-search">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#search"/></svg>
    <input class="input" type="search" name="q" aria-label="Search for a person" placeholder="Name or email address">
  </div>
  <div class="filter">
    <button type="button" popovertarget="people-group"><span class="filter-name">Group</span><span class="filter-value">Friends, Family</span><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg></button>
    <button type="button" data-filter-clear aria-label="Remove the Group filter"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
    <div class="panel" popover id="people-group" role="dialog" aria-label="Group">
      <fieldset>
        <legend class="visually-hidden">Group</legend>
        <label class="check"><input type="checkbox" name="group" value="friends" checked>Friends<span class="check-count">7</span></label>
        <label class="check"><input type="checkbox" name="group" value="family" checked>Family<span class="check-count">7</span></label>
        <label class="check"><input type="checkbox" name="group" value="media">Media<span class="check-count">5</span></label>
        <label class="check"><input type="checkbox" name="group" value="neighbours">Neighbors<span class="check-count">4</span></label>
      </fieldset>
      <button class="btn btn-primary panel-done" type="button" popovertarget="people-group" popovertargetaction="hide">See people</button>
    </div>
  </div>
  <div class="filter">
    <button type="button" popovertarget="people-state"><span class="filter-name">Status</span><span class="filter-value"></span><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg></button>
    <button type="button" data-filter-clear aria-label="Remove the Status filter"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
    <div class="panel" popover id="people-state" role="dialog" aria-label="Status">
      <fieldset>
        <legend class="visually-hidden">Status</legend>
        <label class="check"><input type="checkbox" name="state" value="active">Active<span class="check-count">15</span></label>
        <label class="check"><input type="checkbox" name="state" value="invited">Invited<span class="check-count">3</span></label>
        <label class="check"><input type="checkbox" name="state" value="suspended">Suspended<span class="check-count">3</span></label>
      </fieldset>
      <button class="btn btn-primary panel-done" type="button" popovertarget="people-state" popovertargetaction="hide">See people</button>
    </div>
  </div>
  <button class="btn no-script" type="submit">Filter</button>
</form>
```

The script keeps the text of the buttons in line with the ticked boxes: two values at most, then "Friends +2". The colon follows the language of the page (`<html lang>`): a no-break space comes before it in French, nothing elsewhere.

## More examples

In other files. Open one only if you need what it shows:

- [Many filters](filters-variants.md#many-filters)
- [Sent without a button](filters-variants.md#sent-without-a-button)
- [A list already in the page](filters-variants.md#a-list-already-in-the-page)
- [Bar for experts](filters-variants.md#bar-for-experts)

## Contract

| Class or attribute | Role |
|---|---|
| `<form class="filters" method="get" role="search">` | Required. This way, the choices go in the URL (TAB-02). |
| `aria-label` | Required. Names what is filtered. |
| `<input type="hidden" name="sort">` | If the list is sorted: keeps the sort when one filters. |
| `data-submit` | On the `<form>`: sends it when a panel closes, if a choice has changed. Remove it when htmx takes care of that. |
| `filters-search` | The search: an icon, then the field. |
| `filter` | One filter: the button that opens, the one that removes, the `panel`. |
| `filter-more` | With `filter`: a less common filter, to put after "All filters". |
| `popovertarget`, `popover id="…"` | The button and the panel of the filter, with the same `id`. The panel also carries `role="dialog"` and an `aria-label`, which is its title on a phone. |
| `panel-done` | Closes the panel on a phone, the only place where it shows. |
| `filter-name`, `filter-value` | The name of the filter, and what is chosen. Empty: the filter is not in use. The server writes the same thing as the script. |
| `data-filter-clear` | The button that removes this filter. `aria-label` required. |
| `<label class="check">` | A value: a [checkbox](check.md), or a radio button when only one is possible. The label is plain text. |
| `check-count` | Optional: how many items would be left with this value, the other filters unchanged. |
| `data-filter-find` | From nine values on: a field without `name`, to search among them. `filter-none` is the sentence to show when nothing matches. |
| `filter-range` | Two numbers, the smaller one first. The `filter` then carries `data-between`, `data-from` and `data-up-to`, where `{min}` and `{max}` are replaced by the numbers, written as in the [number](number.md) card. `data-currency="EUR"` makes them amounts, `data-unit` measures. An `error` with a `<span hidden>` follows: the text to show when the order is reversed. |
| `data-filters-all` | The button of the drawer. `filters-wide` and `filters-narrow` are its two labels, `filters-count` the number of filters in use, visible on a phone. |
| `<dialog class="drawer">` | The drawer: a title, an empty `drawer-body` that the script fills, a footer. |
| `data-filters-close`, `data-filters-clear` | The buttons that close the drawer and remove all the filters. |
| `data-filters` | On the `<form>`, for a list already in the page: the `id` of what holds it. Its filters are checkboxes or radio buttons: a range or a text needs the server. The script keeps the `check-count` up to date. |
| `data-words` | Required on each item of that list, even empty: words to find it by, on top of its text. What is `aria-hidden`, such as a preview, is left out. Its values for the filters are in `data-<name>`, one each, with the `name` and `value` of the checkboxes. |
| `data-filters-shown` | The count of that list, in a `<p role="status">`. Its value is the sentence once something is filtered, where `{shown}` and `{total}` are replaced. |
| `data-filters-none` | What shows when nothing matches: an [empty state](empty.md), `hidden`. Its `type="reset"` button removes the filters. |
| `data-filters-group` | Optional, on a part of the list that has its own title, such as the families of the [components](https://brumeforge.github.io/design-system/docs/components/index.md): hidden with its last item. |
| `query` | The bar: an icon, the `filter` blocks, the `role="combobox"` field without `name`, and the `role="listbox"` list. `data-title` is the title of the list at rest. |
| `filter-icon` | In the bar, the icon of the filter. It only shows in the list. |
| `data-hint` | In the bar, on a filter with numbers: how to type them, in the place of "Add a filter". |
| `no-script` | Required, on the submit button: it only shows without a script, and makes <kbd>Enter</kbd> work everywhere. |

In the bar, a filter whose panel holds a single text field receives whatever matches nothing else.

## Rules

| Rule | | Check |
|---|---|---|
| **FIL-01** | What is filtered can be read without opening anything, at every width. | test |
| **FIL-02** | "Remove the filters", a link of `results` in the [table](table.md), only appears if a filter is in use. It keeps the period, the sort and the grouping. | review |
| **FIL-03** | The response keeps the choices in the fields. | review |
| **FIL-04** | The count says what part is kept: "116 of 318 expenses". | review |
| **FIL-05** | A search covers what its placeholder announces, whatever the accents and the case. | test for the values, review for the list |
| **FIL-06** | Several values of one filter add up ("Friends or Family"), several filters narrow each other down. | review |
| **FIL-07** | Beyond four filters, three buttons and the drawer, never more than one line at rest. | review |
| **FIL-08** | The bar is kept for the screens of administration and of experts. One screen never has both. | review |

## Keyboard and screen readers

- A filter opens with <kbd>Enter</kbd>, its values are ordinary checkboxes, <kbd>Esc</kbd> closes it and gives the focus back to its button.
- Removing a filter leaves the focus on its button, or on "All filters" when this button disappears.
- In the bar: <kbd>↓</kbd> and <kbd>↑</kbd> go through the suggestions, <kbd>Enter</kbd> chooses, or sends if there is nothing to choose, <kbd>Backspace</kbd> in the empty field removes the last filter, <kbd>Esc</kbd> closes the list.
- In the bar, a number alone suggests "from" and "up to". `>50`, `<50` and `50-200` go straight to the point, with or without the currency: `>€50`. The number is read in the language of the page: `<1,250` goes up to 1,250 in English, up to 1.25 in French.

## Without JavaScript, with htmx

A list already in the page shows whole without a script, and its filters stay hidden.

Without a script, each filter is still a button that opens its checkboxes, those of the bar included, and "Filter" sends the form. The drawer, the crosses and the search among the values do not show.

With htmx, the list is updated at each choice. Three elements stay in place, and the response only changes their content: the list, an area for announcements and, if there is one, the "See" button of the drawer.

```html
<form class="filters" id="spending-filters" method="get" role="search" aria-label="Expenses"
      hx-get="/spending" hx-trigger="submit, input delay:300ms" hx-sync="this:replace"
      hx-target="#spending" hx-indicator="#spending .table" hx-push-url="true">
  <!-- The search, the period, the filters, the drawer -->
</form>
<p class="visually-hidden" role="status" id="spending-count"></p>
<div id="spending"><!-- "results" and the table, or the empty state --></div>
```

The response holds `results` and the table, or the empty state, then the two other contents:

```html
<div class="results">
  <p data-busy="Searching">116 of 318 expenses</p>
</div>
<div class="table">…</div>
<div class="empty" role="alert" data-failed hidden>
  <h3>The expenses cannot be shown</h3>
  <p>The server did not respond. Your filters are kept.</p>
  <button class="btn" type="submit" form="spending-filters" data-busy="Trying again">Try again</button>
</div>
<p id="spending-count" hx-swap-oob="innerHTML">116 of 318 expenses</p>
<button id="spending-see" hx-swap-oob="innerHTML">See 116 expenses</button>
```

- In `results`, the count is then only a `<p>`: the area for announcements does the talking.
- `data-busy` and `data-failed` say the [wait and the failure](spinner.md). When nothing matches, `data-busy` goes on the `<p>` of the empty state.
- Never replace the form: an open panel would close.
- To keep the `check-count` up to date, give each one an `id` and send them back the same way.
- The grouping and the number of rows per page send this same form through their `form` attribute.
