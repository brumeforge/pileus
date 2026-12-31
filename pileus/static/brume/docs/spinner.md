# Spinner

Say that something is under way, when nobody knows for how long.

- **Use it** for a part of the screen that arrives or updates: a filtered list, a value to calculate.
- **Use something else** after a click that sends something (the waiting state of the [button](btn.md#states)), or when it is known how far the task has gone ([progress](progress.md)). Add a [skeleton](skeleton.md) to hold the place of a table or a text that arrives. Nothing at all when the whole page changes: the browser already shows it.

## Example

```html
<p class="spinner" role="status">Loading sign-ins</p>
```

The ring and the sentence only appear after one second. Their room is taken from the start.

## Variants and states

**In place of a value.** The sentence takes the place of the value, on a single line.

```html
<dl class="facts">
  <div><dt>Content</dt><dd>18,204 files</dd></div>
  <div>
    <dt>Space used</dt>
    <dd>
      <p class="spinner" role="status">Calculating</p>
      <a class="no-script" href="?size">Calculate the space used</a>
    </dd>
  </div>
</dl>
```

**A list that updates.** Nothing to draw: `data-busy`, on the count, gives the sentence. `brume.js` writes it in place of the count if the answer takes more than one second, while the rows of the [table](table.md) turn gray. So the old total does not pass for the new one.

```html
<div id="spending">
  <div class="results">
    <p data-busy="Searching">318 expenses <span>Total: <strong>€14,907.52</strong></span></p>
  </div>
  <div class="table">
    <table>
      <caption class="visually-hidden">Expenses</caption>
      <thead>
        <tr><th scope="col">Expense</th><th scope="col">Paid by</th><th scope="col" class="number">Amount</th></tr>
      </thead>
      <tbody>
        <tr><th scope="row"><a href="#example">Halles Market</a></th><td>Louis</td><td class="number">€42.24</td></tr>
        <tr><th scope="row"><a href="#example">Vasseur &amp; Sons Joinery</a></th><td>Camille</td><td class="number">€480.00</td></tr>
      </tbody>
    </table>
  </div>
  <div class="empty" role="alert" data-failed hidden>
    <h3>The expenses cannot be shown</h3>
    <p>The server did not respond. Nothing is lost.</p>
    <a class="btn" href="?">Try again</a>
  </div>
</div>
```

The same list during the wait. `aria-busy="true"` turns the rows of the table gray; with htmx, `hx-indicator` replaces it.

```html
<div class="results">
  <p role="status"><span class="spinner">Searching</span></p>
</div>
<div class="table" aria-busy="true">
  <table>
    <caption class="visually-hidden">Expenses being updated</caption>
    <thead>
      <tr><th scope="col">Expense</th><th scope="col">Paid by</th><th scope="col" class="number">Amount</th></tr>
    </thead>
    <tbody>
      <tr><th scope="row"><a href="#example">Halles Market</a></th><td>Louis</td><td class="number">€42.24</td></tr>
    </tbody>
  </table>
</div>
```

**A failure.** `data-failed` marks the [empty state](empty.md) to show if the network drops, if the server takes more than one minute or if it crashes. `brume.js` puts it in place of the whole part: the old rows would no longer match the request.

```html
<div class="empty" role="alert" data-failed>
  <h3>The expenses cannot be shown</h3>
  <p>The server did not respond. Nothing is lost.</p>
  <a class="btn" href="?">Try again</a>
</div>
```

For a value, one line is enough.

```html
<dl class="facts">
  <div>
    <dt>Space used</dt>
    <dd><p role="alert" data-failed>Could not be calculated. <a href="?">Try again</a></p></dd>
  </div>
</dl>
```

## Contract

| Class or attribute | Role |
|---|---|
| `<p class="spinner" role="status">` | The wait written in the page. Text only. |
| `data-busy` | On the count of a list that htmx replaces: the sentence to show. On the `<p>` of the empty state when the list found nothing. |
| `data-failed`, `hidden`, `role="alert"` | On what shows after a failure: an [empty state](empty.md) for a list, a `<p>` for a value. Direct child of the part that htmx fills, with a link or a button. To send again in each answer. |
| `no-script` | A link to the same thing, for those who have no script. |

## Rules

| Rule | | Check |
|---|---|---|
| **ATT-01** | Less than one second: no indicator. | test |
| **ATT-04** | The sentence names what is under way: "Searching", "Loading sign-ins". Neither "Please wait" nor an ellipsis. | `check.py`, review |
| **ATT-05** | Only one waiting sentence per part of the screen, in place of what it announces. | review |
| **ATT-06** | Every wait has an end: the answer, or the failure with a way to try again. A task of more than ten seconds goes on without the page, and the person can leave. | review |

## Keyboard and screen readers

Nothing takes the focus. In a list, the sentence is announced once, after one second, then the new count by the `role="status"` area of the [filters](filters.md#without-javascript-with-htmx). The failure is announced, and the focus goes to "Try again" if what had it is gone.

Do not put `aria-busy` on an element that holds the sentence: some screen readers stay silent until it goes.

If motion is reduced, the ring turns five times slower.

## Without JavaScript, with htmx

Without a script, nothing will arrive: the sentence is hidden, and the `no-script` link takes its place.

A value that arrives after the page:

```html
<dd hx-get="/storage/size" hx-trigger="load">
  <p class="spinner" role="status">Calculating</p>
  <p role="alert" data-failed hidden>Could not be calculated. <a href="?">Try again</a></p>
  <a class="no-script" href="?size">Calculate the space used</a>
</dd>
```

For a list, `hx-target` points to the part that holds the count, the table and the failure; `hx-indicator` points to the table, to gray its rows. The whole assembly is on the page of the [filters](filters.md#without-javascript-with-htmx).

- An error response (500 and above) is not shown when `data-failed` is there, unless it picks another place with `HX-Retarget`. A 422 response is shown.
- A search typed quickly cancels the one before with `hx-sync`: the wait goes on, without starting again from zero.
- To give up before one minute, set `hx-config='{"timeout": 10000}'` on the element that sends the request.
