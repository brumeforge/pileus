# Sky: let visitors choose the color

The contract and the rules are in [Sky](sky.md): read it first.

## Let visitors choose the color

For a site whose visitors choose its color, as the documentation of Brume does. The other clouds float around, and the one that is picked comes forward. The choice is kept, and any other `data-accent-switch` of the page follows it.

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
        <p class="hint">Try a cloud: the whole page takes its color.</p>
      </div>
      <form class="sky-clouds" data-accent-switch hidden>
        <fieldset>
          <legend class="visually-hidden">Main color of the page</legend>
          <label><input type="radio" name="sky" value="cirrus" data-logo="/media/cirrus.svg"><img src="/media/clouds/cirrus.svg" width="64" height="60" alt=""><span>Cirrus</span></label>
          <label><input type="radio" name="sky" value="cirrocumulus" data-logo="/media/cirrocumulus.svg"><img src="/media/clouds/cirrocumulus.svg" width="64" height="60" alt=""><span>Cirrocumulus</span></label>
          <label><input type="radio" name="sky" value="cirrostratus" data-logo="/media/cirrostratus.svg"><img src="/media/clouds/cirrostratus.svg" width="64" height="60" alt=""><span>Cirrostratus</span></label>
          <label><input type="radio" name="sky" value="altocumulus" data-logo="/media/altocumulus.svg"><img src="/media/clouds/altocumulus.svg" width="64" height="60" alt=""><span>Altocumulus</span></label>
          <label><input type="radio" name="sky" value="altostratus" data-logo="/media/altostratus.svg"><img src="/media/clouds/altostratus.svg" width="64" height="60" alt=""><span>Altostratus</span></label>
          <label><input type="radio" name="sky" value="lenticularis" data-logo="/media/lenticularis.svg"><img src="/media/clouds/lenticularis.svg" width="64" height="60" alt=""><span>Lenticularis</span></label>
          <label><input type="radio" name="sky" value="cumulonimbus" data-logo="/media/cumulonimbus.svg"><img src="/media/clouds/cumulonimbus.svg" width="64" height="60" alt=""><span>Cumulonimbus</span></label>
          <label><input type="radio" name="sky" value="pileus" data-logo="/media/pileus.svg"><img src="/media/clouds/pileus.svg" width="64" height="60" alt=""><span>Pileus</span></label>
          <label><input type="radio" name="sky" value="nimbostratus" data-logo="/media/nimbostratus.svg"><img src="/media/clouds/nimbostratus.svg" width="64" height="60" alt=""><span>Nimbostratus</span></label>
          <label><input type="radio" name="sky" value="cumulus" data-logo="/media/cumulus.svg" checked><img src="/media/clouds/cumulus.svg" width="64" height="60" alt=""><span>Cumulus</span></label>
          <label><input type="radio" name="sky" value="stratocumulus" data-logo="/media/stratocumulus.svg"><img src="/media/clouds/stratocumulus.svg" width="64" height="60" alt=""><span>Stratocumulus</span></label>
          <label><input type="radio" name="sky" value="stratus" data-logo="/media/stratus.svg"><img src="/media/clouds/stratus.svg" width="64" height="60" alt=""><span>Stratus</span></label>
        </fieldset>
      </form>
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
        <p>Draw your berths now, and be ready for the first boat.</p>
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
