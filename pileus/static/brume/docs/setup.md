# First steps page

Set up a new space in a few steps, and see it take shape.

- **Use it** once, when an application needs a few answers before it can be useful.
- **Use something else** for a task of the application itself, in several screens: [steps](steps.md), with its header and menu. If the application works without the answers, open it and ask later.

The page has no menu, since there is nowhere to go yet. The sheet beside the form shows what is already set up.

## Example

```html
<body class="setup">
  <main>
    <p class="brand"><img src="/static/logo.svg" width="32" height="32" alt="">Harbor</p>
    <h1>Set up your space</h1>
    <div class="steps-layout">
      <nav class="steps" aria-labelledby="steps">
        <p id="steps">Step 2 of 3</p>
        <ol>
          <li><a href="#step-1">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#check"/></svg>
            <span><span class="visually-hidden">Done: </span>Space</span>
          </a></li>
          <li aria-current="step"><span>Team</span></li>
          <li><span>Items</span></li>
        </ol>
      </nav>
      <form class="form" id="step" method="post" novalidate>
        <header>
          <h2>Invite your team</h2>
          <p class="muted">The people who lend things with you.</p>
        </header>
        <div class="field">
          <label for="email">Email address</label>
          <input class="input" id="email" name="email" type="email" autocapitalize="none" spellcheck="false">
        </div>
        <div class="actions">
          <button class="btn btn-primary" type="submit">Send invitation</button>
          <button class="btn" type="submit" name="to" value="back" formnovalidate>Previous step</button>
          <button class="btn btn-quiet" type="submit" name="to" value="skip" formnovalidate>Skip for now</button>
        </div>
      </form>
    </div>
  </main>
  <aside class="page-art" aria-labelledby="so-far">
    <div class="so-far">
      <header>
        <img src="/static/logo.svg" width="44" height="44" alt="">
        <div>
          <h2 id="so-far">Riverside Tool Library</h2>
          <p class="muted">riverside.example.org</p>
        </div>
      </header>
      <dl class="facts">
        <div><dt>Time zone</dt><dd>New York (UTC−5)</dd></div>
        <div><dt>People</dt><dd>
          <ul>
            <li class="byline"><span class="avatar" aria-hidden="true">CR</span><span><strong>Camille Roussel</strong><small>You, the owner</small></span></li>
          </ul>
        </dd></div>
        <div><dt>Items</dt><dd class="muted">None yet. Step 3 brings them in.</dd></div>
      </dl>
    </div>
  </aside>
  <footer>
    <p>What you enter is kept when you go back or leave.</p>
    <div>
      <button class="btn btn-link" type="submit" form="step" name="to" value="later" formnovalidate>Finish later</button>
      <a class="link" href="/help">Help</a>
    </div>
  </footer>
</body>
```

## Contract

| Class or element | Role |
|---|---|
| `setup` | Required on `<body>`. The form on one side, the sheet on the other; one above the other under 900 px. |
| `<main>` | Holds the `brand`, an `<h1>` that names the whole task, then the [`steps-layout`](steps.md) with the steps and the [form](form.md). |
| `<h2>` of the form | What this step asks. It is the title one reads: the `<h1>` stays small. |
| `<aside class="page-art">` | Required, after `<main>`. The disc in the main color, that holds the sheet. |
| `so-far` | The sheet. A `<header>` with the logo and the name of the space, then a [fact list](facts.md) with one line for each thing to set up. |
| `<footer>` | Last. Its `<div>` holds the way out, the help and the [theme switch](theme.md). |
| `form="step"` | On "Finish later": the button is out of the form, and still sends what was entered. |

## Rules

| Rule | | Check |
|---|---|---|
| **PAS-01** | Five steps at most. What can wait is asked later, in the settings. | review |
| **PAS-02** | Each step can be left and taken up again, with what was entered. | review |
| **PAS-03** | A step that is not required can be skipped, and the button says so. | review |
| **PAS-04** | The sheet shows what the server has saved, not what is being typed. What is missing says when it comes: "Step 3 brings them in." | review |
| **PAS-05** | The last step leads to the application, on a page that shows the first thing to do. | review |
| **PAS-06** | On a phone, the form comes first and the sheet last, whatever its length. | test |

## Keyboard and screen readers

The sheet is an `<aside>` that carries its name. It comes after the form, so Tab goes through the step without crossing it.
