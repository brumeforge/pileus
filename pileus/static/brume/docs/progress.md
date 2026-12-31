# Progress

Say how far a task has gone, when it is known.

- **Use it** for a task of more than three seconds that can be counted: an import, a copy, a backup.
- **Use something else** for what leaves from a form ([file upload](file.md)), or when nobody knows what is left ([spinner](spinner.md)). Space used or a quota is not progress: nothing moves forward.

## Example

```html
<div class="progress">
  <label for="import-accounts">Account import</label>
  <progress id="import-accounts" value="24" max="38"></progress>
  <p>24 of 38 accounts</p>
</div>
```

## Variants and states

**With a way to stop**, as soon as the task takes more than ten seconds.

```html
<div class="progress">
  <label for="import-photos">Vacation photo import</label>
  <progress id="import-photos" value="1204" max="18204"></progress>
  <p>1,204 of 18,204 photos, about 6 minutes left</p>
  <form class="actions" method="post">
    <button class="btn" id="stop-photos" type="submit" data-busy="Stopping">Stop the import</button>
  </form>
</div>
```

**Not started yet.** The bar is empty, and the text says why.

```html
<div class="progress">
  <label for="import-documents">Document import</label>
  <progress id="import-documents" value="0" max="1"></progress>
  <p>Reading the file</p>
</div>
```

**Finished**, a [message](message.md) takes the place of the bar.

```html
<div class="message message-success">
  <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#circle-check"/></svg>
  <div>
    <p><strong>38 accounts imported</strong></p>
    <p><a href="#example">See the accounts</a></p>
  </div>
</div>
```

**Interrupted**, the message says what is done, and how to resume.

```html
<div class="message message-danger">
  <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
  <div>
    <p><strong>The import stopped at 24 of 38 accounts</strong></p>
    <p>The file can no longer be read. The 24 accounts are kept.</p>
  </div>
  <button class="btn" type="button">Resume the import</button>
</div>
```

## Contract

| Class or element | Role |
|---|---|
| `<div class="progress">` | Required. |
| `<label for="…">` | Required. Names the task. |
| `<progress id="…" value="…" max="…">` | Required, with its three attributes. The value is an attribute: no style to write in the page. |
| `<p>` | Required. The progress in words. |
| `<form class="actions">` | Optional. A single button, to stop. |

## Rules

| Rule | | Check |
|---|---|---|
| **ATT-02** | More than three seconds: progress in figures when it is known. | review |
| **ATT-10** | The text counts things, not only percentages: "24 of 38 accounts". | review |
| **ATT-11** | The bar never goes back. Several stages, a single bar. The [file upload](file.md) has its own: one line per file, and the total in writing. | review |
| **ATT-12** | The end and the failure are messages, in place of the bar. | review |
| **ATT-13** | The task goes on if the person leaves the page, which shows the progress when they come back. | review |

## Keyboard and screen readers

A screen reader reads the name and the value of `<progress>` by itself. Do not put the count in a `role="status"` area: it would be read at each step. Only the end is announced, or the failure.

## Without JavaScript, with htmx

Without a script, the page shows the progress at the time it is displayed. Add a link, `<a class="no-script" href="?">Refresh</a>`.

With htmx, the part is requested again every two seconds. `outerMorph` only changes what differs: the button keeps the focus, and the reading is not interrupted. The `role="status"` area is there from the start, empty.

```html
<div id="import" hx-get="/imports/12" hx-trigger="every 2s" hx-swap="outerMorph" hx-status:5xx="swap:none">
  <div role="status"></div>
  <div class="progress">…</div>
</div>
```

The last answer no longer has `hx-get`, which stops the requests, and fills the area:

```html
<div id="import">
  <div role="status">
    <div class="message message-success">…</div>
  </div>
</div>
```

- `hx-status:5xx` ignores an error of the server, which would replace the bar and stop the requests. A lost request therefore changes nothing on the screen: the next one catches up.
- The form that stops the task has `hx-morph-skip`. Without it, the next answer would erase the wait of its button.
- A 204 response says that nothing has changed.
