# Avatar

Recognize a person or a group at a glance, by an image or initials.

- **Use it** before the name of a person or a group, where people look for one among others, and for the account in the menu.
- **Use something else** for a photo to look at ([image](image.md)), or to name a group in a cell ([tag](badge.md)). No avatar in a log: it would repeat the same faces on every row.

## Example

Round for a person, a rounded square with `avatar-group` for a group. The initials are always written; the image, if there is one, covers them.

```html
<ul class="rows">
  <li>
    <div>
      <span class="avatar" aria-hidden="true">CR<img src="/media/portrait.webp" alt=""></span>
      <strong>Camille Roussel</strong>
      <p>Can edit, since October 3, 2026</p>
    </div>
    <div class="actions">
      <button class="btn" type="button">Remove<span class="visually-hidden"> Camille Roussel</span></button>
    </div>
  </li>
  <li>
    <div>
      <span class="avatar avatar-group" aria-hidden="true">F</span>
      <strong>Family</strong>
      <p>Group of 6 people, can view</p>
    </div>
    <div class="actions">
      <button class="btn" type="button">Remove<span class="visually-hidden"> Family</span></button>
    </div>
  </li>
  <li>
    <div>
      <span class="avatar" aria-hidden="true">AV</span>
      <strong>Anne-Sophie Vandenbroucke-Delacourt</strong>
      <p>Can edit, since March 8, 2025</p>
    </div>
    <div class="actions">
      <button class="btn" type="button">Remove<span class="visually-hidden"> Anne-Sophie Vandenbroucke-Delacourt</span></button>
    </div>
  </li>
</ul>
```

## Variants and states

**In a table.** Before the name, in the cell that names the row.

```html
<div class="table">
  <table>
    <caption class="visually-hidden">People</caption>
    <thead>
      <tr><th scope="col">Name</th><th scope="col">Last sign-in</th></tr>
    </thead>
    <tbody>
      <tr><th scope="row"><span class="avatar" aria-hidden="true">CR<img src="/media/portrait.webp" alt=""></span><a href="#example">Camille Roussel</a><small>camille@example.org</small></th><td data-label="Seen:"><time datetime="2026-12-28T09:12">Today, 9:12 AM</time></td></tr>
      <tr><th scope="row"><span class="avatar" aria-hidden="true">TK<img src="/media/portrait-tall.webp" alt=""></span><a href="#example">Théo Kouassi</a><small>theo@example.org</small></th><td data-label="Seen:"><time datetime="2026-12-27T21:03">Yesterday, 9:03 PM</time></td></tr>
      <tr><th scope="row"><span class="avatar" aria-hidden="true">AV</span><a href="#example">Anne-Sophie Vandenbroucke-Delacourt</a><small>anne-sophie@example.org</small></th><td data-label="Seen:"><time datetime="2026-12-10">Dec 10, 2026</time></td></tr>
    </tbody>
  </table>
</div>
```

In a table without a frame, it is level with the text of the page.

```html
<div class="table table-plain">
  <table>
    <caption class="visually-hidden">Groups of Camille Roussel</caption>
    <thead>
      <tr><th scope="col">Group</th><th scope="col" class="number">People</th></tr>
    </thead>
    <tbody>
      <tr><th scope="row"><span class="avatar avatar-group" aria-hidden="true">C<img src="/media/cirrus.svg" alt=""></span><a href="#example">Clouds</a></th><td class="number" data-label="People:">24</td></tr>
      <tr><th scope="row"><span class="avatar avatar-group" aria-hidden="true">NS</span><a href="#example">Night shift</a></th><td class="number" data-label="People:">4</td></tr>
    </tbody>
  </table>
</div>
```

**For the account.** In the `account` of the [page layout](page.md), a link or a button, it is smaller, with nothing to add.

```html
<a class="account" href="/account">
  <span class="avatar" aria-hidden="true">CR</span>
  Camille Roussel
</a>
```

**With what goes with the name.** `byline` says who, then when or in what capacity: the author of a text, the members of a space.

```html
<p class="byline">
  <span class="avatar" aria-hidden="true">AV</span>
  <span><strong>Anne-Sophie Vandenbroucke-Delacourt</strong><small>Owner of the space</small></span>
</p>
```

**Without a name beside it.** When there is really no room, the avatar carries the full name. The name is read, and shown on hover, but not by touch: it must be found elsewhere on the page.

```html
<span class="avatar" role="img" title="Sacha Morel">SM</span>
```

**Image loading.** A plain ground holds the place, and the name is read beside it.

**Image not found.** The initials come back, as for a person without an image.

## Contract

| Class or attribute | Role |
|---|---|
| `<span class="avatar">` | Required. First child of what carries the name: the `<div>` of a [row](rows.md), the `<th scope="row">` cell of a [table](table.md), the `account` link, a `byline`. |
| Text | Required, even with an image: one or two letters. |
| `avatar-group` | Added for a group. |
| `<img src="…" alt="">` | Optional, after the initials. `alt` is always empty. |
| `aria-hidden="true"` | Required next to the written name. |
| `role="img"` and `title` | In place of `aria-hidden`, only without a name beside it. `title` is the full name. |

`byline` holds the avatar, then a `<span>` with the name in a `<strong>` and the rest in a `<small>`. In a list, it goes on the `<li>`.

The size depends on the place: 24 px for the account, 32 px elsewhere.

## Rules

| Rule | | Check |
|---|---|---|
| **AVA-01** | Round for a person, square for a group, in the whole application. | review |
| **AVA-02** | Initials: the first letter of the first and the last word, in capitals, with their accents. A single word gives a single letter. | `check.py`, review |
| **AVA-03** | No color drawn from the name: it would pass for a state. | review |
| **AVA-04** | The name is written beside it, and the avatar stays silent. Alone, it says the full name. | test |
| **AVA-05** | An image that is not found leaves the initials in sight. | test |
| **AVA-06** | The image is cropped to its center, never stretched. Provide a square version of at least 96 px, not the whole photo. | test, review |
| **AVA-07** | The image comes from the application. An outside service would know who looks at whom. | review |
| **AVA-08** | In a list, every row has an avatar, or none does. | review |

## Keyboard and screen readers

The avatar does not take the focus: the name carries the link. A screen reader says "Camille Roussel", without the initials.

## Without JavaScript, with htmx

Everything shows without a script, except when an image is not found: it then hides the initials, and the name stays beside it. `brume.js` removes that image, also in a fragment added later. When there is no image, do not write an `<img>`.
