# Sky

Open and close the page of a site in the color of its logo, with a live screen that comes out of the mist.

- **Use it** on a [site page](site.md), when the look of the application is what one comes to see.
- **Use something else** when the text says enough: the plain [`hero`](site.md) is lighter. Never in an application, where the data come first.

## Example

The opening, then the last call. The header of the page takes the tone of the sky. The cloud is the one of the logo.

```html
<body class="page-top">
  <a class="skip-link" href="#content">Skip to content</a>
  <header class="page-header">
    <a class="brand" href="#content"><img src="/static/logo.svg" width="26" height="26" alt="">Harbor</a>
  </header>
  <main class="site page-wide" id="content">
    <section class="sky" aria-labelledby="title">
      <div>
        <h1 id="title">Every berth of the marina, on one page</h1>
        <p>See which berths are free, who arrives tonight and what is left to invoice.</p>
        <div class="actions"><a class="btn" href="/start">Start a 30-day trial</a><a class="link" href="#how">See how it works</a></div>
      </div>
      <img class="sky-cloud" src="/media/clouds/cumulus.svg" width="64" height="60" alt="">
      <div class="sky-lift">
        <div class="frame"><iframe src="page-side.html" title="The list of the berths" inert></iframe></div>
        <p>A live screen, not a picture.</p>
      </div>
    </section>
    <section class="band" id="how" aria-labelledby="how-title">
      <div class="band-intro">
        <h2 id="how-title">How it works</h2>
        <p>One hour to draw the berths, then nothing to install.</p>
      </div>
    </section>
    <section class="sky sky-end" aria-labelledby="last">
      <div>
        <h2 id="last">The season opens in March</h2>
        <div class="snippet">
          <pre tabindex="0" id="install"><code>harbor new my-marina</code></pre>
          <button type="button" data-copy="install" data-copied="Copied"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"></use></svg>Copy</button>
          <p class="visually-hidden" role="status"></p>
        </div>
        <div class="actions"><a class="btn" href="/start">Start a 30-day trial</a></div>
      </div>
      <img class="sky-cloud" src="/media/clouds/cumulus.svg" width="64" height="60" alt="">
    </section>
  </main>
  <footer class="page-footer">
    <div><p>© 2026 Harbor</p></div>
  </footer>
</body>
```

Each [logo](https://brumeforge.github.io/design-system/docs/logos.md) has its cloud without the tile, in `logos/clouds/`. Copy the one of your logo beside it.

## More examples

In other files. Open one only if you need what it shows:

- [Let visitors choose the color](sky-colors.md#let-visitors-choose-the-color)

## Contract

| Class or attribute | Role |
|---|---|
| `sky` | Required, on a `<section>` of a [`site`](site.md) named by its title. |
| `<html data-accent="…">` | The [main color](https://brumeforge.github.io/design-system/docs/theming.md), the one of the logo. The sky takes it. |
| First `<div>` | Required. The title, a sentence or two, the [`actions`](actions.md). Its buttons are plain: they turn white. |
| `sky-cloud` | The cloud of the logo, decorative: `alt=""`. |
| `sky-lift` | Required in the opening. What comes out of the mist: a [`frame`](site.md#a-live-screen), and an optional `<p>`. |
| `sky-end` | Added to the `sky` that closes the page: no `sky-lift`, and the footer follows the mist. Its sentence can be a [`snippet`](snippet.md), the command to copy. |
| `<form class="sky-clouds" data-accent-switch hidden>` | Right before the `sky-cloud`, which it replaces. One radio button for each color, twelve at most. |
| `value`, `data-logo` | On each radio button: the name of the color, and the address of its logo, which goes to the header and to the tab. |
| `<img>`, `<span>` | After the radio button: the cloud, then its name, shown on hover and focus. |
| `hint` | On a `<p>` of the first `<div>`: says that the clouds can be chosen. It hides with them. |

## Rules

| Rule | | Check |
|---|---|---|
| **SKY-01** | Two skies at most: the opening and the last call. No `band-accent` beside them. | `check.py`, review |
| **SKY-02** | The text stays on the plain sky, never on the mist, where white is hard to read. | test |
| **SKY-03** | Four lines of text at most before the actions. A longer text reaches the mist. | review |
| **SKY-04** | What moves stops when the device asks for less motion. | test |

## Keyboard and screen readers

The clouds are one stop of the <kbd>Tab</kbd> key. The arrows go from one to the next, and the page takes the color at once. The name of the cloud shows above it.

## Without JavaScript

The form and its hint stay hidden, and the `sky-cloud` takes their place.
