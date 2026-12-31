# Notification

Confirm an action whose result no longer has a place on the screen, then go away.

- **Use it** when what was acted on has left the page, or when a task ends while the person does something else: an export is ready, a ticket is at the printer.
- **Use something else** when the thing is still on the screen (an [outcome](outcome.md), in its place), when a situation lasts or calls for a decision ([message](message.md)), or inside an open [dialog](dialog.md) (a message there). Nothing at all when the result shows.

It repeats something that can be found in the page. It is never the only place where it is written.

## Example

A page has one area, empty, first in `<main>`. What the server puts there shows at the top, in the middle of the content. This one goes away after 8 seconds.

The buttons of this page have no server: they take the notification from a `<template>`. In an app, the answer to the request brings it, see [with htmx](#without-javascript-with-htmx).

```html
<section class="notifications" aria-label="Notifications"></section>

<button class="btn" type="button" data-notify="printed">Print the ticket</button>

<template id="printed">
  <div class="notification notification-success">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#check"/></svg>
    <div><p><strong>The ticket of order 2431 is at the printer</strong></p></div>
    <button class="btn btn-quiet btn-icon" type="button" data-notification-close aria-label="Close"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg></button>
  </div>
</template>
```

## More examples

In other files. Open one only if you need what it shows:

- [Variants and states](notification-variants.md#variants-and-states): With an action; A task under way; A failure; Several in a row

## Contract

| Class or attribute | Role |
|---|---|
| `<section class="notifications" aria-label="…">` | Required, once per page, first in `<main>`, before the title, empty or not. Only holds notifications, the latest first. |
| `notification` | Required. |
| `notification-success`, `notification-info`, `notification-danger` | Required, one at a time. |
| `<svg class="icon" aria-hidden="true">` | Required, first. `check`, the icon of the task, `alert-circle`, in the order of the classes above. |
| `<div>` | Required, right after the icon. Holds all the text, and the `<progress>`. |
| `<p><strong>` | Required: what happened, and to what. |
| `<button>`, `<a class="btn">` or `<form>` | Optional, after the `<div>`. Only one. |
| `data-notification-close` | Required, last: a button that only shows a cross, with its `aria-label`. |
| `data-notify` | On a button, the `id` of a `<template>` that it copies into the area. For what the press does by itself and cannot fail; otherwise, the server answers with the notification. |

## Rules

| Rule | | Check |
|---|---|---|
| **NOT-01** | The title names the thing: "Order 2421 is archived", not "Archived". | `check.py`, review |
| **NOT-02** | What it says can be found in the page, and its action can be done elsewhere. | review |
| **NOT-03** | A failure is written where it happened. The notification only points to it. | review |
| **NOT-04** | One action at most. | `check.py` |
| **NOT-05** | The same action on several things makes one notification: "3 orders are archived". | review |
| **NOT-06** | A title and one line: two sentences at most. | review |
| **NOT-07** | Without an action, it leaves after 8 seconds. With one, or for a failure or a task under way, it stays. | test |
| **NOT-08** | It never takes the focus. | test |

NOT-02 is what WCAG criterion 2.2.1 asks of a text that goes away by itself.

## Keyboard and screen readers

It is announced without moving the person. While a task goes on, only a new title is.

After a press on a button of the page, Tab goes to the notification, then back to what follows the button. When that button leaves the page with its line, the answer gives the focus to `<main>`, with `tabindex="-1" autofocus`: Tab then goes to the notification. Escape closes the one that has the focus. When it leaves, the focus goes to the next one, otherwise back to where it came from.

The 8 seconds stop while the pointer or the keyboard is on the area, while the tab is hidden, and while a dialog, a video that fills the screen or the menu of a phone covers it. They start again from the beginning. One that arrives under them shows once they are closed.

## Without JavaScript, with htmx

Without a script, the server writes the notification in the area of the next page, where it stays, at the top of the content. Start the title of that page with it: `<title>Order 2421 is archived | Orders</title>`.

With htmx, the answer adds it on top of its usual content:

```html
<div hx-swap-oob="afterbegin:.notifications">
  <div class="notification notification-success">…</div>
</div>
```

A task under way asks for its own news, and the last answer, without `<progress>`, no longer asks:

```html
<div class="notification notification-info" id="export" hx-get="/exports/7" hx-trigger="every 2s" hx-swap="outerHTML">…</div>
```
