# File upload: variants and states

The contract and the rules are in [File upload](file.md): read it first.

## Variants and states

**Small.** `file-small` takes a third of the height: for one field among others, in a dialog or a narrow column. The rest of the HTML does not change.

```html
<div class="field">
  <label for="proof">Expense receipts</label>
  <div class="file file-small" data-max-size="10000000">
    <ul></ul>
    <div class="file-add">
      <input type="file" id="proof" name="proof" accept=".pdf,.jpg,.jpeg,.png" aria-describedby="proof-hint" multiple required>
      <div aria-hidden="true">
        <p class="file-fan"><span class="file-sheet">PDF</span><svg class="icon"><use href="/static/brume/icons.svg#arrow-up"/></svg><span class="file-sheet">PNG</span></p>
        <p class="file-invite"><span>Drop your files here or <b>choose them</b></span><b>Choose files</b></p>
        <p class="file-more"><svg class="icon"><use href="/static/brume/icons.svg#plus"/></svg><b>Add files</b></p>
        <p class="file-drop">Drop to add</p>
      </div>
      <p class="hint" id="proof-hint">PDF, JPEG or PNG, up to 10&nbsp;MB per file</p>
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

**A single file.** Without `multiple`: an accepted file replaces the previous one. A refused one shows beside it, until the next choice. The texts become singular.

```html
<div class="field">
  <label for="bank">Bank details</label>
  <div class="file" data-max-size="2000000">
    <ul></ul>
    <div class="file-add">
      <input type="file" id="bank" name="bank" accept=".pdf" aria-describedby="bank-hint" required>
      <div aria-hidden="true">
        <p class="file-fan"><svg class="icon"><use href="/static/brume/icons.svg#arrow-up"/></svg></p>
        <p class="file-invite"><span>Drop the file here or <b>choose it</b></span><b>Choose a file</b></p>
        <p class="file-more"><svg class="icon"><use href="/static/brume/icons.svg#plus"/></svg><b>Choose another file</b></p>
        <p class="file-drop">Drop to choose this file</p>
      </div>
      <p class="hint" id="bank-hint">PDF, up to 2&nbsp;MB</p>
    </div>
    <p class="file-count" role="status" data-one="{n} file, {size}" data-other="{n} files, {size}" data-refused="No file to send"></p>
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
          <p class="error" data-wrong-format="Will not be sent: not a PDF" data-too-heavy="Will not be sent: over 2 MB"></p>
        </div>
        <button class="btn btn-quiet btn-icon" type="button"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg><span>Remove<span class="visually-hidden"></span></span></button>
        <p class="file-sent"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#check"/></svg><span class="visually-hidden">Sent</span></p>
      </li>
    </template>
  </div>
</div>
```

**Already uploaded.** The server writes one row for each file it keeps. The name opens the file. Removing the row also removes its checkbox: on saving, the server deletes the files whose checkbox did not come back. Without `multiple`, a new file hides the row and holds its checkbox back; if the new file is removed, both return.

```html
<div class="field">
  <label for="kept">Trip report</label>
  <div class="file" data-max-size="10000000">
    <ul>
      <li data-size="47132">
        <span class="file-sheet" aria-hidden="true"><img src="/media/mammatus-hobart.webp" alt="" width="1600" height="1031" loading="lazy"></span>
        <div>
          <strong><a href="/media/mammatus-hobart.webp">IMG_20261212_184502_storm-clouds-at-sunset-seen-from-the-harbor.webp</a></strong>
          <p>WEBP, 47 KB, added on December 14</p>
        </div>
        <button class="btn btn-quiet btn-icon" type="button"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg><span>Remove<span class="visually-hidden"> IMG_20261212_184502_storm-clouds-at-sunset-seen-from-the-harbor.webp</span></span></button>
        <label class="check no-script"><input type="checkbox" name="kept_ids" value="12" checked>Keep<span class="visually-hidden"> IMG_20261212_184502_storm-clouds-at-sunset-seen-from-the-harbor.webp</span></label>
      </li>
      <li data-size="1200000">
        <span class="file-sheet" aria-hidden="true">PDF</span>
        <div>
          <strong><a href="#example">Port Hotel invoice.pdf</a></strong>
          <p>PDF, 1.2 MB, added on December 14</p>
        </div>
        <button class="btn btn-quiet btn-icon" type="button"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg><span>Remove<span class="visually-hidden"> Port Hotel invoice.pdf</span></span></button>
        <label class="check no-script"><input type="checkbox" name="kept_ids" value="13" checked>Keep<span class="visually-hidden"> Port Hotel invoice.pdf</span></label>
      </li>
    </ul>
    <div class="file-add">
      <input type="file" id="kept" name="kept" accept=".pdf,.jpg,.jpeg,.png" aria-describedby="kept-hint" multiple>
      <div aria-hidden="true">
        <p class="file-more"><svg class="icon"><use href="/static/brume/icons.svg#plus"/></svg><b>Add files</b></p>
        <p class="file-drop">Drop to add</p>
      </div>
      <p class="hint" id="kept-hint">PDF, JPEG or PNG, up to 10&nbsp;MB per file</p>
    </div>
    <p class="file-count" role="status" data-one="{n} file, {size}" data-other="{n} files, {size}" data-refused="To send: {n} of {total}, {size}">2 files, 1.2 MB</p>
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

**Refused.** `brume.js` writes the reason in the row, with the words of the `<template>`, and the count says what will be sent. Here, the state is already set:

```html
<div class="field">
  <label for="mixed">Receipts</label>
  <div class="file" data-max-size="10000000">
    <ul>
      <li data-size="214000">
        <span class="file-sheet" aria-hidden="true">PDF</span>
        <div>
          <strong>train-ticket.pdf</strong>
          <p>PDF, 214 KB</p>
        </div>
        <button class="btn btn-quiet btn-icon" type="button"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg><span>Remove<span class="visually-hidden"> train-ticket.pdf</span></span></button>
      </li>
      <li data-size="48200000">
        <span class="file-sheet" aria-hidden="true">MOV</span>
        <div>
          <strong>tour-of-the-room.mov</strong>
          <p>MOV, 48.2 MB</p>
          <p class="error">Will not be sent: not a PDF, a JPEG or a PNG</p>
        </div>
        <button class="btn btn-quiet btn-icon" type="button"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg><span>Remove<span class="visually-hidden"> tour-of-the-room.mov</span></span></button>
      </li>
    </ul>
    <div class="file-add">
      <input type="file" id="mixed" name="mixed" accept=".pdf,.jpg,.jpeg,.png" aria-describedby="mixed-hint" multiple>
      <div aria-hidden="true">
        <p class="file-more"><svg class="icon"><use href="/static/brume/icons.svg#plus"/></svg><b>Add files</b></p>
        <p class="file-drop">Drop to add</p>
      </div>
      <p class="hint" id="mixed-hint">PDF, JPEG or PNG, up to 10&nbsp;MB per file</p>
    </div>
    <p class="file-count" role="status" data-one="{n} file, {size}" data-other="{n} files, {size}" data-refused="To send: {n} of {total}, {size}">To send: 1 of 2, 214 KB</p>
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

**In error.** As for any [field](field.md): `aria-invalid` and the message.

```html
<div class="field">
  <label for="missing">Receipts</label>
  <div class="file" data-max-size="10000000">
    <ul></ul>
    <div class="file-add">
      <input type="file" id="missing" name="missing" accept=".pdf,.jpg,.jpeg,.png" aria-invalid="true" aria-describedby="missing-hint missing-error" multiple required>
      <div aria-hidden="true">
        <p class="file-fan"><span class="file-sheet">PDF</span><svg class="icon"><use href="/static/brume/icons.svg#arrow-up"/></svg><span class="file-sheet">PNG</span></p>
        <p class="file-invite"><span>Drop your files here or <b>choose them</b></span><b>Choose files</b></p>
        <p class="file-more"><svg class="icon"><use href="/static/brume/icons.svg#plus"/></svg><b>Add files</b></p>
        <p class="file-drop">Drop to add</p>
      </div>
      <p class="hint" id="missing-hint">PDF, JPEG or PNG, up to 10&nbsp;MB per file</p>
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
  <p class="error" id="missing-error">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
    Add at least one receipt
  </p>
</div>
```

**Disabled.** The hint says why, and the invitation disappears.

```html
<div class="field">
  <label for="closed">Receipts</label>
  <div class="file">
    <ul></ul>
    <div class="file-add">
      <input type="file" id="closed" disabled aria-describedby="closed-hint">
      <div aria-hidden="true">
        <p class="file-fan"><span class="file-sheet">PDF</span><svg class="icon"><use href="/static/brume/icons.svg#arrow-up"/></svg><span class="file-sheet">PNG</span></p>
      </div>
      <p class="hint" id="closed-hint">This request has already been reimbursed.</p>
    </div>
  </div>
</div>
```

**While sending.** `brume.js` sets `data-sending` on the zone, `data-sent` on each file that has arrived, and a `<progress>` in the others. The application writes none of it. Here, the state is already set, without the parts that it hides:

```html
<div class="file" data-sending>
  <ul>
    <li data-sent>
      <span class="file-sheet" aria-hidden="true">PDF</span>
      <div>
        <strong>train-ticket.pdf</strong>
        <p>PDF, 1 MB</p>
      </div>
      <p class="file-sent"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#check"/></svg><span class="visually-hidden">Sent</span></p>
    </li>
    <li>
      <span class="file-sheet" aria-hidden="true">PDF</span>
      <div>
        <strong>Port Hotel invoice.pdf</strong>
        <p>1 MB of 3 MB</p>
      </div>
      <progress value="0.33" aria-label="Port Hotel invoice.pdf"></progress>
    </li>
    <li>
      <span class="file-sheet" aria-hidden="true">PDF</span>
      <div>
        <strong>menu.pdf</strong>
        <p>Pending, 2 MB</p>
      </div>
      <progress value="0" aria-label="menu.pdf"></progress>
    </li>
  </ul>
  <div class="file-sending">
    <p>Sending: 2 MB of 6 MB, about 20 seconds left</p>
    <button class="btn btn-link" type="button">Stop<span class="visually-hidden"> sending</span></button>
  </div>
</div>
```

**Connection lost.** The message is at the end of the form from the start, with `hidden` and `data-file-failed`. `brume.js` shows it if the connection drops: the files stay chosen.

```html
<div class="message message-danger" data-file-failed tabindex="-1">
  <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
  <div>
    <p><strong data-stopped="Sending stopped at {sent} of {size}">Sending stopped</strong></p>
    <p>The connection was lost. Your files are kept.</p>
  </div>
  <button class="btn" type="submit">Send again</button>
</div>
```

**Sent.** The answer of the server, often a [message](message.md), takes the place of the form.

**Received.** Files that came with a message, to download. No zone to add some, no script.

```html
<div class="file file-small">
  <ul aria-label="Attachments">
    <li><span class="file-sheet" aria-hidden="true">PDF</span><div><strong>berth-plan-winter-2027.pdf</strong><p>1.4 MB</p></div><div class="actions"><a class="btn btn-quiet btn-icon" href="#example" aria-label="Download berth-plan-winter-2027.pdf"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#download"/></svg></a></div></li>
    <li><span class="file-sheet" aria-hidden="true">ZIP</span><div><strong>slipway-photos.zip</strong><p>38 MB</p></div><div class="actions"><a class="btn btn-quiet btn-icon" href="#example" aria-label="Download slipway-photos.zip"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#download"/></svg></a></div></li>
  </ul>
</div>
```
