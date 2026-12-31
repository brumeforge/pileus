# Footer: variants and states

The contract and the rules are in [Footer](footer.md): read it first.

## Variants and states

**Public site.** Groups of links above the same line, in columns: up to four in a page, two on a phone. The languages are a group like the others.

```html
<footer class="page-footer">
  <nav aria-label="Footer">
    <div>
      <p id="footer-product">Product</p>
      <ul aria-labelledby="footer-product">
        <li><a href="#example">Features</a></li>
        <li><a href="#example">Pricing</a></li>
        <li><a href="#example">What’s new</a></li>
      </ul>
    </div>
    <div>
      <p id="footer-help">Help</p>
      <ul aria-labelledby="footer-help">
        <li><a href="#example">Documentation</a></li>
        <li><a href="#example">Ask a question</a></li>
        <li><a href="#example">Report a vulnerability</a></li>
      </ul>
    </div>
    <div>
      <p id="footer-languages">Languages</p>
      <ul aria-labelledby="footer-languages">
        <li><a href="#example" aria-current="true">English</a></li>
        <li><a href="#example" lang="fr" hreflang="fr">Français</a></li>
        <li><a href="#example" lang="de" hreflang="de">Deutsch</a></li>
      </ul>
    </div>
  </nav>
  <div>
    <p><img src="/static/logo.svg" width="20" height="20" alt="">© 2026 Harbor Association</p>
    <ul>
      <li><a href="#example">Legal notice</a></li>
      <li><a href="#example">Privacy</a></li>
      <li><a href="#example">Accessibility: partially compliant</a></li>
    </ul>
  </div>
</footer>
```

**Current page.** On a page that the footer leads to, its link stands out.

```html
<footer class="page-footer">
  <div>
    <p>Harbor <a href="#example">4.12.0</a></p>
    <ul>
      <li><a href="#example">Help</a></li>
      <li><a href="#example" aria-current="page">Privacy</a></li>
      <li><a href="#example">Legal notice</a></li>
    </ul>
  </div>
</footer>
```

**Ongoing incident.** A [badge](badge.md) follows the link for as long as the incident lasts. When all is well, the link stands alone.

```html
<footer class="page-footer">
  <div>
    <p>Harbor <a href="#example">4.12.0</a></p>
    <ul>
      <li><a href="#example">Help</a></li>
      <li><a href="#example">Service status <span class="badge badge-warning">Incident</span></a></li>
      <li><a href="#example">Legal notice</a></li>
    </ul>
  </div>
</footer>
```
