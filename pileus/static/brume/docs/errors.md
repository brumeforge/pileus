# Error summary

Say that a form was refused, and lead to each field to correct.

- **Use it** at the top of a form of several fields that the server refused, even for a single error.
- **Use something else** when the cause is not a field: a [message](message.md) for an outage, an expired session or refused credentials. In a [dialog](dialog.md), or with a [single field](#a-single-field), the error under the field is enough.

## Example

```html
<form class="form" method="post" novalidate>
  <div class="errors" role="group" tabindex="-1" aria-labelledby="errors-title">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
    <div>
      <h2 id="errors-title">The invitation was not sent</h2>
      <ul>
        <li><a href="#guest">Complete the email address, for example name@example.org</a></li>
        <li><a href="#teams">Choose at least one group</a></li>
      </ul>
    </div>
  </div>
  <div class="fields">
    <div class="field">
      <label for="guest">Email address</label>
      <input class="input" id="guest" name="guest" type="email" value="anne-sophie@" required aria-invalid="true" aria-describedby="guest-error">
      <p class="error" id="guest-error">
        <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
        Complete the email address, for example name@example.org
      </p>
    </div>
    <fieldset class="field" aria-describedby="teams-error">
      <legend>Groups</legend>
      <label class="check"><input type="checkbox" id="teams" name="teams" value="volunteers" aria-invalid="true">Volunteers</label>
      <label class="check"><input type="checkbox" name="teams" value="treasury" aria-invalid="true">Treasury</label>
      <p class="error" id="teams-error">
        <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
        Choose at least one group
      </p>
    </fieldset>
  </div>
  <div class="actions">
    <button class="btn btn-primary" type="submit">Send the invitation</button>
  </div>
</form>
```

## A single field

No summary: it would say the same thing twice, a few pixels apart. The field takes the focus instead, with `autofocus` in the answer of the server, and its error is read after its label. The example leaves it out so that this page does not scroll.

```html
<form class="form" method="post" novalidate>
  <div class="fields">
    <div class="field">
      <label for="team-name">Name of the group</label>
      <input class="input" id="team-name" name="team-name" value="Media" required aria-invalid="true" aria-describedby="team-name-error">
      <p class="error" id="team-name-error">
        <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
        Another group is already called Media: choose another name
      </p>
    </div>
  </div>
  <div class="actions">
    <button class="btn btn-primary" type="submit">Rename the group</button>
  </div>
</form>
```

The title of the page still starts with "Error:". A refusal that is not about the field is a [message](message.md) above the form.

## Contract

| Class or attribute | Role |
|---|---|
| `errors` | Required. First child of the [form](form.md). |
| `role="group"` and `aria-labelledby` | Required. The title is read when the summary takes the focus. |
| `tabindex="-1"` | Required. Lets it take the focus without adding a stop for the Tab key. |
| `autofocus` | To add in the answer of the server. The example leaves it out so that this page does not scroll. Only one per page. |
| `<a href="#…">` | The `id` of the control, not the one of the message. For a group, the one of the first option. |

The level of the title follows the page. Its look does not change.

## Rules

| Rule | | Check |
|---|---|---|
| **CHP-21** | The title says what did not happen, not "Error". | review |
| **CHP-22** | One line per field, in the order of the form, with the same text as next to the field. | review |
| **CHP-23** | The title of the page (`<title>`) starts with "Error:". | review |
| **CHP-24** | What was entered is kept, except passwords and codes. | review |

## Keyboard and screen readers

The summary takes the focus, then Tab goes from one line to the next. Enter leads to the field, whose label stays in sight. Do not add `role="alert"`: the message would be read twice.

## Without JavaScript, with htmx

Nothing depends on a script. The server answers 422 with the whole form, and htmx 4 inserts it. `autofocus` works in both cases. A line stays after its field is corrected, until the form is sent again.
