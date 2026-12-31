# Steps: variants and states

The contract and the rules are in [Steps](steps.md): read it first.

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
