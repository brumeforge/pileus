# Site page: a wide page

The contract and the rules are in [Site page](site.md): read it first.

## A wide page

`page-wide` gives the header, the strips and the footer 1240 px instead of 1000, larger titles, and grounds that alternate instead of lines: `band-muted` on one strip out of two. For a page that shows more than it says.

```html
<body class="page-top">
  <a class="skip-link" href="#content">Skip to content</a>
  <header class="page-header">
    <a class="brand" href="#content"><img src="/static/logo.svg" width="26" height="26" alt="">Harbor</a>
  </header>
  <main class="site page-wide" id="content">
    <section class="band band-accent hero" aria-labelledby="wide-title">
      <div>
        <h1 id="wide-title">Every berth of the marina, on one page</h1>
        <div>
          <p>See which berths are free, who arrives tonight and what is left to invoice.</p>
          <div class="actions"><a class="btn" href="/start">Start a 30-day trial</a></div>
        </div>
      </div>
    </section>
    <section class="band" aria-labelledby="wide-screen">
      <div class="band-intro">
        <h2 id="wide-screen">The day at a glance</h2>
        <p>What the harbor office opens every morning.</p>
        <a class="link" href="/tour">See the tour<svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg></a>
      </div>
      <div class="frame"><iframe src="page-side.html" title="The list of the berths" loading="lazy" inert></iframe></div>
    </section>
    <section class="band band-muted" aria-labelledby="wide-more">
      <div class="band-intro">
        <h2 id="wide-more">Made for the pontoon</h2>
        <p>It reads in the sun, and holds in one hand.</p>
      </div>
      <div class="split">
        <div><h3>Without a network</h3><p>The list of the day stays on the phone.</p></div>
        <div><h3>At night</h3><p>The dark theme follows the device.</p></div>
      </div>
      <div class="split">
        <div><h3>For the office</h3><p>One bill for the season, sent on the first of the month.</p></div>
        <div><h3>For the skippers</h3><p>Their berth and the code of the gate, by text message.</p></div>
      </div>
    </section>
  </main>
  <footer class="page-footer">
    <div><p>© 2026 Harbor</p></div>
  </footer>
</body>
```
