# Filters: more examples

The contract and the rules are in [Filters](filters.md): read it first.

## Many filters

From five on, the three most common stay visible and "All filters" gathers them all in a drawer. The others carry `filter-more`: their button only appears when they are in use. Each filter is written once: the script moves its fields into the drawer and puts them back.

```html
<form class="filters" method="get" role="search" aria-label="Expenses">
  <div class="filters-search">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#search"/></svg>
    <input class="input" type="search" name="q" aria-label="Search for an expense" placeholder="Merchant or note">
  </div>
  <div class="filter">
    <button type="button" popovertarget="spending-category"><span class="filter-name">Category</span><span class="filter-value">Groceries</span><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg></button>
    <button type="button" data-filter-clear aria-label="Remove the Category filter"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
    <div class="panel" popover id="spending-category" role="dialog" aria-label="Category">
      <fieldset>
        <legend class="visually-hidden">Category</legend>
        <label class="check"><input type="checkbox" name="category" value="groceries" checked>Groceries<span class="check-count">103</span></label>
        <label class="check"><input type="checkbox" name="category" value="housing">Housing<span class="check-count">48</span></label>
        <label class="check"><input type="checkbox" name="category" value="health">Health<span class="check-count">13</span></label>
        <label class="check"><input type="checkbox" name="category" value="transport">Transportation<span class="check-count">36</span></label>
      </fieldset>
      <button class="btn btn-primary panel-done" type="button" popovertarget="spending-category" popovertargetaction="hide">See expenses</button>
    </div>
  </div>
  <div class="filter">
    <button type="button" popovertarget="spending-payer"><span class="filter-name">Paid by</span><span class="filter-value"></span><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg></button>
    <button type="button" data-filter-clear aria-label="Remove the Paid by filter"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
    <div class="panel" popover id="spending-payer" role="dialog" aria-label="Paid by">
      <fieldset>
        <legend class="visually-hidden">Paid by</legend>
        <label class="check"><input type="checkbox" name="payer" value="camille">Camille<span class="check-count">61</span></label>
        <label class="check"><input type="checkbox" name="payer" value="louis">Louis<span class="check-count">28</span></label>
        <label class="check"><input type="checkbox" name="payer" value="mireille">Mireille<span class="check-count">27</span></label>
      </fieldset>
      <button class="btn btn-primary panel-done" type="button" popovertarget="spending-payer" popovertargetaction="hide">See expenses</button>
    </div>
  </div>
  <div class="filter">
    <button type="button" popovertarget="spending-state"><span class="filter-name">Status</span><span class="filter-value"></span><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg></button>
    <button type="button" data-filter-clear aria-label="Remove the Status filter"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
    <div class="panel" popover id="spending-state" role="dialog" aria-label="Status">
      <fieldset>
        <legend class="visually-hidden">Status</legend>
        <label class="check"><input type="checkbox" name="state" value="review">To check<span class="check-count">9</span></label>
        <label class="check"><input type="checkbox" name="state" value="refunded">Refunded<span class="check-count">5</span></label>
        <label class="check"><input type="checkbox" name="state" value="valid">Approved<span class="check-count">102</span></label>
      </fieldset>
      <button class="btn btn-primary panel-done" type="button" popovertarget="spending-state" popovertargetaction="hide">See expenses</button>
    </div>
  </div>
  <button class="btn btn-quiet" type="button" data-filters-all>
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#adjustments-horizontal"/></svg>
    <span class="filters-wide">All filters</span><span class="filters-narrow">Filters</span>
    <span class="filters-count">1</span>
  </button>
  <div class="filter filter-more">
    <button type="button" popovertarget="spending-shop"><span class="filter-name">Merchant</span><span class="filter-value"></span><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg></button>
    <button type="button" data-filter-clear aria-label="Remove the Merchant filter"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
    <div class="panel" popover id="spending-shop" role="dialog" aria-label="Merchant">
      <input class="input" type="search" data-filter-find aria-label="Search for a merchant" placeholder="Search">
      <fieldset>
        <legend class="visually-hidden">Merchant</legend>
        <label class="check"><input type="checkbox" name="shop" value="bridge">Bridge Bookstore<span class="check-count">8</span></label>
        <label class="check"><input type="checkbox" name="shop" value="dentist">Dental office<span class="check-count">2</span></label>
        <label class="check"><input type="checkbox" name="shop" value="halles">Halles Market<span class="check-count">38</span></label>
        <label class="check"><input type="checkbox" name="shop" value="lenoir">Lenoir Grocery<span class="check-count">24</span></label>
        <label class="check"><input type="checkbox" name="shop" value="morin">Morin Garage<span class="check-count">2</span></label>
        <label class="check"><input type="checkbox" name="shop" value="prunier">Prunier Bakery<span class="check-count">17</span></label>
        <label class="check"><input type="checkbox" name="shop" value="rex">Rex Cinema<span class="check-count">9</span></label>
        <label class="check"><input type="checkbox" name="shop" value="market">Station Market<span class="check-count">41</span></label>
        <label class="check"><input type="checkbox" name="shop" value="vasseur">Vasseur &amp; Sons Joinery<span class="check-count">3</span></label>
      </fieldset>
      <p class="filter-none" hidden>No merchant with this name</p>
      <button class="btn btn-primary panel-done" type="button" popovertarget="spending-shop" popovertargetaction="hide">See expenses</button>
    </div>
  </div>
  <div class="filter filter-more" data-currency="EUR" data-between="{min} to {max}" data-from="from {min}" data-up-to="up to {max}">
    <button type="button" popovertarget="spending-amount"><span class="filter-name">Amount</span><span class="filter-value"></span><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg></button>
    <button type="button" data-filter-clear aria-label="Remove the Amount filter"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
    <div class="panel" popover id="spending-amount" role="dialog" aria-label="Amount">
      <div class="filter-range">
        <div class="field"><label for="spending-min">From (€)</label><input class="input" type="number" id="spending-min" name="min" min="0" step="any" inputmode="decimal"></div>
        <div class="field"><label for="spending-max">To (€)</label><input class="input" type="number" id="spending-max" name="max" min="0" step="any" inputmode="decimal" aria-describedby="spending-error"></div>
      </div>
      <p class="error" id="spending-error" role="alert"><span hidden>The first amount is greater than the second</span></p>
      <button class="btn btn-primary panel-done" type="button" popovertarget="spending-amount" popovertargetaction="hide">See expenses</button>
    </div>
  </div>
  <div class="filter filter-more">
    <button type="button" popovertarget="spending-receipt"><span class="filter-name">Receipt</span><span class="filter-value"></span><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg></button>
    <button type="button" data-filter-clear aria-label="Remove the Receipt filter"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
    <div class="panel" popover id="spending-receipt" role="dialog" aria-label="Receipt">
      <fieldset>
        <legend class="visually-hidden">Receipt</legend>
        <label class="check"><input type="radio" name="receipt" value="with">With a receipt<span class="check-count">58</span></label>
        <label class="check"><input type="radio" name="receipt" value="without">Without a receipt<span class="check-count">60</span></label>
      </fieldset>
      <button class="btn btn-primary panel-done" type="button" popovertarget="spending-receipt" popovertargetaction="hide">See expenses</button>
    </div>
  </div>
  <button class="btn no-script" type="submit">Filter</button>
  <dialog class="drawer" aria-labelledby="spending-filters-title">
    <header>
      <h2 id="spending-filters-title">Filter expenses</h2>
      <button class="btn btn-quiet btn-icon" type="button" data-filters-close aria-label="Close"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
    </header>
    <div class="drawer-body"></div>
    <footer>
      <button class="btn" type="button" data-filters-clear>Remove all</button>
      <button class="btn btn-primary" type="button" data-filters-close>See 116 expenses</button>
    </footer>
  </dialog>
</form>
```

On a phone, a single "Filters" button opens this same drawer from the bottom, and only the filters in use stay visible. With four filters or fewer, the button and the drawer are optional: without them, a phone keeps all the buttons.

## Sent without a button

With `data-submit`, the form goes by itself when a panel closes, if a choice has changed. A hidden field keeps the sort of the list. A [period](period.md) can sit in the same form.

```html
<form class="filters" method="get" role="search" aria-label="Sign-ins" data-submit>
  <input type="hidden" name="sort" value="date">
  <div class="filter">
    <button type="button" popovertarget="signins-application"><span class="filter-name">Application</span><span class="filter-value"></span><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg></button>
    <button type="button" data-filter-clear aria-label="Remove the Application filter"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
    <div class="panel" popover id="signins-application" role="dialog" aria-label="Application">
      <fieldset>
        <legend class="visually-hidden">Application</legend>
        <label class="check"><input type="checkbox" name="application" value="documents">Documents</label>
        <label class="check"><input type="checkbox" name="application" value="mail">Mail</label>
        <label class="check"><input type="checkbox" name="application" value="photos">Photos</label>
      </fieldset>
      <button class="btn btn-primary panel-done" type="button" popovertarget="signins-application" popovertargetaction="hide">See sign-ins</button>
    </div>
  </div>
  <button class="btn no-script" type="submit">Filter</button>
</form>
```

## A list already in the page

When the page already holds the whole list, `data-filters` keeps what matches, without asking the server: a catalog, a set of icons, a help page. Up to a few hundred items, or a few thousand as light as an icon and its name. Beyond that, or when the list has pages, the server filters.

```html
<form class="filters" id="cloud-filters" role="search" aria-label="Clouds" data-filters="clouds">
  <div class="filters-search">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#search"/></svg>
    <input class="input" type="search" name="q" aria-label="Search for a cloud" placeholder="Name or weather">
  </div>
  <div class="filter">
    <button type="button" popovertarget="cloud-level"><span class="filter-name">Level</span><span class="filter-value"></span><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg></button>
    <button type="button" data-filter-clear aria-label="Remove the Level filter"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
    <div class="panel" popover id="cloud-level" role="dialog" aria-label="Level">
      <fieldset>
        <legend class="visually-hidden">Level</legend>
        <label class="check"><input type="checkbox" name="level" value="high">High<span class="check-count">2</span></label>
        <label class="check"><input type="checkbox" name="level" value="low">Low<span class="check-count">2</span></label>
      </fieldset>
      <button class="btn btn-primary panel-done" type="button" popovertarget="cloud-level" popovertargetaction="hide">See clouds</button>
    </div>
  </div>
</form>
<div id="clouds">
  <div class="results"><p role="status" data-filters-shown="{shown} of {total} clouds">4 clouds</p></div>
  <ul class="tiles">
    <li data-words="ice wind" data-level="high">
      <div class="tiles-view" aria-hidden="true"><img src="/media/cirrus.svg" width="88" height="88" alt=""></div>
      <div><strong>Cirrus</strong><small>Fine hooked strands</small></div>
    </li>
    <li data-words="ice veil" data-level="high">
      <div class="tiles-view" aria-hidden="true"><img src="/media/cirrostratus.svg" width="88" height="88" alt=""></div>
      <div><strong>Cirrostratus</strong><small>A veil with a halo</small></div>
    </li>
    <li data-words="fog drizzle" data-level="low">
      <div class="tiles-view" aria-hidden="true"><img src="/media/stratus.svg" width="88" height="88" alt=""></div>
      <div><strong>Stratus</strong><small>A low, even layer</small></div>
    </li>
    <li data-words="fair weather" data-level="low">
      <div class="tiles-view" aria-hidden="true"><img src="/media/cumulus.svg" width="88" height="88" alt=""></div>
      <div><strong>Cumulus</strong><small>Heaped, with a flat base</small></div>
    </li>
  </ul>
  <div class="empty" data-filters-none hidden>
    <h3>No cloud matches</h3>
    <p>Try another word, or remove the filters.</p>
    <button class="btn" type="reset" form="cloud-filters">Remove the filters</button>
  </div>
</div>
```

## Bar for experts

The same filters, in `query`, followed by a field and its list. One types a value, a filter or an amount, and the filter takes its place in the bar.

```html
<form class="filters" method="get" role="search" aria-label="Expense log">
  <div class="query">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#search"/></svg>
    <div class="filter">
      <button type="button" popovertarget="log-category"><svg class="icon filter-icon" aria-hidden="true"><use href="/static/brume/icons.svg#category"/></svg><span class="filter-name">Category</span><span class="filter-value">Groceries, Health</span><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg></button>
      <button type="button" data-filter-clear aria-label="Remove the Category filter"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
      <div class="panel" popover id="log-category" role="dialog" aria-label="Category">
        <fieldset>
          <legend class="visually-hidden">Category</legend>
          <label class="check"><input type="checkbox" name="category" value="groceries" checked>Groceries<span class="check-count">103</span></label>
          <label class="check"><input type="checkbox" name="category" value="housing">Housing<span class="check-count">48</span></label>
          <label class="check"><input type="checkbox" name="category" value="health" checked>Health<span class="check-count">13</span></label>
          <label class="check"><input type="checkbox" name="category" value="transport">Transportation<span class="check-count">36</span></label>
        </fieldset>
        <button class="btn btn-primary panel-done" type="button" popovertarget="log-category" popovertargetaction="hide">See expenses</button>
      </div>
    </div>
    <div class="filter">
      <button type="button" popovertarget="log-payer"><svg class="icon filter-icon" aria-hidden="true"><use href="/static/brume/icons.svg#user"/></svg><span class="filter-name">Paid by</span><span class="filter-value"></span><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg></button>
      <button type="button" data-filter-clear aria-label="Remove the Paid by filter"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
      <div class="panel" popover id="log-payer" role="dialog" aria-label="Paid by">
        <fieldset>
          <legend class="visually-hidden">Paid by</legend>
          <label class="check"><input type="checkbox" name="payer" value="camille">Camille<span class="check-count">61</span></label>
          <label class="check"><input type="checkbox" name="payer" value="louis">Louis<span class="check-count">28</span></label>
          <label class="check"><input type="checkbox" name="payer" value="mireille">Mireille<span class="check-count">27</span></label>
        </fieldset>
        <button class="btn btn-primary panel-done" type="button" popovertarget="log-payer" popovertargetaction="hide">See expenses</button>
      </div>
    </div>
    <div class="filter" data-currency="EUR" data-between="{min} to {max}" data-from="from {min}" data-up-to="up to {max}" data-hint="50, &gt;50, &lt;50 or 50-200">
      <button type="button" popovertarget="log-amount"><svg class="icon filter-icon" aria-hidden="true"><use href="/static/brume/icons.svg#currency-euro"/></svg><span class="filter-name">Amount</span><span class="filter-value"></span><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg></button>
      <button type="button" data-filter-clear aria-label="Remove the Amount filter"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
      <div class="panel" popover id="log-amount" role="dialog" aria-label="Amount">
        <div class="filter-range">
          <div class="field"><label for="log-min">From (€)</label><input class="input" type="number" id="log-min" name="min" min="0" step="any" inputmode="decimal"></div>
          <div class="field"><label for="log-max">To (€)</label><input class="input" type="number" id="log-max" name="max" min="0" step="any" inputmode="decimal" aria-describedby="log-error"></div>
        </div>
        <p class="error" id="log-error" role="alert"><span hidden>The first amount is greater than the second</span></p>
        <button class="btn btn-primary panel-done" type="button" popovertarget="log-amount" popovertargetaction="hide">See expenses</button>
      </div>
    </div>
    <div class="filter">
      <button type="button" popovertarget="log-text"><svg class="icon filter-icon" aria-hidden="true"><use href="/static/brume/icons.svg#search"/></svg><span class="filter-name">Contains</span><span class="filter-value"></span><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg></button>
      <button type="button" data-filter-clear aria-label="Remove the Contains filter"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
      <div class="panel" popover id="log-text" role="dialog" aria-label="Contains">
        <div class="field"><label for="log-q">Merchant or note</label><input class="input" id="log-q" name="q"></div>
        <button class="btn btn-primary panel-done" type="button" popovertarget="log-text" popovertargetaction="hide">See expenses</button>
      </div>
    </div>
    <input type="text" role="combobox" aria-expanded="false" aria-controls="log-options" aria-autocomplete="list" aria-label="Filter expenses" placeholder="Add a filter" autocomplete="off">
    <div class="panel" role="listbox" id="log-options" aria-label="Suggestions" aria-multiselectable="true" data-title="Filter by" hidden></div>
  </div>
  <button class="btn no-script" type="submit">Filter</button>
</form>
```
