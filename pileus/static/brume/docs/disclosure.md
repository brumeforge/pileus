# Disclosure

Hide secondary content under a title, alone or in a list.

- **Use it** for what few people look for and can do without: advanced settings, a technical detail, the answers of a help page.
- **Use something else**: the text as it is if it fits in two lines or if nearly everyone will open it, a [segmented control](segmented.md) to go from one view to another, a [menu](menu.md) for actions, the unfolding row of a [table](table-variants.md#variants-and-states) for the detail of a row, a [code snippet](snippet.md) for code.

**Never hide** what must be read before acting: a consequence, a price, an error, a required field. Content hidden behind something that does not look like a control is lost: keep the arrow and the title, and hide nothing behind a number, an image or an icon alone.

## Example

```html
<form class="form" method="post" novalidate>
  <div class="fields">
    <div class="field">
      <label for="notify">Notify when finished</label>
      <input class="input" id="notify" name="notify" type="email" value="camille.roussel@example.org">
    </div>
    <details class="disclosure">
      <summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg>Advanced settings</summary>
      <div class="fields">
        <div class="field">
          <label for="folder">Destination folder</label>
          <input class="input" id="folder" name="folder" value="/srv/restore">
        </div>
        <label class="check"><input type="checkbox" name="checksum" checked>Compare the content of the files, not only their date</label>
      </div>
    </details>
  </div>
  <div class="actions">
    <button class="btn btn-primary" type="submit">Restore the files</button>
  </div>
</form>
```

## Variants and states

**In a list.** Blocks that follow each other, with nothing around them: a line separates them. A formatted text goes in a [long text](prose.md).

```html
<details class="disclosure">
  <summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg>How long is a backup kept?</summary>
  <p>Seven days for the nightly ones, six months for those of the first of the month.</p>
</details>
<details class="disclosure">
  <summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg>What happens to the files created since the last backup?</summary>
  <div class="prose prose-small">
    <p>They stay in place. A restore adds the files of the chosen date:</p>
    <ul>
      <li>a deleted file comes back;</li>
      <li>a modified file is put back beside the current one, with its date in the name.</li>
    </ul>
  </div>
</details>
<details class="disclosure">
  <summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg>Why is the size shown smaller than the size of my files, when nothing is missing at the other end?</summary>
  <p>Identical files are kept only once.</p>
</details>
```

**With what is hidden.** A line says it when it matters, for example if a setting was changed.

```html
<details class="disclosure">
  <summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg><span>Connection to the server <span class="hint">Port changed: 2222</span></span></summary>
  <p>Port 2222, connection by key, three attempts one minute apart.</p>
</details>
```

**With an error inside.** The server sends the block back open.

```html
<details class="disclosure" open>
  <summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg>Copy options</summary>
  <div class="field">
    <label for="target">Copy folder</label>
    <input class="input" id="target" name="target" value="srv/copy" aria-invalid="true" aria-describedby="target-error">
    <p class="error" id="target-error"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>Start with a slash: /srv/copy.</p>
  </div>
</details>
```

## Contract

| Class or attribute | Role |
|---|---|
| `<details class="disclosure">` | Required, one per block. |
| `<summary>` | Required, first child: the `chevron-right` icon, then the title. No link and no button inside. |
| `<span class="hint">` | Optional: what is hidden, in a few words. The title and the hint are then held together in a `<span>`. |
| A single element after `<summary>` | Required: the content, in a `<p>`, a `<div>`, a `fields` or a `prose`. |
| `open` | Shows the block open. |

## Rules

| Rule | | Check |
|---|---|---|
| **DEP-01** | The title says what people will find: "Advanced settings", "Connection details". Never "Learn more" or "Click here". | `check.py`, review |
| **DEP-02** | A block that contains an error arrives open. | `check.py`, review |
| **DEP-03** | No empty required field in a closed block. | `check.py`, review |
| **DEP-04** | Opening a block does not close the others: no `name` attribute. People can compare two contents, and the page does not jump. | `check.py`, test |
| **DEP-05** | No disclosure inside another one. | `check.py`, review |

## Keyboard and screen readers

Enter or Space opens and closes. As long as the block is closed, Tab skips what it contains.

The title of a section goes before the list, not in `<summary>`: several screen readers see only a button there.

## Without JavaScript, with htmx

Everything works without a script. The fields of a closed block are sent with the form.

A block replaced by a response takes the state written by the server: keep it out of the fragment, or send `open` back if it was open.

In print, a closed block stays closed.
