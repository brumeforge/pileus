# Button: all variants

The contract and the rules are in [Button](btn.md): read it first.

## All variants

```html
<div class="table table-plain">
  <table>
    <caption class="visually-hidden">Variants of the button</caption>
    <thead>
      <tr><th scope="col">Variant</th><th scope="col">At rest</th><th scope="col">With an icon</th><th scope="col">Waiting</th><th scope="col">Unavailable</th></tr>
    </thead>
    <tbody>
      <tr>
        <th scope="row">Primary<small>btn-primary</small></th>
        <td data-label="At rest"><button class="btn btn-primary" type="button">Save</button></td>
        <td data-label="With an icon"><button class="btn btn-primary" type="button"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#check"/></svg>Save</button></td>
        <td data-label="Waiting"><button class="btn btn-primary" type="button" aria-busy="true">Save</button></td>
        <td data-label="Unavailable"><button class="btn btn-primary" type="button" aria-disabled="true">Save</button></td>
      </tr>
      <tr>
        <th scope="row">Normal<small>btn</small></th>
        <td data-label="At rest"><button class="btn" type="button">Export</button></td>
        <td data-label="With an icon"><button class="btn" type="button"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#download"/></svg>Export</button></td>
        <td data-label="Waiting"><button class="btn" type="button" aria-busy="true">Export</button></td>
        <td data-label="Unavailable"><button class="btn" type="button" aria-disabled="true">Export</button></td>
      </tr>
      <tr>
        <th scope="row">Quiet<small>btn-quiet</small></th>
        <td data-label="At rest"><button class="btn btn-quiet" type="button">Skip</button></td>
        <td data-label="With an icon"><button class="btn btn-quiet" type="button"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#x"/></svg>Skip</button></td>
        <td data-label="Waiting"><button class="btn btn-quiet" type="button" aria-busy="true">Skip</button></td>
        <td data-label="Unavailable"><button class="btn btn-quiet" type="button" aria-disabled="true">Skip</button></td>
      </tr>
      <tr>
        <th scope="row">Danger<small>btn-danger</small></th>
        <td data-label="At rest"><button class="btn btn-danger" type="button">Delete</button></td>
        <td data-label="With an icon"><button class="btn btn-danger" type="button"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#trash"/></svg>Delete</button></td>
        <td data-label="Waiting"><button class="btn btn-danger" type="button" aria-busy="true">Delete</button></td>
        <td data-label="Unavailable"><button class="btn btn-danger" type="button" aria-disabled="true">Delete</button></td>
      </tr>
      <tr>
        <th scope="row">Inline<small>btn-link</small></th>
        <td data-label="At rest"><button class="btn btn-link" type="button">Resend</button></td>
        <td data-label="With an icon"><button class="btn btn-link" type="button"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#mail"/></svg>Resend</button></td>
        <td data-label="Waiting"><button class="btn btn-link" type="button" aria-busy="true">Resend</button></td>
        <td data-label="Unavailable"><button class="btn btn-link" type="button" aria-disabled="true">Resend</button></td>
      </tr>
    </tbody>
  </table>
</div>
```

The **normal** button serves every other action, including the one that opens a deletion.

```html
<button class="btn" type="button">Export the list</button>
```

The **quiet** button goes with another one: cancel, keep, skip.

```html
<button class="btn btn-quiet" type="button">Cancel</button>
```

The **danger** button only appears at the last step, the one that destroys.

```html
<button class="btn btn-danger" type="submit">Delete the group</button>
```

An **icon** comes before the label.

```html
<button class="btn" type="button">
  <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#plus"/></svg>
  Add a passkey
</button>
```

An **icon alone** needs `btn-icon` and a name. The [tooltip](tooltip.md) shows the name on hover and by keyboard, but not by touch: keep it for a well-known action, such as copy or close.

```html
<button class="btn btn-icon" type="button" aria-label="Copy the address">
  <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>
</button>
```

The **inline action** follows a short text, without the height of a button.

```html
<span>Code sent at 2:05 PM.</span>
<button class="btn btn-link" type="button">Resend the code</button>
```

A **link** that leads to a page takes the same classes.

```html
<a class="btn" href="#example">See the log</a>
```
