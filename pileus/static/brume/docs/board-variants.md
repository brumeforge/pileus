# Dashboard: variants

The contract and the rules are in [Dashboard](board.md): read it first.

## Variants

**The whole width.** `board-wide`, for a chart that covers many periods, or that is alone on its row.

```html
<h2>Storage</h2>
<div class="board">
  <figure class="chart board-wide" data-chart="lines">
    <figcaption>
      <h3>Storage used per month</h3>
      <button type="button" data-chart-switch="View as chart" hidden>View as table</button>
    </figcaption>
    <div class="chart-table" role="region" tabindex="0" aria-label="Storage used per month, as a table">
      <table>
        <thead>
          <tr><th scope="col">Month</th><th scope="col">Storage</th></tr>
        </thead>
        <tbody>
          <tr><th scope="row" data-short="Jan">January 2026</th><td><data class="number" value="702" data-unit="gigabyte">702 GB</data></td></tr>
          <tr><th scope="row" data-short="Feb">February 2026</th><td><data class="number" value="718" data-unit="gigabyte">718 GB</data></td></tr>
          <tr><th scope="row" data-short="Mar">March 2026</th><td><data class="number" value="731" data-unit="gigabyte">731 GB</data></td></tr>
          <tr><th scope="row" data-short="Apr">April 2026</th><td><data class="number" value="749" data-unit="gigabyte">749 GB</data></td></tr>
          <tr><th scope="row" data-short="May">May 2026</th><td><data class="number" value="768" data-unit="gigabyte">768 GB</data></td></tr>
          <tr><th scope="row" data-short="Jun">June 2026</th><td><data class="number" value="781" data-unit="gigabyte">781 GB</data></td></tr>
          <tr><th scope="row" data-short="Jul">July 2026</th><td><data class="number" value="826" data-unit="gigabyte">826 GB</data></td></tr>
          <tr><th scope="row" data-short="Aug">August 2026</th><td><data class="number" value="861" data-unit="gigabyte">861 GB</data></td></tr>
          <tr><th scope="row" data-short="Sep">September 2026</th><td><data class="number" value="884" data-unit="gigabyte">884 GB</data></td></tr>
          <tr><th scope="row" data-short="Oct">October 2026</th><td><data class="number" value="903" data-unit="gigabyte">903 GB</data></td></tr>
          <tr><th scope="row" data-short="Nov">November 2026</th><td><data class="number" value="927" data-unit="gigabyte">927 GB</data></td></tr>
          <tr data-partial><th scope="row" data-short="Dec">December 2026 (in progress)</th><td><data class="number" value="964" data-unit="gigabyte">964 GB</data></td></tr>
        </tbody>
      </table>
    </div>
  </figure>
  <section>
    <h3>Largest groups</h3>
    <p>Storage used, in December</p>
    <table class="ranking">
      <caption class="visually-hidden">Largest groups</caption>
      <tbody>
        <tr><th scope="row">Family</th><td><data class="number" value="402" data-unit="gigabyte">402 GB</data></td></tr>
        <tr><th scope="row">Harbor Association</th><td><data class="number" value="231" data-unit="gigabyte">231 GB</data></td></tr>
        <tr><th scope="row">Morin Garage</th><td><data class="number" value="118" data-unit="gigabyte">118 GB</data></td></tr>
      </tbody>
    </table>
  </section>
  <section>
    <h3>What takes up space</h3>
    <p><data class="number" value="964" data-unit="gigabyte">964 GB</data>, in December</p>
    <table class="share">
      <caption class="visually-hidden">What takes up space</caption>
      <tbody>
        <tr data-series="1"><th scope="row">Photos</th><td><data class="number" value="511" data-unit="gigabyte">511 GB</data></td><td><data class="number" value="53" data-unit="percent">53%</data></td></tr>
        <tr data-series="2"><th scope="row">Documents</th><td><data class="number" value="280" data-unit="gigabyte">280 GB</data></td><td><data class="number" value="29" data-unit="percent">29%</data></td></tr>
        <tr data-series="3"><th scope="row">Mail</th><td><data class="number" value="125" data-unit="gigabyte">125 GB</data></td><td><data class="number" value="13" data-unit="percent">13%</data></td></tr>
        <tr data-series="other"><th scope="row">Other</th><td><data class="number" value="48" data-unit="gigabyte">48 GB</data></td><td><data class="number" value="5" data-unit="percent">5%</data></td></tr>
      </tbody>
    </table>
  </section>
</div>
```

**Without a frame.** `board-plain`, to lay different things side by side on the page of a site: only the lines between them stay, and the text lines up with the title. A name that leads somewhere is a link, in gray.

```html
<h2>What the office sees</h2>
<div class="board board-plain">
  <section class="board-main">
    <h3><a href="table.html">Berths</a></h3>
    <div class="table"><table><caption class="visually-hidden">Berths</caption><thead><tr><th scope="col">Berth</th><th scope="col">Boat</th></tr></thead><tbody><tr><th scope="row"><a href="#example">A12</a></th><td>Marsh Heron</td></tr><tr><th scope="row"><a href="#example">C03</a></th><td>Petrel</td></tr></tbody></table></div>
  </section>
  <section class="board-side">
    <h3><a href="rows.html">On watch</a></h3>
    <ul class="rows"><li><div><strong>Hana Okafor</strong><p>Until 6:00 PM</p></div></li></ul>
  </section>
</div>
```
