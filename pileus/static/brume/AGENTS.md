# Brume, guide for agents

For an application whose interface uses Brume, a design system in plain HTML and CSS. This folder is a copy, and `VERSION` tells which one: never edit it. An update replaces it whole.

## Write a page

1. Find the component in the tables below, from the need.
2. Read its page in `docs/`. It gives the HTML, its contract and its rules.
3. Copy the HTML as it is. Change the texts, the addresses, the `id`s and the `name`s.
4. Online, start a whole screen from a [template](#templates).
5. Check the HTML that the application sends, with the `check.py` of this folder, `python3 static/brume/check.py page.html`, and correct what it reports. [More about it](https://brumeforge.github.io/design-system/docs/check-html.md).

A page holds the simplest example, the contract and the rules. When a component has many variants, they are in other files: its page names them, open one only for what you need.

To recall what a component requires without reading its page again, look for its class in `check.py`: the table `CHECKS`, at the top, has one line for each requirement that a program can verify. `grep '\.facts' static/brume/check.py` gives those of the fact list. It does not replace the page, which has the HTML and the rules that need a judgment.

A page starts like this:

```html
<!DOCTYPE html>
<html lang="en" data-accent="cumulus">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Devices | Harbor</title>
  <link rel="stylesheet" href="/static/brume/brume.min.css">
  <script src="/static/brume/brume.min.js"></script>
</head>
```

The script has no `defer`. `data-accent` is the main color, the one of the logo: `altocumulus`, `altostratus`, `cirrocumulus`, `cirrostratus`, `cirrus`, `cumulonimbus`, `cumulus`, `lenticularis`, `nimbostratus`, `pileus`, `stratocumulus`, `stratus`. Without a match, see [theming](https://brumeforge.github.io/design-system/docs/theming.md). Before going live, complete the head: description, icons, sharing. See [head tags](https://brumeforge.github.io/design-system/docs/head.md).

`/static/brume/` stands for the function of your framework that gives the address of a static file: use it for the stylesheet, the scripts and every icon, such as `{% static 'brume/icons.svg' %}#search` in Django. The address then changes with the content, and no browser keeps an old file: see [production](https://brumeforge.github.io/design-system/docs/production.md).

The body follows the [page layout](docs/page.md). What goes in `<main>`, in this order, after the empty area of the [notifications](docs/notification.md) if the app has some:

| Screen | Order in `<main>` | Pages to read |
|---|---|---|
| List | `page-head` with the title and the main action, `filters`, `results`, `table`, then a `dialog` if an action needs one | [Page layout](docs/page.md), [filters](docs/filters.md), [table](docs/table.md), [menu](docs/menu.md), [dialog](docs/dialog.md), [badge](docs/badge.md) |
| One record | `back`, `page-head` with the name and its actions, `facts`, then the related lists. When the facts are only looked up, they go in the side column of a `split` | [Back link](docs/back.md), [facts](docs/facts.md), [side column](docs/split.md), [rows](docs/rows.md), [timeline](docs/timeline.md) |
| Form | `page-head` with the title, then `form`: `errors` first when it was refused, the fields, `actions` | [Form](docs/form.md), [field](docs/field.md), [checkbox and radio](docs/check.md), [error summary](docs/errors.md) |
| Settings | `page-head`, then a `form-section` for each subject | [Form](docs/form.md), [switch](docs/switch.md), [split layout](docs/split.md) |
| Dashboard | `page-head`, `figures`, then the `board` | [Dashboard](docs/board.md), [key figures](docs/figures.md), [chart](docs/chart.md) |

## Rules

- Use the classes of these pages only. Never invent one, never guess a variant: if a page does not show it, it does not exist.
- No `style` attribute, no inline script, no `<style>`: pages run under a strict security policy.
- No margin, color or size of your own around components: `form`, `actions`, `page-head` and the others place what they hold.
- In the application's own CSS, colors come from the tokens, `var(--ink)`, `var(--line)`…, never from a value. That CSS always wins over Brume, without `!important`.
- A state is an attribute, not a class: `aria-current`, `aria-invalid`, `aria-busy`. An unavailable button has `aria-disabled="true"` and its reason next to it: with `disabled`, the keyboard would skip it.
- Buttons, links and fields are the native elements. A link goes somewhere, a button does something.
- One `btn-primary` in a page, first in its `actions`. A dialog and a filter panel have their own. In a dialog, it comes last.
- What cannot be undone is confirmed in a [dialog](docs/dialog.md) that asks to type the name. In a list, do not write one dialog for each row: the action loads the dialog of its row with htmx, or leads to a page with the same form.
- After a refused form, the `<title>` starts with "Error:".
- Every field has a `<label>`. An icon alone in a button needs an `aria-label`.
- An icon comes from `icons.svg`: `<svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#search"/></svg>`. The names are the `id`s of that file. For another one, copy the paths of the outline icon of [Tabler](https://tabler.io/icons) in a `<symbol>` of a file of the application, such as `/static/icons.svg`: see [icons](https://brumeforge.github.io/design-system/docs/icons.md). Never draw one, never add it to this folder.
- Red, amber and green are for states. A state is always written too, never told by its color alone.
- Numbers and money are written for the person who reads: see [number and amount](docs/number.md).
- A date in the text is written by the server, in the language of the page, inside `<time datetime="2026-12-28T09:12">Today, 9:12 AM</time>`: the day in words when it is close, the year when it is not the current one. The script does not change it.
- The page works without JavaScript wherever its component says so: keep the forms and the links real.

## Components

### Actions

| Need | Component | Class | Other words |
|---|---|---|---|
| Run an action, or lead to a page with the same visual weight. | [Button](docs/btn.md) | `btn` | cta submit |
| Keep together the buttons that act on the same thing. | [Button group](docs/actions.md) | `actions` |  |
| Put behind a button the less frequent actions on one thing. | [Action menu](docs/menu.md) | `menu` | dropdown context overflow kebab more language switcher locale translation |
| Lead to a page, a file or another site. | [Link](docs/link.md) | `link` |  |
| Name a button that only shows an icon, on hover and by keyboard. | [Tooltip](docs/tooltip.md) | — | hint title popover bubble help |

### Forms

| Need | Component | Class | Other words |
|---|---|---|---|
| Lay out fields, from the shortest form to a page of settings. | [Form](docs/form.md) | `form` |  |
| Enter text or choose in a list, with a label, a hint and an error. | [Field](docs/field.md) | `field` | input textbox textarea select dropdown form entry |
| Choose a value in a long list by typing a few letters. | [Field with suggestions](docs/suggest.md) | `data-suggest` | autocomplete combobox typeahead datalist select list country city search |
| Enter a password, and be able to read it again. | [Password](docs/password.md) | `password` | passphrase show hide reveal |
| Type or paste the short code of an authenticator or a message. | [One-time code](docs/code.md) | `input-code` | otp 2fa mfa pin verification |
| Enter a date, a time or both, in a form. | [Date and time](docs/date.md) | `date` | calendar datepicker date picker day birthday birth deadline schedule hour clock |
| Choose or drop files in a form, check them, then follow their upload. | [File upload](docs/file.md) | `file` | dropzone drop zone drag and drop attachment attach import browse uploader input file |
| Tick one or more options, or pick a single one, in a form to save. | [Checkbox and radio](docs/check.md) | `check` | checkbox tick box radio button option consent |
| Turn a setting on or off, with an immediate effect. | [Switch](docs/switch.md) | `switch` | toggle on off |
| Pick one of two to four options, all visible, with an immediate effect. | [Segmented control](docs/segmented.md) | `segmented` | tabs button group toggle group |
| Say that a form was refused, and lead to each field to correct. | [Error summary](docs/errors.md) | `errors` | validation form errors |

### Navigation

| Need | Component | Class | Other words |
|---|---|---|---|
| The frame of each screen once signed in: menu, account and content. | [Page layout](docs/page.md) | `page-top` | layout shell template frame sidebar |
| Let people in, on a page that shows the application before they enter it. | [Sign-in page](docs/sign-in.md) | `sign-in` | login log in authentication two-factor passkey |
| Set up a new space in a few steps, and see it take shape. | [First steps page](docs/setup.md) | `setup` | onboarding setup wizard getting started welcome |
| Say what a product does, show it, and lead to the first try. | [Site page](docs/site.md) | `site` | landing page hero marketing one-page website home banner |
| Open and close the page of a site in the color of its logo, with a live screen that comes out of the mist. | [Sky](docs/sky.md) | `sky` | hero landing page banner cover clouds mist illustration background color picker call to action |
| Go through a list and read what is open, without losing one's place. | [Two panes](docs/panes.md) | `panes` | master detail split view inbox list detail mail layout |
| Keep what goes with a screen beside it, without a page of its own. | [Side column](docs/split.md) | `split` | aside two columns sidebar rail layout |
| Go from one screen to another, and see where one is. | [Navigation menu](docs/nav.md) | `nav` | navbar sidebar tabs |
| Go up from an item to the list it comes from. | [Back link](docs/back.md) | `back` |  |
| Place a page from the third level down, and go up to each one above it. | [Breadcrumb](docs/breadcrumb.md) | `breadcrumb` | breadcrumbs path trail hierarchy |
| Say where one is in a task over several screens, and what is left. | [Steps](docs/steps.md) | `steps` | stepper wizard progress tracker multi-step form |
| Open a page or run an action by typing its name, from any screen. | [Quick search](docs/search.md) | `search` | command palette command menu shortcut spotlight |
| Choose between the theme of the device, light and dark. | [Theme switch](docs/theme.md) | `theme` | dark light mode appearance |
| Say who runs the site, and lead to help and legal pages from anywhere. | [Footer](docs/footer.md) | `page-footer` | page bottom legal notice privacy cookies languages copyright |

### Data

| Need | Component | Class | Other words |
|---|---|---|---|
| Compare similar items, sort them, and select several to act on. | [Table](docs/table.md) | `table` | grid data grid datagrid list expandable collapsible rows detail log pagination |
| Show a few items, each with its own actions. | [Row list](docs/rows.md) | `rows` | list items |
| Compare a few offers, and choose one. | [Plans](docs/plans.md) | `plans` | pricing table prices subscription tiers comparison |
| Show what is known about one thing: names and their values. | [Fact list](docs/facts.md) | `facts` | description list definition key value properties |
| Narrow a list down to what one is looking for. | [Filters](docs/filters.md) | `filters` | filter facet facets faceted search refine sort query token bar |
| Choose the dates that a list or a chart looks between. | [Period](docs/period.md) | `period` | date range picker daterange timeframe calendar |
| Write a number, a price or a measure the way the person is used to. | [Number and amount](docs/number.md) | `number` | currency money price figure percent percentage unit format locale intl decimal thousands |
| The badge gives the state of a thing. The tag gives the group it belongs to. | [Badge and tag](docs/badge.md) | `badge` | status pill chip label |
| Recognize a person or a group at a glance, by an image or initials. | [Avatar](docs/avatar.md) | `avatar` | photo portrait profile picture initials persona |
| See what is planned in a week or a month, and open an event. | [Calendar](docs/agenda.md) | `week` | agenda schedule planner week view month view events timetable |
| Choose a conversation from who wrote, when, and the first words. | [Conversations](docs/convos.md) | `convos` | inbox message list mail chat list unread preview |
| Follow an exchange in order, and answer. | [Message thread](docs/thread.md) | `thread` | chat conversation comments replies messages composer discussion |
| Tell what happened to one thing, in order. | [Timeline](docs/timeline.md) | `timeline` |  |

### Charts

| Need | Component | Class | Other words |
|---|---|---|---|
| Gather the charts of a subject, from summary to detail, under the same dates. | [Dashboard](docs/board.md) | `board` | overview metrics statistics analytics monitoring group granularity grid |
| Show how a measure changes, spreads or compares over time. | [Chart](docs/chart.md) | `chart` | graph plot bars columns lines curves histogram distribution heatmap grid dataviz |
| Say where things stand in a few numbers, before any chart. | [Key figures](docs/figures.md) | `figures` | kpi statistic metric indicator stat trend sparkline |
| Say what weighs the most, in order. | [Ranking](docs/ranking.md) | `ranking` | top leaderboard horizontal bars podium |
| Show how a total is divided. | [Share of a total](docs/share.md) | `share` | pie donut ring part percentage breakdown distribution |
| Say whether a place is nearly full. | [Quota](docs/quota.md) | `quota` | gauge meter usage capacity limit budget |
| Show, day after day, what went down. | [Uptime](docs/uptime.md) | `uptime` | availability status page outage incident downtime |

### Feedback

| Need | Component | Class | Other words |
|---|---|---|---|
| Say what happened, or what is wrong, then what to do. | [Message](docs/message.md) | `message` | alert banner callout notice warning error |
| Confirm an action whose result no longer has a place on the screen, then go away. | [Notification](docs/notification.md) | `notifications` | toast snackbar flash alert popup bubble undo |
| Say in its place what a thing has become, and let one take it back. | [Outcome](docs/outcome.md) | `outcome` | undo inline confirmation feedback removed archived result |
| Ask for a decision or a short entry without leaving the page. | [Dialog](docs/dialog.md) | `dialog` | modal popup popin confirmation window lightbox |
| Say that something is under way, when nobody knows for how long. | [Spinner](docs/spinner.md) | `spinner` | loader loading waiting ring busy |
| Say how far a task has gone, when it is known. | [Progress](docs/progress.md) | `progress` | progress bar percentage gauge meter |
| Hold the place of what is about to arrive, so that the page stays still. | [Skeleton](docs/skeleton.md) | `skeleton` | placeholder loading ghost shimmer |
| Say why there is nothing to show, and offer a way out if there is one. | [Empty state](docs/empty.md) | `empty` | blank slate zero state no results no data |
| Try a whole screen inside a page, at several sizes, in both themes and in several colors. | [Screen preview](docs/preview.md) | `preview` | iframe responsive viewer playground device frame demo |
| Say what happened and what to do next, when the page cannot be shown. | [Error page](docs/error-page.md) | `error-page` | 404 403 500 503 not found access denied forbidden outage down maintenance unavailable |

### Text

| Need | Component | Class | Other words |
|---|---|---|---|
| Read a long page, see what it holds and go on to the next one. | [Reading page](docs/reading.md) | `reading` | table of contents toc on this page article documentation docs |
| Titles, body text, codes and keys, all from plain HTML elements. | [Text](docs/text.md) | `muted` | typography heading paragraph kbd rule |
| Read one story, from its title to the next one. | [Article](docs/story.md) | `story-head` | blog post news story footnotes author previous next |
| Show what is new in a publication, and lead to the rest. | [Front page](docs/front.md) | `front` | blog home news magazine headlines posts archive |
| Lay out a text from Markdown or an editor, with a single class. | [Long text](docs/prose.md) | `prose` | markdown article rich text typography |
| Show code and copy it at once, alone or under its result. | [Code snippet](docs/snippet.md) | `snippet` | code block pre example copy clipboard |
| Show codes to store in a safe place, and copy or download them at once. | [Codes to keep](docs/codes.md) | `codes` | backup recovery codes api key token secret |
| Show a link or an identifier that can be read again at any time, and copy it at once. | [Value to copy](docs/copy-value.md) | `copy-value` | copy link share url read-only readonly input clipboard invitation identifier webhook address |
| Do something in order, with what each step needs at hand. | [Instructions](docs/procedure.md) | `procedure` | numbered steps how-to tutorial setup guide |
| Hide secondary content under a title, alone or in a list. | [Disclosure](docs/disclosure.md) | `disclosure` | accordion details collapse expand fold show more FAQ |
| Offer another way to do the same thing. | ["Or" separator](docs/separator.md) | `separator` | divider line |

### Media

| Need | Component | Class | Other words |
|---|---|---|---|
| Show an image in a text or a page, with its caption, and open it in large. | [Image](docs/image.md) | `image` | figure picture photo screenshot lightbox zoom viewer |
| Look through several images, find them by name and open them in large. | [Gallery](docs/gallery.md) | `gallery` | album photos thumbnails lightbox slideshow carousel |
| Choose in a collection by seeing each thing before reading its name. | [Tiles](docs/tiles.md) | `tiles` | cards grid thumbnails preview catalog app launcher portal shortcuts |
| Leaf through whole screens, each one live and in the color of its logo. | [Reel](docs/reel.md) | `reel` | carousel slider horizontal scroll showcase gallery of pages strip |
| Slide a line between two views of the same screen: day and night, before and after. | [Comparison](docs/compare.md) | `compare` | before after slider split view image comparison diff |
| Listen to a recording without leaving the page. | [Audio](docs/audio.md) | `player` | player sound recording podcast voice message mp3 waveform |
| Watch a video in the page, with its captions. | [Video](docs/video.md) | `player` | player movie film screencast subtitles captions mp4 webm |

## Templates

Whole screens, one complete file each. Get the file itself, for the version in `VERSION`:

```sh
curl -sSf https://raw.githubusercontent.com/brumeforge/design-system/v$(cat static/brume/VERSION)/templates/records/index.html
```

| Need | About it | Files |
|---|---|---|
| Publish notes, and give people a reason to read one more. | [Blog](https://brumeforge.github.io/design-system/docs/templates/blog.md) | `blog/index.html`, `blog/article.html` |
| See the week, open an event, answer, change it. | [Calendar](https://brumeforge.github.io/design-system/docs/templates/calendar.md) | `calendar/index.html`, `calendar/month.html`, `calendar/event.html`, `calendar/edit.html` |
| The state of a service at a glance, then the detail of one of its parts. | [Dashboard](https://brumeforge.github.io/design-system/docs/templates/dashboard.md) | `dashboard/index.html`, `dashboard/service.html` |
| What people read when the page cannot be shown. | [Error pages](https://brumeforge.github.io/design-system/docs/templates/errors.md) | `errors/index.html`, `errors/404-visitor.html`, `errors/403.html`, `errors/500.html`, `errors/503.html`, `errors/offline.html` |
| From a new account to an application ready to use, in three steps. | [First steps](https://brumeforge.github.io/design-system/docs/templates/first-steps.md) | `first-steps/index.html`, `first-steps/team.html`, `first-steps/import.html`, `first-steps/import-check.html`, `first-steps/import-review.html`, `first-steps/ready.html`, `first-steps/skipped.html`, `first-steps/later.html` |
| Go through messages, read one, answer. | [Mail and chat](https://brumeforge.github.io/design-system/docs/templates/mail.md) | `mail/index.html`, `mail/message.html`, `mail/chats.html`, `mail/chat.html` |
| Find one thing among many, read it, change it. | [List and record](https://brumeforge.github.io/design-system/docs/templates/records.md) | `records/index.html`, `records/index-empty.html`, `records/record.html`, `records/edit-refused.html`, `records/new.html` |
| A profile, its security, what is sent and where, and the workspace itself. | [Settings](https://brumeforge.github.io/design-system/docs/templates/settings.md) | `settings/index.html`, `settings/index-saved.html`, `settings/security.html`, `settings/security-refused.html`, `settings/security-codes.html`, `settings/notifications.html`, `settings/notifications-saved.html`, `settings/space.html` |
| The first page people see, the second step, and what a refusal looks like. | [Sign-in](https://brumeforge.github.io/design-system/docs/templates/sign-in.md) | `sign-in/index.html`, `sign-in/index-refused.html`, `sign-in/code.html` |
| Present a product on one page, from what it does to its price. | [Product site](https://brumeforge.github.io/design-system/docs/templates/site.md) | `site/index.html` |

## More

[https://brumeforge.github.io/design-system/llms.txt](https://brumeforge.github.io/design-system/llms.txt) lists the pages of the site: theming, security policy, icons, templates.
