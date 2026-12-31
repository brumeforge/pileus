# Form

Lay out fields, from the shortest form to a page of settings.

- **Use it** for everything that is saved with a button.
- **Use something else** when each setting applies at once: [switches](switch.md) alone.

## Example

A short form fits in one column.

```html
<form class="form" method="post" novalidate>
  <div class="fields">
    <div class="field">
      <label for="group">Name of the group</label>
      <input class="input" id="group" name="group" required>
    </div>
    <div class="field">
      <label for="purpose">What is it for? <span class="optional">(optional)</span></label>
      <textarea class="input" id="purpose" name="purpose"></textarea>
    </div>
  </div>
  <div class="actions">
    <button class="btn btn-primary" type="submit">Create the group</button>
    <a class="btn btn-quiet" href="#example">Cancel</a>
  </div>
</form>
```

## Long form

**Sections** with titles. When there is enough room, the titles move beside the fields, and the buttons line up under the fields.

```html
<form class="form" method="post" novalidate>
  <section class="form-section">
    <header>
      <h2>Introduction</h2>
      <p>What a person sees before accepting an invitation.</p>
    </header>
    <div class="fields">
      <div class="field">
        <label for="space">Name of the space</label>
        <input class="input" id="space" name="space" value="Community Center of Saint-Barthélemy" required>
      </div>
    </div>
  </section>
  <section class="form-section">
    <header>
      <h2>Sign-in</h2>
      <p>Applies from the next sign-in.</p>
    </header>
    <div class="fields">
      <fieldset class="field">
        <legend>Ask for a second factor</legend>
        <label class="check"><input type="radio" name="factor" value="all">From everyone</label>
        <label class="check"><input type="radio" name="factor" value="admins" checked>From administrators only</label>
      </fieldset>
      <div class="fields-row">
        <div class="field">
          <label for="session">Stay signed in</label>
          <select class="input" id="session" name="session">
            <option>30 days</option>
            <option>7 days</option>
          </select>
        </div>
        <div class="field">
          <label for="timezone">Time zone</label>
          <select class="input" id="timezone" name="timezone">
            <option>Paris (UTC+1)</option>
            <option>Réunion (UTC+4)</option>
          </select>
        </div>
      </div>
    </div>
  </section>
  <div class="actions">
    <button class="btn btn-primary" type="submit">Save settings</button>
    <a class="btn btn-quiet" href="#example">Cancel</a>
  </div>
</form>
```

## Contract

| Class or element | Role |
|---|---|
| `<form class="form" novalidate>` | Required. Holds, in this order: [error summary](errors.md) if there are several fields, fields or sections, [button group](actions.md). |
| `fields` | Required around the [fields](field.md). One column, 480 px wide at most. |
| `fields-row` | Two short fields on one line. They stack when room is short. |
| `<section class="form-section">` | One section: a `<header>` with a title and an optional sentence, then a `fields`. |

The layout depends on the width of the form, not on the width of the screen: in a dialog, the titles stay above.

## Rules

| Rule | | Check |
|---|---|---|
| **CHP-25** | A single column of fields. `fields-row` is only for two short fields that are read together. | review |
| **CHP-26** | Sections from three subjects, or from about ten fields. With fewer of both, a plain column. | review |
| **CHP-27** | One save per form, at the end. Do not mix in a setting that applies at once. | `check.py`, review |
| **CHP-28** | A field that is asked for must be of use. Removing an optional field is better than marking it. | review |

## Keyboard and screen readers

Tab follows the order of the HTML, which is the order on screen. The titles of the sections let a screen reader move from one to the next.

## Without JavaScript, with htmx

The form is sent normally. With htmx, a 422 answer replaces the whole `<form>`, with the same `id`s.
