# Instructions

Do something in order, with what each step needs at hand.

- **Use it** to install, connect or repair something outside the screen: each step has a title, and may have a code to copy.
- **Use something else** to show progress in a form ([steps](steps.md)), or for short items in a text (the numbered list of a [long text](prose.md)).

## Example

```html
<ol class="procedure">
  <li>
    <h3>Install the agent on each computer</h3>
    <p>On a Mac or on Linux, one command.</p>
    <div class="snippet">
      <pre tabindex="0" id="install"><code>curl -fsSL https://get.example.org | sh</code></pre>
      <button type="button" data-copy="install" data-copied="Copied"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>Copy</button>
      <p class="visually-hidden" role="status"></p>
    </div>
  </li>
  <li>
    <h3>Choose what to copy</h3>
    <p>Folders, the shared drive, mailboxes.</p>
  </li>
  <li>
    <h3>Leave the computers on tonight</h3>
    <p>Tomorrow morning, the web app shows what was copied.</p>
  </li>
</ol>
```

## Contract

| Class or element | Role |
|---|---|
| `<ol class="procedure">` | Required. The numbers come from the list. |
| `<li>` | A step: its title, then a sentence, then what it needs, such as a [code snippet](snippet.md) or a [link](link.md). |

## Rules

| Rule | | Check |
|---|---|---|
| **MAR-01** | The title of a step is what to do, starting with a verb. | review |
| **MAR-02** | One action per step. Five steps at most: beyond that, make several parts. | `check.py`, review |
| **MAR-03** | The last step says how one knows that it worked. | review |
