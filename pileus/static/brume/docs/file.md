# File upload

Choose or drop files in a form, check them, then follow their upload.

- **Use it** to attach one or more files to a form: receipts, photos, statements.
- **Use something else** to look at images that are already online ([gallery](gallery.md)), or to offer one file in a text ([link](link.md#file-to-download)).
- **Files received** with a message have the same look, without the zone: see the [variant](file-variants.md#variants-and-states).

## Example

The whole zone can be clicked and takes the files. Their list is drawn from the `<template>`.

```html
<div class="field">
  <label for="receipts">Receipts</label>
  <div class="file" data-max-size="10000000">
    <ul></ul>
    <div class="file-add">
      <input type="file" id="receipts" name="receipts" accept=".pdf,.jpg,.jpeg,.png" aria-describedby="receipts-hint" multiple required>
      <div aria-hidden="true">
        <p class="file-fan"><span class="file-sheet">PDF</span><svg class="icon"><use href="/static/brume/icons.svg#arrow-up"/></svg><span class="file-sheet">PNG</span></p>
        <p class="file-invite"><span>Drop your files here or <b>choose them</b></span><b>Choose files</b></p>
        <p class="file-more"><svg class="icon"><use href="/static/brume/icons.svg#plus"/></svg><b>Add files</b></p>
        <p class="file-drop">Drop to add</p>
      </div>
      <p class="hint" id="receipts-hint">PDF, JPEG or PNG, up to 10&nbsp;MB per file</p>
    </div>
    <p class="file-count" role="status" data-one="{n} file, {size}" data-other="{n} files, {size}" data-refused="To send: {n} of {total}, {size}"></p>
    <div class="file-sending">
      <p data-sending="Sending: {sent} of {size}, about {time} left" data-received="Everything is sent, saving"></p>
      <button class="btn btn-link" type="button">Stop<span class="visually-hidden"> sending</span></button>
    </div>
    <template>
      <li>
        <span class="file-sheet" aria-hidden="true"></span>
        <div>
          <strong></strong>
          <p data-sending="{sent} of {size}" data-waiting="Pending, {size}"></p>
          <p class="error" data-wrong-format="Will not be sent: not a PDF, a JPEG or a PNG" data-too-heavy="Will not be sent: over 10 MB"></p>
        </div>
        <button class="btn btn-quiet btn-icon" type="button"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg><span>Remove<span class="visually-hidden"></span></span></button>
        <p class="file-sent"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#check"/></svg><span class="visually-hidden">Sent</span></p>
      </li>
    </template>
  </div>
</div>
```

## More examples

In other files. Open one only if you need what it shows:

- [Variants and states](file-variants.md#variants-and-states): Small; A single file; Already uploaded; Refused; In error; Disabled; While sending; Connection lost; Sent; Received

## Contract

| Element, class or attribute | Role |
|---|---|
| `<div class="file">` | Required, in a [`field`](field.md). Holds, in this order: the list, the addition, the count, the sending, the template. |
| `file-small` | Goes with `file`: the same zone in less height. |
| `data-max-size` | The most that a file can weigh, in bytes. 10 MB is written `10000000`. |
| `<ul>` | Required, empty at first. One row for each file. |
| `file-add` | Required. The field, its texts, then the hint. |
| `<input type="file">` | Required, first child of `file-add`. `accept` also serves to check a dropped file. |
| `<div aria-hidden="true">` | What is seen in the place of the field: `file-fan`, `file-invite`, `file-more` once the list has files, `file-drop` while files are held over it. |
| `file-fan` | The icon `arrow-up` alone, or between two `file-sheet` that name accepted formats. |
| `file-invite` | Two children: the text for the mouse, then the one for the finger, which cannot drop anything. |
| `hint` | Required: the formats and the size. Linked by `aria-describedby`. |
| `file-count` | Required, with `role="status"`. `data-refused` serves when a file is refused; without `multiple`, only when no file is left. |
| `file-sending` | Required: the sentence and the button that stops the sending. |
| `<template>` | Required. One row: the preview, the name, the detail, the refusal, the button, the check mark. `data-wrong-format` and `data-too-heavy` say why a file will not be sent. |
| `<li data-size="…">` | A file already uploaded, with its size in bytes, required for the total. A ticked [checkbox](check.md), `check no-script`, holds its identifier: it only shows without a script. |
| `data-file-failed` | On the message of the lost connection, once per form, after the [button group](actions.md): <kbd>Enter</kbd> presses the first submit button of the form, even a hidden one. |

`{n}`, `{total}`, `{size}`, `{sent}` and `{time}` take their value, written in the language of the page (`<html lang>`).

## Rules

| Rule | | Check |
|---|---|---|
| **FIC-01** | The hint gives the formats and the size before the choice. | `check.py`, review |
| **FIC-02** | A refused file stays in the list with its reason, and is not sent. The others are. | test |
| **FIC-03** | A new choice adds to the previous ones. Without `multiple`, an accepted file replaces the previous one, even already uploaded, which returns if the new one is removed. | test |
| **FIC-04** | The whole name can be read, on several lines if needed. | test |
| **FIC-05** | A file dropped beside the zone opens nothing: what was entered is not lost. | test |
| **FIC-06** | The server checks the format, the size and the content again. | review |
| **FIC-07** | A refused form does not make anyone choose again. | test |
| **FIC-08** | The cross says "Remove" in a [tooltip](tooltip.md), without covering the cross of the file before. | test |

## Keyboard and screen readers

Tab reaches the field, Enter or Space opens the file picker of the browser. The new count is announced, with the refusals. After "Remove", the focus goes to the next file, otherwise to the previous one, otherwise to the field. During the sending, it moves from the button of the form to "Stop", then to the message if the connection is lost. It does not leave a field where someone is typing.

## Without JavaScript, with htmx

Without a script, the field of the browser takes the place of the drawing, a "Keep" checkbox that of the cross, and the form is sent normally. Without `multiple`, the checkbox may then come back along with a new file: the new file replaces the old one. Without htmx, files are chosen and removed in the same way, but the sending only shows the wait of the button.

With htmx, the progress shows if the sending takes more than one second. The form has `multipart/form-data`:

```html
<form class="form" method="post" enctype="multipart/form-data" hx-post="/requests" hx-swap="outerMorph" novalidate>
  <div class="fields">…</div>
  <div class="actions">…</div>
  <div class="message message-danger" data-file-failed tabindex="-1" hidden>…</div>
</form>
```

- `outerMorph` keeps the chosen files when the server refuses the form (422): the server has nothing to store. With another swap, or without htmx, the browser empties the field: the server must then keep the files it received and write them as already uploaded.
- Without `multiple`, a refused form (422) still holds the row of the file already uploaded, even if its checkbox did not come back with the new file: it returns if the new one is removed. The request does not tell whether the person had removed it first: in doubt, nothing is lost.
- An answer without an error (2xx) empties the list: the files have arrived. If the form stays on the screen, the server writes them as already uploaded.
- The time limit of htmx does not apply to the sending of files, which takes as long as it needs.
- The maximum size of a request, on the web server, must exceed the size of all the files together.
