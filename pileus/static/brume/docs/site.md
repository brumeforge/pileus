# Site page

Say what a product does, show it, and lead to the first try.

- **Use it** for the public page of a product, or the home page of an organization.
- **When the look is what people come to see**, open it with a [sky](sky.md) instead of the `hero`.
- **Use something else** for the screens of the application ([page layout](page.md)), or for a text to read ([article](story.md)).

The page keeps the header of `page-top`. Its `<main>` holds strips that reach both edges, and their content stays on the width of the page.

## Example

```html
<body class="page-top">
  <a class="skip-link" href="#content">Skip to content</a>
  <header class="page-header">
    <a class="brand" href="#content"><img src="/static/logo.svg" width="26" height="26" alt="">Harbor</a>
    <button class="btn" type="button" popovertarget="menu"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#menu-2"/></svg>Menu</button>
    <div class="page-menu" id="menu" popover>
      <nav class="nav" aria-label="Main">
        <ul>
          <li><a href="#how"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#activity"/></svg>How it works</a></li>
          <li><a href="#questions"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#info-circle"/></svg>Questions</a></li>
        </ul>
      </nav>
      <a class="account" href="/sign-in"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#user-circle"/></svg>Sign in</a>
    </div>
  </header>
  <main class="site" id="content">
    <section class="band band-accent hero" aria-labelledby="title">
      <div>
        <h1 id="title">Every berth of the marina, on one page</h1>
        <div>
          <p>See which berths are free, who arrives tonight and what is left to invoice.</p>
          <div class="actions">
            <a class="btn" href="/start">Start a 30-day trial</a>
            <a class="link" href="#how">See how it works</a>
          </div>
        </div>
      </div>
    </section>
    <section class="band band-lift" aria-labelledby="shown">
      <div class="frame">
        <header>
          <h2 id="shown">Port of Lorient</h2>
          <p>42 berths taken out of 60</p>
        </header>
        <div class="split">
          <div>
            <h3>Arriving tonight</h3>
            <ul class="rows">
              <li><div><strong>Pen Duick</strong><p>Berth B12, 14 m</p></div><span class="badge badge-success">Ready</span></li>
              <li><div><strong>Belem</strong><p>Berth A2, 58 m</p></div><span class="badge badge-warning">Too long</span></li>
            </ul>
          </div>
          <div>
            <h3>Berth B12</h3>
            <dl class="facts">
              <div><dt>Water</dt><dd>3.2 m deep</dd></div>
              <div><dt>Power</dt><dd>16 A</dd></div>
            </dl>
          </div>
        </div>
      </div>
    </section>
    <section class="band" id="how" aria-labelledby="how-title">
      <div class="band-intro">
        <h2 id="how-title">How it works</h2>
        <p>One hour to draw the berths, then nothing to install.</p>
      </div>
      <p>Draw the pontoons, give each berth its size, and invite the harbor office.</p>
    </section>
    <section class="band" id="questions" aria-labelledby="questions-title">
      <div class="split split-aside">
        <div class="band-intro">
          <h2 id="questions-title">Questions</h2>
          <p>Another one? <a href="mailto:hello@example.org">Write to us</a></p>
        </div>
        <div>
          <details class="disclosure">
            <summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg>Does it work without a network?</summary>
            <p>The list of the day stays on the phone. Changes leave when the network is back.</p>
          </details>
        </div>
      </div>
    </section>
    <section class="band band-accent" aria-labelledby="last">
      <div class="split split-end">
        <div class="band-intro">
          <h2 id="last">The season opens in March</h2>
          <p>Draw your berths now, and be ready for the first boat.</p>
        </div>
        <div class="actions"><a class="btn" href="/start">Start a 30-day trial</a></div>
      </div>
    </section>
  </main>
  <footer class="page-footer">
    <div>
      <p>© 2026 Harbor</p>
      <ul>
        <li><a href="/security">Security</a></li>
        <li><a href="/terms">Terms</a></li>
      </ul>
    </div>
  </footer>
</body>
```

## A live screen

A `frame` can hold a page of the application, in an `<iframe>`. It has the theme, the main color and the logo of the page around it, and follows them when they change. `inert` leaves it out of reach: it shows the product, and nobody gets lost in it. `data-theme` keeps one theme; `data-accent` and `data-logo`, together, keep one color and its logo.

```html
<div class="frame"><iframe src="page-side.html" title="The list of the berths, at night" data-theme="dark" data-accent="cirrus" data-logo="/media/cirrus.svg" loading="lazy" inert></iframe></div>
```

## More examples

In other files. Open one only if you need what it shows:

- [A wide page](site-wide.md#a-wide-page)

## Contract

| Class or element | Role |
|---|---|
| `site` | Required on `<main>`, in a `page-top`. Lets the strips reach both edges. |
| `page-wide` | Added to `site`: 1240 px, and larger titles. |
| `band` | Required on each part, a `<section>` named by its title. A thin line separates two plain strips. |
| `band-muted` | In a `page-wide`, a gray strip between two plain ones. |
| `band-intro` | The title of a strip, and one sentence. A [`link`](link.md) after them goes to the end of the line. |
| `band-accent` | Added for a strip in the main color. Its links and its focus follow. The buttons in it are plain. |
| `hero` | Added to the first strip. Holds one `<div>`: the `<h1>`, then a `<div>` with the text and the [`actions`](actions.md). |
| `band-lift` | Added to the strip after the `hero`: what it holds rises over the color. |
| `frame` | A piece of the product: a `<header>` with its title, then a [message](message.md), a [`split`](split.md) or any component. Its buttons are `inert`: they show the product, and do nothing here. Or a single `<iframe>`, a [live screen](#a-live-screen). |
| `<iframe title="…" inert>` | A page of the same site that loads Brume. `data-theme` keeps it in `light` or `dark`; `data-accent` and `data-logo`, together, in the color of a logo. |
| `account` | In the menu, leads to the sign-in page. |

## Rules

| Rule | | Check |
|---|---|---|
| **SIT-01** | The title says what one gets, in the words of the people who will use it. Not a slogan. | review |
| **SIT-02** | The product shows on the first screen, made of real components with believable data. Never a picture of a screen. | review |
| **SIT-03** | Two strips in the main color at most: the opening and the last call. | `check.py`, review |
| **SIT-04** | One action, with the same words at the top and at the bottom. | review |
| **SIT-05** | What the product does not do is said too. | review |
| **SIT-06** | The strips reach both edges, and their text lines up with the header, at any width. | test |

## Common mistakes

- `btn-primary` in a `band-accent`: the button has the color of its ground.
- Three columns of icons with a title and a sentence each: use a [fact list](facts.md), or [instructions](procedure.md).
- An `<iframe>` without `inert`: the keyboard enters it, and the wheel stops in it.
