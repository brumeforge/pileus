# Dialog: variants and states

The contract and the rules are in [Dialog](dialog.md): read it first.

## Variants and states

**Simple confirmation**, for an inconvenient action that can be done again. Without a field, the focus lands on the first button, the one that changes nothing.

```html
<button class="btn" type="button" command="show-modal" commandfor="remove">Remove the key</button>

<dialog class="dialog" id="remove" aria-labelledby="remove-title" aria-describedby="remove-text">
  <form method="post">
    <h2 id="remove-title">Remove “Spare key kept in the hallway drawer”?</h2>
    <p id="remove-text">This key will no longer let you sign in. You will have one passkey left, “Office computer”.</p>
    <div class="actions">
      <button class="btn btn-quiet" type="button" command="close" commandfor="remove">Keep the key</button>
      <button class="btn btn-danger" type="submit" data-busy="Removing">Remove the key</button>
    </div>
  </form>
</dialog>
```

**Short entry**, one to three questions. The title is enough: no introduction.

```html
<button class="btn" type="button" command="show-modal" commandfor="invite">Invite someone</button>

<dialog class="dialog" id="invite" aria-labelledby="invite-title">
  <form method="post" novalidate>
    <h2 id="invite-title">Invite someone to Media</h2>
    <div class="field">
      <label for="invite-email">Email address</label>
      <input class="input" id="invite-email" name="email" type="email" autocomplete="off" required>
    </div>
    <div class="field">
      <label for="invite-role">Role</label>
      <select class="input" id="invite-role" name="role">
        <option value="member">Member</option>
        <option value="manager">Manages the group</option>
      </select>
    </div>
    <div class="field">
      <label for="invite-note">Welcome note <span class="optional">(optional)</span></label>
      <textarea class="input" id="invite-note" name="note"></textarea>
    </div>
    <div class="actions">
      <button class="btn btn-quiet" type="button" command="close" commandfor="invite">Cancel</button>
      <button class="btn btn-primary" type="submit" data-busy="Sending">Send the invitation</button>
    </div>
  </form>
</dialog>
```

**Information to keep**, shown only once. `closedby="none"` keeps the Escape key from closing it. The [codes](codes.md) have their own page.

```html
<button class="btn" type="button" command="show-modal" commandfor="backup">Show the new codes</button>

<dialog class="dialog" id="backup" closedby="none" aria-labelledby="backup-title" aria-describedby="backup-text">
  <form method="dialog">
    <h2 id="backup-title">Your backup codes</h2>
    <p id="backup-text">They replace your second factor if you lose your phone. Each code works only once. They will not be shown again.</p>
    <ul class="codes" id="backup-codes">
      <li><code>7KQF-4MRN</code></li>
      <li><code>X2PD-9HTW</code></li>
      <li><code>B6VC-3JLG</code></li>
      <li><code>N8RY-5SKE</code></li>
      <li><code>4TZM-QW7A</code></li>
      <li><code>H9FL-2XDP</code></li>
    </ul>
    <div class="actions">
      <button class="btn" type="button" data-copy="backup-codes" data-copied="Codes copied">
        <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>
        Copy the codes
      </button>
      <p class="visually-hidden" role="status"></p>
      <button class="btn btn-primary" type="submit">I have stored these codes</button>
    </div>
  </form>
</dialog>
```

**Refused entry.** The server sends the `<form>` back with the error under the [field](field.md), without a summary: with three questions at most, everything is in sight. Add `autofocus` to the first field in error, which the example leaves out.

```html
<button class="btn" type="button" command="show-modal" commandfor="refused">Delete the group, name refused</button>

<dialog class="dialog" id="refused" aria-labelledby="refused-title" aria-describedby="refused-text">
  <form method="post" novalidate>
    <h2 id="refused-title">Delete the Media group?</h2>
    <p id="refused-text">6 people will lose access to Movies and shows and to Photos. This deletion is permanent.</p>
    <div class="field">
      <label for="refused-name">Type “Media” to confirm</label>
      <input class="input" id="refused-name" name="name" value="media" autocomplete="off" required aria-invalid="true" aria-describedby="refused-error">
      <p class="error" id="refused-error">
        <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
        The name does not match: type Media, with a capital M
      </p>
    </div>
    <div class="actions">
      <button class="btn btn-quiet" type="button" command="close" commandfor="refused">Keep the group</button>
      <button class="btn btn-danger" type="submit" data-busy="Deleting">Delete the group</button>
    </div>
  </form>
</dialog>
```
