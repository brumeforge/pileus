# Message thread

Follow an exchange in order, and answer.

- **Use it** for a chat, the letters of a mail, the comments under a record.
- **Use something else** for what happened, without anyone speaking ([timeline](timeline.md)).

## Example

```html
<ol class="thread">
  <li class="separator">Tuesday, December 29</li>
  <li>
    <span class="avatar" aria-hidden="true">OA</span>
    <header><h3>Oluwaseun Adebayo-Fitzgerald</h3><time datetime="2026-12-29T08:50">8:50 AM</time></header>
    <p>High tide on Thursday is at 7:48 AM.</p>
  </li>
  <li>
    <span class="avatar" aria-hidden="true">AM</span>
    <header><h3>Alex Morgan</h3><time datetime="2026-12-29T09:02">9:02 AM</time></header>
    <blockquote><b>Oluwaseun</b> High tide on Thursday is at 7:48 AM.</blockquote>
    <p>So the lift has to start by 7:30. Anyone against meeting at seven?</p>
  </li>
  <li class="separator thread-new">New messages</li>
  <li>
    <span class="avatar" aria-hidden="true">PR</span>
    <header><h3>Priya Raman</h3><time datetime="2026-12-29T10:41">10:41 AM</time></header>
    <p>Seven works.</p>
  </li>
  <li class="thread-more">
    <h3 class="visually-hidden">Priya Raman</h3>
    <p>The crane is confirmed too.</p>
  </li>
</ol>
<p class="typing" role="status">Tomasz Wrona is typing…</p>
<form class="composer" method="post">
  <label class="visually-hidden" for="draft">Message to haul-out</label>
  <textarea id="draft" name="message" rows="1" placeholder="Message haul-out" required></textarea>
  <div>
    <button class="btn btn-quiet btn-icon" type="submit" name="add" value="file" formnovalidate aria-label="Attach a file"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#paperclip"/></svg></button>
    <button class="btn btn-primary" type="submit" data-busy="Sending"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#send"/></svg>Send</button>
  </div>
</form>
```

## Variants

**Letters.** `thread-ruled` separates longer texts with a line, and puts the hour at the end. The text is a [`prose prose-small`](prose.md).

```html
<ol class="thread thread-ruled">
  <li>
    <span class="avatar" aria-hidden="true">AM</span>
    <header><h3>Alex Morgan</h3><time datetime="2026-12-22T17:40">Dec 22, 5:40 PM</time><p>to Oluwaseun, Priya</p></header>
    <div class="prose prose-small"><p>Looks right to me, apart from Marigold.</p><p>Can we also settle the invoice before anything moves?</p></div>
  </li>
  <li>
    <span class="avatar" aria-hidden="true">OA</span>
    <header><h3>Oluwaseun Adebayo-Fitzgerald</h3><time datetime="2026-12-29T09:15">Today, 9:15 AM</time><p>to Alex Morgan, Priya Raman</p></header>
    <div class="prose prose-small"><p>Revision 4 is attached. Marigold goes to bay 6.</p></div>
  </li>
</ol>
```

Files that came with a message go under its text: see [received files](file-variants.md#variants-and-states).

## Contract

| Class or element | Role |
|---|---|
| `<ol class="thread">` | Required. The oldest first. |
| `<li>` | A message: the [`avatar`](avatar.md), a `<header>`, then the text. |
| `<header>` | The name in a title, the `<time>`, and for a letter a `<p>` with who receives it. |
| `thread-more` | On a message that follows one of the same person at once: no avatar, no header. Its author stays in a `visually-hidden` title. |
| `<blockquote>` | What the message answers, on one line. |
| `<li class="separator">` | A new day. With `thread-new`: where the unread part starts. |
| `thread-ruled` | Added for letters. |
| `typing` | Optional, under the thread, with `role="status"`: who is writing. Keep it empty in the page when nobody is. |
| `composer` | A `<form>`: a hidden `<label>`, a `<textarea rows="1">` that grows with the text (where the browser cannot, it has three lines and a handle), then a `<div>` with the tools and the button that sends, last. |

## Rules

| Rule | | Check |
|---|---|---|
| **MSF-01** | Everybody is on the same side, oneself too: the name says who speaks, not a color or a side. | review |
| **MSF-02** | Enter makes a new line. If the app sends with Enter, it says so next to the field. | review |
| **MSF-03** | "New messages" stays where it was when the page opened, until the next visit. | review |
| **MSF-04** | A message that did not leave stays in the field or in the thread, with what to do. | review |
| **MSF-05** | The writing field grows up to 160 px, then scrolls. | test |
