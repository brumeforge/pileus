# Error page

Say what happened and what to do next, when the page cannot be shown.

- **Use it** when the whole page is missing: unknown address, access denied, outage, maintenance.
- **Use something else** when the rest of the page is still useful ([empty state](empty.md) or [message](message.md)), or for a refused form ([error summary](errors.md)).

The page has no header and no menu, even when the application works. It names the person signed in only when [the account is the problem](#wrong-account). The logo says where one is, the button says where to go.

## Page not found

```html
<body class="error-page">
  <main>
    <div>
      <p class="brand"><img src="/static/logo.svg" width="32" height="32" alt="">Harbor</p>
      <h1>This page does not exist, or no longer does</h1>
      <p>It may have been moved or deleted. If you typed the address, a character may be missing.</p>
      <div class="actions">
        <a class="btn btn-primary" href="/">Go to the home page</a>
        <a class="btn" href="/search">Search for a page</a>
      </div>
    </div>
    <svg class="error-drawing" width="340" height="320" aria-hidden="true"><use href="/static/brume/drawings.svg#missing"/></svg>
  </main>
</body>
```

If the application has no search, keep the first button alone. For a deleted item, the button leads to its list: "See the people".

## Access denied

Say who the page is for, and who can give access.

```html
<body class="error-page">
  <main>
    <div>
      <p class="brand"><img src="/static/logo.svg" width="32" height="32" alt="">Harbor</p>
      <h1>You do not have access to this page</h1>
      <p>It is reserved for the people who manage groups. Anne-Sophie de La Rochefoucauld-Montmorency can give you access.</p>
      <div class="actions">
        <a class="btn btn-primary" href="/">Go to the home page</a>
        <a class="btn" href="/sign-in">Switch accounts</a>
      </div>
    </div>
    <svg class="error-drawing" width="340" height="320" aria-hidden="true"><use href="/static/brume/drawings.svg#locked"/></svg>
  </main>
</body>
```

Someone who is not signed in is not denied access: lead them to the sign-in page, then to the page they asked for.

## Wrong account

When another account of the same person may open the page, such as an invitation sent to another address, name the one in use. Signing out changes something on the server, so it is a form: `actions` goes on the `<form>`, around the link and the button.

```html
<body class="error-page">
  <main>
    <div>
      <p class="brand"><img src="/static/logo.svg" width="32" height="32" alt="">Harbor</p>
      <h1>This invitation is for another account</h1>
      <p>You are signed in as Camille Roussel, camille@example.org. Sign in with the address that received it.</p>
      <form class="actions" method="post" action="/sign-out">
        <button class="btn btn-primary" type="submit">Use another account</button>
        <a class="btn" href="/">Home page</a>
      </form>
    </div>
    <svg class="error-drawing" width="340" height="320" aria-hidden="true"><use href="/static/brume/drawings.svg#locked"/></svg>
  </main>
</body>
```

## Outage

```html
<body class="error-page">
  <main>
    <div>
      <p class="brand"><img src="/static/logo.svg" width="32" height="32" alt="">Harbor</p>
      <h1>The application is not responding</h1>
      <p>The problem is on our side. Try again in a few minutes, then check that your last changes were saved.</p>
      <div class="actions">
        <a class="btn btn-primary" href="">Try again</a>
        <a class="btn" href="mailto:help@example.org">Write to help@example.org</a>
      </div>
    </div>
    <svg class="error-drawing" width="340" height="320" aria-hidden="true"><use href="/static/brume/drawings.svg#broken"/></svg>
  </main>
</body>
```

`href=""` requests the current address again, with its filters and without a script.

## Maintenance

The time of return makes the title. If it is not known: "Harbor is down for maintenance", and promise nothing.

```html
<body class="error-page">
  <main>
    <div>
      <p class="brand"><img src="/static/logo.svg" width="32" height="32" alt="">Harbor</p>
      <h1>Back around 2:30 PM</h1>
      <p>Harbor is down for maintenance this Tuesday, December 29, until about 2:30 PM, Paris time. Everything you saved is kept.</p>
      <div class="actions">
        <a class="btn btn-primary" href="">Try again</a>
      </div>
    </div>
    <svg class="error-drawing" width="340" height="320" aria-hidden="true"><use href="/static/brume/drawings.svg#waiting"/></svg>
  </main>
</body>
```

## When the application is down

The outage and maintenance pages are **static files, sent by the web server** (nginx, Caddy…) in place of the application. The whole file:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>The application is not responding | Harbor</title>
  <link rel="stylesheet" href="/static/brume/brume.min.css">
</head>
<body class="error-page">
  …
</body>
</html>
```

- The web server also sends `/static/`, without going through the application.
- Addresses start with `/`, because the page shows at any address.
- No script. The page therefore follows the theme of the device, even if the person chose another one in the application.
- If even the stylesheet is missing, the text and the links remain, and the drawing goes away.

## Contract

| Element, class or attribute | Role |
|---|---|
| `<body class="error-page">` | Required. Holds a single `<main>`, without `page-header`. |
| `<div>`, first child of `<main>` | Required. All the text, in this order: brand, title, explanation, actions. |
| `<p class="brand">` | Required. The logo, with an empty `alt`, and the name of the application. No link: the button is enough. |
| `<h1>` | Required. The `<title>` starts with the same text. |
| `<p>` | Required. Two or three sentences. |
| `actions` | Required. One `btn-primary`, then a second button at most. On a `<form method="post">` when one of them sends something. |
| `<svg class="error-drawing" width="340" height="320" aria-hidden="true">` | Required, after the text. On a phone, it shows above it, or stays beside it when the screen is held sideways. |

| Situation | Drawing | Status code |
|---|---|---|
| Page not found | `drawings.svg#missing` | 404 |
| Access denied | `drawings.svg#locked` | 403 |
| Outage | `drawings.svg#broken` | The one of the outage: 500, 502, 503 or 504 |
| Maintenance | `drawings.svg#waiting` | 503, with `Retry-After` if the time of return is known |

## Rules

| Rule | | Check |
|---|---|---|
| **ERR-01** | The title says what happened in everyday words. No code ("404"), no "Error", no "Oops". | `check.py`, review |
| **ERR-02** | Do not blame: "a character may be missing", not "you mistyped the address". For an outage, say that the problem comes from the application. | review |
| **ERR-03** | The first button says where it leads or what it does. A second one only if it really helps. | review |
| **ERR-04** | Promise only what is certain: a time of return, data that is kept. | review |
| **ERR-05** | The outage and maintenance pages do not depend on the application: no script, no data about the person. | test for the script, review |
| **ERR-06** | If the very existence of the page is confidential, answer "page not found" instead of access denied. | review |
| **ERR-07** | No automatic retry: the page would change while it is read. | review |

## Keyboard and screen readers

The `<title>`, read on arrival, already says what happened. There is no `role="status"` area, no focus to move and no skip link: the first press on Tab leads to the main button. The drawing is not announced.

## Without JavaScript, with htmx

Everything works without a script.

This page must not land in a part of a screen. When the request has the `HX-Request-Type: partial` header, answer with a [message](message.md). A list plans for its failure with `data-failed`: see the [spinner](spinner.md#variants-and-states).
