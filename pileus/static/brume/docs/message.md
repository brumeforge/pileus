# Message

Say what happened, or what is wrong, then what to do.

- **Use it** for what lasts: an outage, a situation that calls for a decision, a failure, a result that the person must read. It has its place in the page and stays there.
- **Use something else** for a result that may go away once read ([notification](notification.md)), for what became of one line of a list ([outcome](outcome.md)), for the state of a row ([badge](badge.md)), for a typing error (the error text of the field), or to confirm an action ([dialog](dialog.md)). Nothing at all when the result already shows.

## Example

```html
<div class="message message-success">
  <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#circle-check"/></svg>
  <div>
    <p><strong>Passkey added</strong></p>
    <p>You can now sign in with this phone.</p>
  </div>
</div>
```

## Variants and states

**Information**: news that can wait.

```html
<div class="message message-info">
  <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#info-circle"/></svg>
  <div>
    <p><strong>An update is ready</strong></p>
    <p>The application will be unavailable for about a minute. <a href="#example">Choose when to install it</a></p>
  </div>
</div>
```

**Warning**: something will not work if nothing is done.

```html
<div class="message message-warning">
  <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-triangle"/></svg>
  <div>
    <p><strong>Email sending is not set up</strong></p>
    <p>Invitations will not go out. <a href="#example">Set up email sending</a></p>
  </div>
</div>
```

**Error**: something failed.

```html
<div class="message message-danger">
  <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
  <div>
    <p><strong>Photos stopped responding at 2:10 PM</strong></p>
    <p>The other applications work. <a href="#example">See the log</a></p>
  </div>
</div>
```

**A single sentence**, when it says everything.

```html
<div class="message message-success">
  <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#circle-check"/></svg>
  <div><p>Your password has been changed.</p></div>
</div>
```

**With a [button](btn.md)**, to act without leaving the page. It goes after the text, alone or in its form. It shows on the right, or under the text when room is short.

```html
<div class="message message-danger">
  <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
  <div>
    <p><strong>Last night’s backup failed</strong></p>
    <p>The disk is full. Earlier backups can still be read.</p>
  </div>
  <button class="btn" type="button">Run the backup again</button>
</div>
```

**With a form**, when the button sends something to the server. Next to a single sentence, the button is level with its first line.

```html
<div class="message message-warning">
  <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-triangle"/></svg>
  <div><p>Noé Lambert’s invitation has expired.</p></div>
  <form method="post">
    <button class="btn" type="submit" data-busy="Sending">Send a new one</button>
  </form>
</div>
```

## Contract

| Element or class | Role |
|---|---|
| `message` | Required. |
| `message-info`, `message-success`, `message-warning`, `message-danger` | Required, one at a time. |
| `<svg class="icon" aria-hidden="true">` | Required, first. In the order of the classes above: `info-circle`, `circle-check`, `alert-triangle`, `alert-circle`. |
| `<div>` | Required, right after the icon. Holds all the text. |
| `<p><strong>` | The title. Optional if one sentence is enough. |
| `<button>`, `<a class="btn">` or `<form>` | Optional, right after the `<div>`. Only one. |

## Rules

| Rule | | Check |
|---|---|---|
| **MSG-01** | A message says what happened, then what to do. | review |
| **MSG-02** | No error and no useful information in a message that goes away by itself. | review |
| **MSG-03** | The result already shows on the screen: no message on top of it. | review |
| **MSG-04** | The text is enough to understand, without the color or the icon. | review |
| **MSG-05** | A button acts, and there is only one. A link leads elsewhere. | `check.py`, review |
| **MSG-06** | No cross to close it: the message goes when the situation changes. | review |
| **MSG-07** | A message is announced only once: by the area, by the focus or by the title of the page. | review |

## Keyboard and screen readers

How a message is announced depends on how it arrives.

| Situation | What to do |
|---|---|
| It arrives without a change of page | Insert it in a `role="status"` area already in the page. It is read without moving the person. |
| It replaces the button that was just pressed | Give it the focus, with `tabindex="-1"` and `autofocus`, outside any announced area. Otherwise, the keyboard starts again from the top of the page. |
| A new page shows | Start the title of the page with the message: `<title>Passkey added \| Security</title>`. Place it at the top of the content, without an area or the focus. |
| It describes a situation that lasts | Add nothing. It is read where it stands. |
| Waiting would lose some work | Use a `role="alert"` area, which interrupts the reading. For example, a session about to expire. |

The area is empty when the page loads, and stays in the page:

```html
<div id="messages" role="status" aria-atomic="true"></div>
```

- Change only its content, never the area itself.
- Do not hide it when it is empty, neither with `hidden` nor with `display: none`: the first message would not be announced.
- One message at a time: the new one replaces the old one.

## Without JavaScript, with htmx

Without a script, the next page holds the message, and its title announces it.

With htmx, the answer fills the area, on top of its usual content:

```html
<div id="messages" hx-swap-oob="innerHTML">
  <div class="message message-success">…</div>
</div>
```

Without htmx, a script that replaces the pressed button calls `focus()` on the message itself: `autofocus` is not always enough once the page is loaded.
