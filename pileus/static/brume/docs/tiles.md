# Tiles

Choose in a collection by seeing each thing before reading its name.

- **Use it** for things that people recognize by their look: templates, logos, colors, icons, or the applications that one opens.
- **Use something else** for images to open in large ([gallery](gallery.md)), or when the name and the data matter more than the look ([row list](rows.md), [table](table.md)).

## Example

The preview is decorative: the name says the same thing. The link is in the name, and the whole tile can be clicked.

```html
<ul class="tiles">
  <li>
    <div class="tiles-view" aria-hidden="true"><img src="/media/cirrus.svg" width="88" height="88" alt=""></div>
    <div><strong><a href="#example">Cirrus</a></strong><small>Fine hooked strands of ice</small></div>
  </li>
  <li>
    <div class="tiles-view" aria-hidden="true"><img src="/media/stratus.svg" width="88" height="88" alt=""></div>
    <div><strong><a href="#example">Stratus</a></strong><small>A low, even layer</small></div>
  </li>
  <li>
    <div class="tiles-view" aria-hidden="true"><img src="/media/lenticularis.svg" width="88" height="88" alt=""></div>
    <div><strong><a href="#example">Lenticularis</a></strong><small>A lens over a mountain</small></div>
  </li>
</ul>
```

## A component as a preview

`inert` takes the preview out of the reach of the keyboard: nobody can act on it.

```html
<ul class="tiles">
  <li>
    <div class="tiles-view" aria-hidden="true" inert><button class="btn btn-primary" type="button">Save</button></div>
    <div><strong><a href="#a-component-as-a-preview">Button</a></strong><small>Run an action</small></div>
  </li>
  <li>
    <div class="tiles-view" aria-hidden="true" inert><span class="badge badge-success">Running</span></div>
    <div><strong><a href="#a-component-as-a-preview">Badge</a></strong><small>Give the state of a thing</small></div>
  </li>
</ul>
```

A component wider than the tile takes `tiles-mini`: smaller, and seen from its first corner. What sticks out is cut.

```html
<ul class="tiles">
  <li>
    <div class="tiles-view tiles-mini" aria-hidden="true" inert>
      <div class="message message-success"><svg class="icon"><use href="/static/brume/icons.svg#circle-check"/></svg><div><p>The report is ready. It covers the twelve sites and the last thirty days.</p></div></div>
    </div>
    <div><strong><a href="#a-component-as-a-preview">Message</a></strong><small>Say what happened</small></div>
  </li>
</ul>
```

## A technical name

A name to copy goes in a `<code>`. A second `<small>` leaves room for one more fact. Without a link, a tile does not react to hover.

```html
<ul class="tiles">
  <li>
    <div class="tiles-view" aria-hidden="true"><img src="/media/cumulus.svg" width="88" height="88" alt=""></div>
    <div><code>cumulus.svg</code><small>Heaped, with a flat base</small><small>SVG, 2 KB</small></div>
  </li>
  <li>
    <div class="tiles-view" aria-hidden="true"><img src="/media/nimbostratus.svg" width="88" height="88" alt=""></div>
    <div><code>nimbostratus.svg</code><small>A thick layer that rains</small><small>SVG, 3 KB</small></div>
  </li>
</ul>
```

## Small

`tiles-small`, for a large collection where each thing fits in an icon.

```html
<ul class="tiles tiles-small">
  <li>
    <div class="tiles-view" aria-hidden="true"><svg class="icon"><use href="/static/brume/icons.svg#search"/></svg></div>
    <div><code>search</code></div>
  </li>
  <li>
    <div class="tiles-view" aria-hidden="true"><svg class="icon"><use href="/static/brume/icons.svg#device-desktop"/></svg></div>
    <div><code>device-desktop</code></div>
  </li>
  <li>
    <div class="tiles-view" aria-hidden="true"><svg class="icon"><use href="/static/brume/icons.svg#users-group"/></svg></div>
    <div><code>users-group</code></div>
  </li>
</ul>
```

## To open an application

`tiles-launch`, for a page that leads to several applications or sites. The [avatar](avatar.md) of a group takes the place of the preview: the icon of the application, or its initial. Under the name, the address says where the link goes.

```html
<ul class="tiles tiles-launch">
  <li>
    <span class="avatar avatar-group" aria-hidden="true">P<img src="/media/cirrus.svg" alt=""></span>
    <div><strong><a href="#to-open-an-application">Photos</a></strong><small>photos.example.org</small></div>
  </li>
  <li>
    <span class="avatar avatar-group" aria-hidden="true">S</span>
    <div><strong><a href="#to-open-an-application">Shared documents</a></strong><small>documents.example.org</small></div>
  </li>
  <li>
    <span class="avatar avatar-group" aria-hidden="true">A<img src="/media/altocumulus.svg" alt=""></span>
    <div><strong><a href="#to-open-an-application">Accounts</a></strong><small>accounts.harbor-association.example.org</small></div>
  </li>
</ul>
```

## Contract

| Class or element | Role |
|---|---|
| `tiles` | Required, on a `<ul>`. The width gives the number of columns. |
| `tiles-small` | Optional. Narrow tiles, with centered content. |
| `tiles-launch` | Optional. Wide, low tiles: an avatar, then the name and the address. |
| `<span class="avatar avatar-group" aria-hidden="true">` | Required with `tiles-launch`, first, in place of the preview. |
| `<div class="tiles-view" aria-hidden="true">` | Required, first, without `tiles-launch`. The preview: an image, an icon, a component. What sticks out is cut. |
| `tiles-mini` | Optional, with `tiles-view`. For a component wider than the tile: smaller, from its first corner. |
| `inert` | Required on the preview if it holds a component. |
| `<div>` | Required, after the preview or the avatar. The name, in a `<strong>` or a `<code>`, then two `<small>` at most. |
| `<a>` | Optional, in the name. Only one per tile. |

## Rules

| Rule | | Check |
|---|---|---|
| **VIG-01** | The name is enough to understand, without the preview. | review |
| **VIG-02** | The whole tile leads to the page, but the link only holds the name. | test |
| **VIG-03** | Nothing in the preview can be reached by keyboard. | `check.py`, test |

## Keyboard and screen readers

Tab goes from one name to the next. The focus outline surrounds the whole tile. A screen reader announces a list and the number of tiles, without the previews.
