# Button group

Keep together the buttons that act on the same thing.

- **Use it** at the end of a form, in the header of a page about one thing, under a section.
- **Use something else** when there is only one action without an explanation (a [button](btn.md) alone), when a single option applies at a time ([segmented control](segmented.md)), or for the less frequent actions ([action menu](menu.md)).

## Example

```html
<div class="actions">
  <button class="btn btn-primary" type="submit">Save profile</button>
  <button class="btn btn-quiet" type="button">Cancel</button>
</div>
```

## Variants and states

With an icon button, which keeps its size on a phone.

```html
<div class="actions">
  <button class="btn" type="button">Export the list</button>
  <button class="btn btn-icon" type="button" aria-label="Adjust the display">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#settings"/></svg>
  </button>
</div>
```

With an unavailable action and its reason.

```html
<div class="actions">
  <button class="btn" type="button">Suspend the account</button>
  <button class="btn" type="button" aria-disabled="true" aria-describedby="group-why">Delete the account</button>
  <p id="group-why">This is the only person who manages this space. Give this role to someone else first.</p>
</div>
```

With the result of an action, once it is done.

```html
<div class="actions">
  <button class="btn" type="button">Send a test email</button>
  <p role="status">Email sent to camille@example.org.</p>
</div>
```

## Contract

| Class or attribute | Role |
|---|---|
| `<div class="actions">` | Required. Lines up the buttons and lets them wrap. |
| `btn` | The [buttons](btn.md), direct children of the group. |
| `<p>` | Optional. The reason of an unavailable action, or a result (`role="status"`). |

Up to 760 px wide, the buttons share the line, and a long label takes a line of its own.

## Rules

| Rule | | Check |
|---|---|---|
| **ACT-01** | The primary button comes first. In a dialog, it comes last. | `check.py`, review |
| **ACT-02** | An unavailable action comes last, with its reason right after it. | `check.py`, review |
| **ACT-03** | A group has only one unavailable action with a reason. If there are two, make two groups. | review |
| **ACT-04** | An icon button goes with a single text button. After two, it ends up alone on its line on a phone. | review |

## Keyboard and screen readers

Tab goes from one button to the next, in the order shown. The group is not announced: the title of the section already says what the actions are about.
