# Steps

Say where one is in a task over several screens, and what is left.

- **Use it** when a step depends on the one before: connect an application, then test it.
- **Use something else** when the answers do not depend on each other, even if there are many: a [form with sections](form.md#long-form).

## Example

A whole screen, with the menu at the top: the steps stand in a column, to the left of the form.

```html
<body class="page-top">
  <a class="skip-link" href="#content">Skip to content</a>
  <header class="page-header">
    <a class="brand" href="#home"><img src="/static/logo.svg" width="26" height="26" alt="">Harbor</a>
    <button class="btn" type="button" popovertarget="menu">
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#menu-2"/></svg>
      Menu
    </button>
    <div class="page-menu" id="menu" popover>
      <nav class="nav" aria-label="Main">
        <ul>
          <li><a href="#applications" aria-current="page">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#apps"/></svg>
            Applications
          </a></li>
          <li><a href="#groups">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users-group"/></svg>
            Groups
          </a></li>
        </ul>
      </nav>
      <a class="account" href="#account">
        <span class="avatar" aria-hidden="true">CR</span>
        Camille Roussel
      </a>
    </div>
  </header>
  <main id="content">
    <h1>Connect an application</h1>
    <div class="steps-layout">
      <nav class="steps" aria-labelledby="steps">
        <p id="steps">Step 3 of 4</p>
        <ol>
          <li><a href="#step-1">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#check"/></svg>
            <span><span class="visually-hidden">Done: </span>Application</span>
          </a></li>
          <li><a href="#step-2">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#check"/></svg>
            <span><span class="visually-hidden">Done: </span>Return addresses</span>
          </a></li>
          <li aria-current="step"><span>Groups</span></li>
          <li><span>Test</span></li>
        </ol>
      </nav>
      <form class="form" method="post" novalidate>
        <h2>Who can open the shared calendar?</h2>
        <div class="fields">
          <fieldset class="field">
            <legend>Allowed groups</legend>
            <label class="check"><input type="checkbox" name="group" value="office" checked>Office</label>
            <label class="check"><input type="checkbox" name="group" value="saturday">Saturday volunteers</label>
          </fieldset>
        </div>
        <div class="actions">
          <button class="btn btn-primary" type="submit">Continue</button>
          <button class="btn" type="submit" name="to" value="previous">Previous step</button>
          <a class="btn btn-quiet" href="#applications">Leave</a>
        </div>
      </form>
    </div>
  </main>
</body>
```

The place of the steps follows the menu of the [page layout](page.md), without any change to the HTML:

| Menu of the application | Steps |
|---|---|
| At the top, `page-top` | In a column, to the left of the form. The current step has a gray ground and an outline. |
| On the left, `page-side`, or a page without a menu | In a row, above the form. The current step has a blue line. |
| Little room, on a phone for example | "Step 3 of 4" and one line for each step. The title of the screen gives the name of the step. |

## Variants and states

**First step.** Nothing is done yet, so there is no link.

```html
<nav class="steps" aria-labelledby="steps-first">
  <p id="steps-first">Step 1 of 3</p>
  <ol>
    <li aria-current="step"><span>Application</span></li>
    <li><span>Groups</span></li>
    <li><span>Test</span></li>
  </ol>
</nav>
```

**Step that can be opened again.** Its name is a link, after the check.

```html
<nav class="steps" aria-labelledby="steps-open">
  <p id="steps-open">Step 2 of 3</p>
  <ol>
    <li><a href="#variants-and-states">
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#check"/></svg>
      <span><span class="visually-hidden">Done: </span>Application</span>
    </a></li>
    <li aria-current="step"><span>Groups</span></li>
    <li><span>Test</span></li>
  </ol>
</nav>
```

**Step that cannot be opened again.** The check stays, the link becomes a `<span>`.

```html
<nav class="steps" aria-labelledby="steps-closed">
  <p id="steps-closed">Step 3 of 3</p>
  <ol>
    <li><span>
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#check"/></svg>
      <span><span class="visually-hidden">Done: </span>Password</span>
    </span></li>
    <li><span>
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#check"/></svg>
      <span><span class="visually-hidden">Done: </span>Backup codes</span>
    </span></li>
    <li aria-current="step"><span>Passkey</span></li>
  </ol>
</nav>
```

## Contract

| Element, class or attribute | Role |
|---|---|
| `<div class="steps-layout">` | Required, direct child of `<main>`. Holds the steps, then the [form](form.md) or the content of the step. |
| `<nav class="steps" aria-labelledby>` | Required. Its name is the sentence "Step 3 of 4". |
| `<p id>` | Required, first child. Visible in a column and when there is little room, always read by a screen reader. |
| `<ol>`, `<li>` | One step per `<li>`, in order. The number is added by itself. |
| `aria-current="step"` | On the `<li>` of the current step, and on it alone. It draws the mark, and all that comes before it becomes "done". |
| `<a href>` or `<span>` | Required, only child of the `<li>`. A link for a step that is done and can be opened again, a `<span>` otherwise. |
| `check` icon and "Done:" | Required in each step that is done. The check replaces the number. |

## Rules

| Rule | | Check |
|---|---|---|
| **ETP-01** | Steps only if one depends on the other. Otherwise, a single form with sections. | review |
| **ETP-02** | Three to five steps, each named in one to three words. Beyond that, shorten the task. | `check.py`, review |
| **ETP-03** | Only one step carries `aria-current`, and one sees which in both themes and in high contrast. | `check.py`, test |
| **ETP-04** | A step to come is never a link. | `check.py`, review |
| **ETP-05** | The `<h1>` names the task and does not change. An `<h2>` says what the step asks for: on a phone, nothing else names it. | review |
| **ETP-06** | "Previous step" is a button of the form, to keep what was entered. A link to a step that is done, however, leaves the screen without sending anything. | review |
| **ETP-07** | The number of steps does not change along the way. | review |
| **ETP-08** | Once all is done, the steps go away: the screen gives the result and what comes next. | review |

## Keyboard and screen readers

Tab goes through the steps that are done, then through the form. When there is little room, their names are hidden on screen but still read, and a link appears under the lines when the keyboard reaches it.

The `<title>` of the page starts with the step, "Step 3 of 4: Groups", so that it is heard on arrival.

## Without JavaScript, with htmx

Everything works without a script: each step is a page, with its own address. The Back button of the browser then returns to the step before. An error in the form sends the same step back, with the [error summary](errors.md).

With htmx, a 422 answer replaces the `<form>` alone. To change step, load the whole page.
