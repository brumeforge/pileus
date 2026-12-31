# Notification: variants and states

The contract and the rules are in [Notification](notification.md): read it first.

## Variants and states

**With an action**, only one. It stays until it is used or closed: nobody has to hurry.

```html
<div class="notification notification-success">
  <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#check"/></svg>
  <div>
    <p><strong>3 orders are archived</strong></p>
    <p>They are in the archive, with the others of December.</p>
  </div>
  <form method="post"><button class="btn" type="submit" data-busy="Undoing">Undo</button></form>
  <button class="btn btn-quiet btn-icon" type="button" data-notification-close aria-label="Close"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
</div>
```

**A task under way.** It stays as long as it holds a `<progress>`. Its `id` lets the next answer of the server take its place.

```html
<div class="notification notification-info" id="export">
  <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#download"/></svg>
  <div>
    <p><strong id="export-title">Preparing 214 orders</strong></p>
    <p>96 are done.</p>
    <progress value="96" max="214" aria-labelledby="export-title"></progress>
  </div>
  <button class="btn btn-quiet btn-icon" type="button" data-notification-close aria-label="Close"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
</div>
```

**A failure** of something started from another page. It stays, and the page where the task lives says it too, with a [message](message.md).

```html
<div class="notification notification-danger">
  <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
  <div>
    <p><strong>The export of 214 orders failed</strong></p>
    <p>The disk is full.</p>
  </div>
  <a class="btn" href="#example">See the export</a>
  <button class="btn btn-quiet btn-icon" type="button" data-notification-close aria-label="Close"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
</div>
```

**Several in a row** share one sheet, the latest on top. Beyond three, the oldest leaves, starting with those that would have gone by themselves.

```html
<div class="actions">
  <button class="btn" type="button" data-notify="archived">Archive the order</button>
  <button class="btn" type="button" data-notify="ready">Export the orders</button>
</div>

<template id="archived">
  <div class="notification notification-success">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#check"/></svg>
    <div>
      <p><strong>Order 2421 is archived</strong></p>
      <p>Concert poster, black box frame</p>
    </div>
    <button class="btn" type="button">Undo</button>
    <button class="btn btn-quiet btn-icon" type="button" data-notification-close aria-label="Close"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
  </div>
</template>
<template id="ready">
  <div class="notification notification-success">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#check"/></svg>
    <div>
      <p><strong>orders.csv is ready</strong></p>
      <p>214 orders, 38 KB</p>
    </div>
    <a class="btn" href="#example">Download</a>
    <button class="btn btn-quiet btn-icon" type="button" data-notification-close aria-label="Close"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
  </div>
</template>
```
