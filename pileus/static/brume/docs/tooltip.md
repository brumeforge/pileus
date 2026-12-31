# Tooltip

Name a button that only shows an icon, on hover and by keyboard.

- **Nothing to write**: every [button](btn.md) or link that only shows an icon has one. It takes its `aria-label`, already required for screen readers.
- **Use something else** when not everyone knows the action (a word next to the icon), for an explanation (a hint under the [field](field.md)), or for what must be read (a [message](message.md)).

## Example

Hover over the gear, or reach it with Tab.

```html
<div class="actions">
  <button class="btn" type="button">Export the list</button>
  <button class="btn btn-icon" type="button" aria-label="Adjust the display">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#settings"/></svg>
  </button>
</div>
```

A link that only shows an icon has its tooltip too.

```html
<a class="btn btn-icon" href="#example" aria-label="Next page">
  <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg>
</a>
```

## Position

Above the button, or below when there is no room. At the edge of the screen, it shifts to stay whole. A long name wraps at 280 px.

In the `table-menu` column of a [table](table.md) and in a list of [files](file.md), it goes on the left: above, it would cover the button of the previous row.

```html
<div class="table">
  <table>
    <caption class="visually-hidden">Groups and their members</caption>
    <thead>
      <tr><th scope="col">Name</th><th scope="col">Created</th><th scope="col" class="table-menu"><span class="visually-hidden">Actions</span></th></tr>
    </thead>
    <tbody>
      <tr>
        <th scope="row">Administration</th>
        <td data-label="Created"><time datetime="2025-01-12">Jan 12, 2025</time></td>
        <td class="table-menu"><button class="btn btn-quiet btn-icon" type="button" aria-label="Actions on Administration"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#dots"/></svg></button></td>
      </tr>
      <tr>
        <th scope="row">Media</th>
        <td data-label="Created"><time datetime="2026-06-19">Jun 19, 2026</time></td>
        <td class="table-menu"><button class="btn btn-quiet btn-icon" type="button" aria-label="Actions on Media"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#dots"/></svg></button></td>
      </tr>
    </tbody>
  </table>
</div>
```

In an [audio](audio.md) or [video](video.md) player, it goes under the buttons, to leave the slider free. In full screen, there is no room: it goes back above.

## Contract

| Class or attribute | Role |
|---|---|
| `<button>` or `<a href>` | Required. The tooltip goes on nothing else. |
| `<svg class="icon">` | Required, direct child, the only visible content. |
| `aria-label` | Required: the name shown, the same as the one for screen readers. If it changes, the tooltip follows. |
| `title` | Never: the browser would add a bubble of its own. |

`brume.js` writes and removes the `tooltip` element: it does not go in the HTML.

## Rules

| Rule | | Check |
|---|---|---|
| **INF-01** | The tooltip repeats a name. A reason, a limit or an instruction is written in the page. | review |
| **INF-02** | An icon alone is kept for a well-known action: close, copy, play, next page, "⋯". Otherwise, a word goes with it. | review |
| **INF-03** | In a list, the name says what the action is on: "Actions on Media". | `check.py`, review |
| **INF-04** | It shows by keyboard as on hover, and Escape removes it. | test |
| **INF-05** | The pointer can go over it without losing it. A click there does nothing. | test |
| **INF-06** | It stays whole on the screen, at 320 px too. | test |

INF-04 and INF-05 come from WCAG criterion 1.4.13.

## Mouse, keyboard and touch

With the mouse, it waits 0.3 seconds, so as not to blink when the pointer crosses a table. By keyboard, it shows at once, except on the icon where a dialog puts the focus as it opens: Escape then closes the dialog at the first press.

A click removes it. If the button then changes its name, the new one shows: "Mute" becomes "Unmute".

Escape removes the tooltip first. A [dialog](dialog.md) open behind it closes at the next press.

By touch, nothing shows: touching the button already runs the action. This is the reason for rule INF-02.

A screen reader reads `aria-label`, only once: the tooltip is hidden from it.

## Without JavaScript, with htmx

Without a script, or in a browser from before 2026, the name does not show. Screen readers still read it.

A button inserted later by htmx has its tooltip with nothing to set.
