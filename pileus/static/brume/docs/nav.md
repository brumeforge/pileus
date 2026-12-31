# Navigation menu

Go from one screen to another, and see where one is.

- **Use it** once per page, in the header of the [page layout](page.md), which decides whether it goes at the top or on the left.
- **Use something else** to change a view in the page ([segmented control](segmented.md)), to go up from an item to its list ([back link](back.md)), or deeper still ([breadcrumb](breadcrumb.md)).

## Example

An entry is a link, with its icon. `aria-current="page"` marks the current page.

```html
<nav class="nav" aria-label="Main">
  <ul>
    <li><a href="#example" aria-current="page">
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#apps"/></svg>
      Applications
    </a></li>
    <li><a href="#example">
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users-group"/></svg>
      Groups
    </a></li>
  </ul>
</nav>
```

To see it in place: [menu at the top](page.md#menu-at-the-top), [menu on the left](page-side.md#menu-on-the-left).

## Variants and states

In the menu on the left, **titles** sort the entries. Each title names its list. It is bold, without an icon; the entries are lighter and have one.

A **number** on the right says how many items the screen holds. It does not announce something new.

```html
<nav class="nav" aria-label="Main, with titles">
  <p id="nav-access">Access</p>
  <ul aria-labelledby="nav-access">
    <li><a href="#variants-and-states" aria-current="page">
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users"/></svg>
      People
      <span class="nav-count">38</span>
    </a></li>
    <li><a href="#variants-and-states">
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users-group"/></svg>
      Groups
      <span class="nav-count">4</span>
    </a></li>
  </ul>
  <p id="nav-system">System</p>
  <ul aria-labelledby="nav-system">
    <li><a href="#variants-and-states">
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#settings"/></svg>
      Settings
    </a></li>
  </ul>
</nav>
```

The **current page** has a white line in the bar at the top, and a light pill in the menu on the left and in the open menu of a phone. The HTML is the same.

## Contract

| Class or attribute | Role |
|---|---|
| `<nav class="nav" aria-label="Main">` | Required, in `page-menu`. The name sets it apart from another navigation, such as the pages of a table. |
| `<ul>`, `<li>`, `<a>` | A list of links. This is how a screen reader announces the number of entries. |
| `<svg class="icon">` | Required, before the label. The bar at the top hides it between 760 and 960 px, so that five entries fit. |
| `aria-current="page"` | On the entry of the current page, or of the list that the item comes from. It draws the mark: no class to add. |
| `<p id>` and `aria-labelledby` | Title of a group. Menu on the left only. |
| `nav-count` | Number on the right. Menu on the left only. |

## Rules

| Rule | | Check |
|---|---|---|
| **NAV-01** | A single level of menu, always visible on a large screen. At the top: five short entries at most, without a title. On the left: eight entries at most, under three titles at most. Only a site of several dozen pages, such as a documentation, has two levels: the [sections at the top, their pages on the left](page-section.md#menu-at-the-top-and-section-on-the-left). | `check.py`, review |
| **NAV-03** | A single entry has `aria-current`, and it shows which one in both themes and in high contrast. | `check.py`, test |
| **NAV-04** | A label is a noun, of one or two words, the same as the title of the screen. | review |
| **NAV-05** | The entries keep the same order on every page. | review |
| **NAV-06** | A title does not look like an entry: it is bolder and has no icon. On a gray ground, it is also darker. | test |

## Keyboard and screen readers

Tab goes from one entry to the next, in the order of the page. These are links, not a `role="menu"`: the arrow keys do nothing.

## Without JavaScript, with htmx

Everything works without a script. An entry loads a real page: the title, the focus and the closed menu are then right by themselves. Do not replace only the content with htmx.
