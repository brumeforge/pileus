"""Checks the HTML of an application against this version of Brume. Needs Python 3, nothing to install.

    python3 static/brume/check.py page.html folder/
    curl -sSf http://localhost:8000/ | python3 static/brume/check.py -
    python3 static/brume/check.py --templates templates/
"""
import argparse
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from functools import lru_cache
from html.parser import HTMLParser
from itertools import chain
from pathlib import Path

KIT = Path(__file__).resolve().parent

# One line, one check: a rule or a component, the elements that it is about, what they must respect. Several spaces
# separate the columns. A rule is quoted from its card, which says `check.py` in the column "Check".
#
#   needs X       the element holds X, or holds it directly with `> X`. In X, `&` is the element itself: `&[id]` says that
#                 it has an id, `.board > &` that it is in a board.
#   holds no X    the element does not hold X.
#   most N X      the element holds N of X at most, dialogs and panels aside.
#   least N X     the element holds N of X at least.
#   one of X Y    the element has one of these classes at most.
#   never reads   the whole text of the element is not this one, a regular expression.
#   never         the element does not exist.
CHECKS = r"""
ACT-01      .actions > .btn:not(.btn-primary) + .btn-primary:not(dialog *)  never
ACT-01      dialog .actions > .btn-primary + .btn:not(.btn-primary)  never
ACT-02      .actions > .btn[aria-disabled=true] + .btn  never
AUD-01      audio[autoplay]                             never
VID-01      video[autoplay]                             never
agenda      .week-day .event, .week-allday .event, .month .event  needs  a[href]
agenda      .week .event:not([data-start], .week-allday *, .week-allday-item)  never
agenda      .week .week-day                             needs  &[id][data-day]
agenda      .month-frame > .month                       needs  &table
agenda      .month .month-date                          needs  &a[href]
agenda      .week-day .event[data-start]                needs  &[data-end]
CAL-03      .week-day .event[data-state], .month .event[data-state]  needs  .event-state, .visually-hidden
audio       .player                                     needs  figcaption
audio       .player                                     needs  audio, video
audio       .player                                     needs  [data-player=play], [data-player=start]
audio       .player                                     needs  .player-error
audio       .player-bar, .player-error                  needs  &[hidden]
audio       .player audio, .player video                needs  &[controls]
video       .player video                               needs  &[width][height][poster]
video       .player video                               needs  &[playsinline]
avatar      .avatar                                     needs  &[aria-hidden=true], &[role=img][title]
avatar      .avatar                                     holds no  img:not([alt=""])
avatar      .avatar-group                               needs  &.avatar
AVA-02      .avatar                                     never reads  .{3,}
NAV-02      .back                                       never reads  (?i)back|retour
NAV-07      body                                        most 1  .back
back        .back                                       needs  svg.icon
ARI-01      .breadcrumb                                 least 2  a
ARI-03      .breadcrumb [aria-current]                  never
breadcrumb  .breadcrumb                                 needs  &[aria-label]
breadcrumb  .breadcrumb                                 needs  ol > li > a
badge       .badge                                      one of  badge-danger badge-warning badge-success badge-info
badge       .badge-danger, .badge-warning, .badge-success, .badge-info  needs  &.badge
badge       .badge.tag                                  never
ETA-04      .badge                                      never reads  [^ ]+( [^ ]+){3,}
ETA-06      a.badge, button.badge, a.tag, button.tag    never
board       .board-by                                   needs  &[role=radiogroup][aria-labelledby]
board       .board-main, .board-side, .board-wide       needs  .board > &
BTN-02      .btn                                        never reads  (?i)ok|yes|no|submit|oui|non|valider
BTN-09      .btn[data-busy$=…], .btn[data-busy$=...]    never
BTN-10      form[method=dialog] .btn[data-busy], form[target=_blank] .btn[data-busy]  never
btn         .btn                                        one of  btn-primary btn-quiet btn-danger btn-link
btn         .btn-primary, .btn-quiet, .btn-danger, .btn-link, .btn-icon  needs  &.btn
btn         .btn-icon                                   needs  svg.icon
btn         .btn-icon[title]                            never
btn         button.btn                                  needs  &[type]
btn         .btn[type=submit][aria-disabled=true]       never
GRA-02      .chart:not([data-chart=heat], [data-chart=histogram]) thead  most 6  th
chart       .chart[data-chart]                          needs  figcaption
chart       .chart[data-chart]                          needs  .chart-table table
chart       .chart[data-chart]                          needs  [data-chart-switch][hidden]
chart       .chart-table                                needs  &[role=region][tabindex="0"][aria-label]
chart       .chart[data-chart]:not([data-chart=bars], [data-chart=lines], [data-chart=histogram], [data-chart=heat])  never
chart       .chart-tall                                 needs  &.chart
check       .check                                      needs  input
check       fieldset.field                              needs  legend
CMP-01      .compare                                    needs  > input[type=range][aria-label]
compare     .compare                                    needs  > input[hidden]
compare     .compare                                    needs  > span[aria-hidden=true]
switch      .switch                                     needs  input[role=switch]
CHP-08      .input[maxlength]:not(.input-code)          never
CHP-14      .input-code[maxlength]                      never
code        .input-code                                 needs  &.input
code        .input-code                                 needs  &[inputmode=numeric]
code        .input-code                                 needs  &[autocomplete=one-time-code]
code        .input-code[type=number]                    never
codes       .codes                                      needs  li > code
codes       [data-copy]                                 needs  &[data-copied]
codes       [data-download]                             needs  &[data-filename]
copy-value  .copy-value                                 needs  > [data-copy][data-copied] > .icon
copy-value  .copy-value                                 needs  > [data-copy] + [role=status]
VAL-03      .copy-value                                 needs  > .input[readonly]
convos      .convos li > a                              needs  .convo-who
convos      .convos li > a                              needs  time
convos      .convos li > a                              needs  .convo-extract
date        .date                                       needs  input[type=date]
date        .date                                       needs  .date-words
date        .input[type=time]                           needs  &.input-time
date        .date [popover]                             needs  &[role=dialog]
FEN-05      dialog[closedby=any]:not(.search)           never
FEN-08      dialog dialog                               never
dialog      .dialog                                     needs  &[aria-labelledby], &[aria-label]
dialog      .dialog[open]                               never
dialog      .dialog:not(.search)                        needs  > form
dialog      .dialog:not(.search)                        needs  .actions
dialog      button[command]                             needs  &[commandfor]
dialog      button[command=close]                       needs  &[type=button]
DEP-01      .disclosure > summary                       never reads  (?i)learn more|click here|more|en savoir plus|cliquez ici
DEP-02      .disclosure:not([open]) [aria-invalid=true]  never
DEP-03      .disclosure:not([open]) input[required]:not([type=checkbox], [type=radio], [value]:not([value=""]), .disclosure form *)  never
DEP-04      .disclosure[name]                           never
DEP-05      .disclosure .disclosure                     never
disclosure  .disclosure                                 needs  > summary:first-child
disclosure  .disclosure > summary                       needs  svg.icon
disclosure  .disclosure > summary a, .disclosure > summary button  never
EMP-01      .empty > svg, .empty > img                  never
empty       .empty:not(.chart *)                        needs  h2, h3, h4
empty       .empty                                      needs  p
empty       .empty                                      most 1  .btn
ERR-01      .error-page h1                              never reads  (?i).*\b([45]\d\d|error|oops|erreur|oups)\b.*
error-page  .error-page                                 needs  .brand
error-page  .error-page                                 needs  h1
error-page  .error-page                                 needs  .actions
error-page  .error-page                                 needs  .error-drawing[aria-hidden=true]
error-page  .error-page .page-header                    never
errors      .errors                                     needs  &[role=group][aria-labelledby]
errors      .errors                                     needs  &[tabindex="-1"]
errors      .errors                                     needs  a
FAI-01      .facts dd:not([hx-get])                     never reads  [-–—]?
facts       .facts                                      needs  &dl
facts       .facts > div                                needs  dt
facts       .facts > div                                needs  dd
CHP-01      .field:not(fieldset)                        needs  label
field       .field > input:not([type=file], [type=checkbox], [type=radio], [type=range], [type=hidden]), .field > select, .field > textarea  needs  &.input
field       .field > .input[aria-invalid=true]          needs  &[aria-describedby]
CHI-01      .figures > *                                needs  small
figures     .figures > *                                needs  > span:first-child
figures     .figures > *                                needs  strong
FIC-01      .file-add                                   needs  .hint
file        .file-add                                   needs  > input[type=file]:first-child
file        .file-count                                 needs  &[role=status]
file        .file-small                                 needs  &.file
filters     .filters                                    needs  &form[role=search]
filters     .filters                                    needs  &[aria-label]
filters     .filter                                     needs  .filter-name
filters     .filter > .panel                            needs  &[role=dialog][aria-label]
filters     [data-filter-clear]                         needs  &[aria-label]
PIE-07      .page-footer nav                            most 4  > div
PIE-07      .page-footer nav > div                      most 5  li
footer      main .page-footer                           never
footer      .page-footer [hreflang]                     needs  &[lang]
CHP-27      .form                                       most 1  .btn-primary
form        form.form                                   needs  &[novalidate]
form        .fields-row                                 most 2  > .field
GAL-01      .gallery a                                  needs  span
UNE-04      .front img:not(.avatar *)                   needs  &[width][height]
gallery     .gallery                                    needs  &[data-viewer]
gallery     .gallery a                                  needs  &[data-file]
gallery     .gallery img                                needs  &[width][height]
image       .image img                                  needs  &[width][height]
image       .image img                                  needs  &[alt]
image       .image > a                                  needs  &[data-file]
image       .image-tall                                 needs  &.image
LIE-01      a                                           never reads  (?i)click here|here|learn more|read more|cliquez ici|ici|en savoir plus|lire la suite
link        a[target=_blank]                            needs  &[rel*=noopener]
link        a.link                                      needs  &[href]
MEN-01      .menu:not(.table-menu *)                    least 2  li
MEN-01      .menu:not(.menu-languages)                  most 7  li
MEN-02      .menu:not(.menu-languages) li > button, .menu:not(.menu-languages) li > a  needs  svg.icon
MEN-09      .menu-languages a                           needs  &[lang][hreflang]
MEN-09      .menu-languages button                      needs  &[lang]
menu        .menu                                       needs  &[id][popover]
menu        .menu:not(.menu-languages)                  needs  li:first-child > [autofocus]
menu        .menu-languages                             needs  &.menu
menu        .menu-languages                             needs  [aria-current][autofocus]
menu        .menu-languages                             most 1  [aria-current]
menu        .menu                                       most 1  [autofocus]
menu        .menu[role=menu], .menu [data-busy], .menu dialog  never
menu        .menu [aria-disabled=true]                  needs  small
MSG-05      .message                                    most 1  .btn, button
message     .message                                    needs  &.message-info, &.message-success, &.message-warning, &.message-danger
message     .message                                    one of  message-info message-success message-warning message-danger
message     .message                                    needs  > svg.icon:first-child
message     .message                                    needs  > svg + div
NAV-01      .page-top > .page-header .nav               most 5  li
NAV-01      .page-top > .page-header .nav p             never
NAV-01      .page-side .page-header .nav                most 8  li
NAV-01      .page-side .page-header .nav                most 3  p
NAV-03      .nav                                        most 1  [aria-current]
nav         .nav                                        needs  &[aria-label], &[aria-labelledby]
nav         .nav a                                      needs  svg.icon
NOT-01      .notification strong                         never reads  (?i)(archived|deleted|removed|saved|sent|done|success|signed out|supprimé|enregistré|envoyé|terminé|archivé)e?s?
NOT-04      .notification                               most 1  .btn:not([data-notification-close]), button:not([data-notification-close])
notification  .notification                             one of  notification-success notification-info notification-danger
notification  .notification                             needs  &.notification-success, &.notification-info, &.notification-danger
notification  .notification                             needs  > svg.icon:first-child
notification  .notification                             needs  > svg + div
notification  .notification                             needs  strong
notification  .notification                             needs  > [data-notification-close][aria-label]:last-child
notification  .notifications                            needs  &[aria-label]
notification  body                                      most 1  .notifications
number      data.number                                 needs  &[value]
PAG-03      body > :not(.skip-link, script, noscript, template, svg, dialog, [popover], [hidden]) ~ .page-header  never
PAG-04      button.account                              needs  &[popovertarget]
PAG-04      button.account                              needs  > .icon:last-child
PAG-05      .page-section                               needs  [aria-current]
OUT-01      .outcome strong                             never reads  (?i)(archived|deleted|removed|saved|sent|done|success|signed out|supprimé|enregistré|envoyé|terminé|archivé)e?s?
OUT-03      .outcome                                    most 1  .btn, button
outcome     .outcome                                    needs  &[tabindex="-1"]
outcome     .outcome                                    needs  > svg.icon:first-child
outcome     .outcome                                    needs  > svg + div
outcome     .outcome                                    needs  strong
outcome     .outcome-danger                             needs  &.outcome
page        body.page-top, body.page-side               needs  > .page-header
page        body.page-top, body.page-side               needs  > main[id]
page        .page-header                                needs  .brand[href]
page        .page-menu                                  needs  [popovertarget] ~ &
page        .page-header .nav                           needs  .page-menu[id][popover] &
page        body                                        most 1  main
TYP-04      body                                        most 1  h1
panes       .panes                                      needs  h1
panes       .panes                                      needs  .pane-list
panes       .panes                                      needs  .pane-read
panes       .pane-list, .pane-read                      needs  &.pane
panes       .pane-read .pane-body > .thread             needs  .pane-body[tabindex="0"][role=group] &
CHP-13      .password input[value]:not([value=""])      never
password    .password                                   needs  input[autocomplete]
password    .password                                   needs  [data-password-toggle]
PER-04      .period [popover]                           most 8  [data-from]
period      .period                                     needs  &[role=group][aria-label]
period      .period                                     needs  .period-value
period      .period [data-hours]                        needs  &[data-from][data-to]
OFF-01      .plans tbody td                             never reads  [-–—xX✓✔✗✘]?
plans       .plans                                      needs  caption
plans       .plans thead                                most 1  .plans-best
PRV-04      .preview > iframe                           needs  &[title]
MAR-02      .procedure                                  most 5  > li
procedure   .procedure                                  needs  &ol
progress    .progress                                   needs  p
progress    .progress                                   needs  label
progress    .progress                                   needs  progress[id][value][max]
PRO-02      .prose .btn, .prose .field, .prose .badge, .prose .message  never
PRO-04      .prose img                                  needs  &[alt][width][height]
prose       .prose-small, .prose-reading                needs  &.prose
reel        .reel                                       needs  &[tabindex="0"][aria-label]
reel        .reel > li                                  needs  > a
QUO-01      .quota                                      needs  p strong
quota       .quota                                      needs  label
quota       .quota                                      needs  meter[min][max][value][low][high][optimum]
CLA-02      .ranking                                    most 8  tbody tr
ranking     .ranking                                    needs  caption
ranking     .ranking tbody tr                           needs  th[scope=row]
ranking     .ranking tbody tr                           needs  data.number, [data-value]
reading     .reading                                    needs  article
LIS-01      .rows > li                                  most 2  .btn
LIS-05      .rows                                       needs  li
rows        .rows > li                                  needs  strong
search      body                                        most 1  .dialog.search
search      .dialog.search                              needs  [role=combobox]
search      .dialog.search                              needs  [role=listbox]
search      .dialog.search                              needs  .search-none
search      .dialog.search [role=combobox][name]        never
search      .dialog.search [role=option]                needs  svg.icon
SEG-01      .segmented                                  least 2  input
SEG-01      .segmented                                  most 4  input
SEG-02      .segmented:not([data-theme-switch], [data-theme-switch] *, [data-accent-switch] *)  needs  input[checked]
segmented   fieldset.segmented                          needs  > legend:first-child
SEP-03      body                                        most 1  p.separator
setup       .setup                                      needs  .page-art
sign-in     .sign-in                                    needs  .brand
sign-in     .sign-in                                    needs  .page-art[aria-hidden=true]
REP-01      .share                                      most 5  tbody tr
share       .share                                      needs  caption
share       .share tbody tr                             needs  &[data-series]
share       .share tbody tr                             needs  data.number, [data-value]
SIT-03      .site                                       most 2  .band-accent
site        .band                                       needs  &[aria-labelledby], &[aria-label]
site        .hero, .band-accent, .band-lift             needs  &.band
site        .page-wide                                  needs  &.site
site        .frame > iframe, .compare > iframe, .reel iframe  needs  &[title][inert]
site        iframe[data-accent]                         needs  &[data-logo]
skeleton    .skeleton                                   needs  &[aria-hidden=true]
skeleton    .skeleton                                   holds no  a[href]:not([tabindex="-1"]), button:not([disabled], [tabindex="-1"]), input:not([type=hidden], [disabled], [tabindex="-1"])
SKY-01      .site                                       most 2  .sky
SKY-01      .sky ~ .band-accent, .band-accent ~ .sky     never
sky         .sky                                        needs  &[aria-labelledby], &[aria-label]
sky         .sky:not(.sky-end)                          needs  .sky-lift
sky         .sky-clouds                                 needs  &[data-accent-switch][hidden]
sky         .sky-clouds input                           needs  &[data-logo]
EXT-03      .snippet pre                                never reads  (?s)\$ .*
snippet     .snippet                                    needs  pre[id][tabindex="0"] > code
snippet     .snippet                                    needs  [data-copy][data-copied]
snippet     .snippet                                    needs  [role=status]
ATT-04      .spinner                                    never reads  (?i)please wait.*|veuillez patienter.*|.*(…|\.\.\.)
spinner     .spinner                                    needs  &[role=status], [role=status] &
COL-03      .split .split:not(.split-end)               never
split       .split-rail, .split-follow, .split-aside, .split-end  needs  &.split
ETP-02      .steps                                      least 3  li
ETP-02      .steps                                      most 5  li
ETP-03      .steps                                      most 1  [aria-current]
ETP-04      .steps                                      holds no  [aria-current] ~ li a
steps       .steps                                      needs  &[aria-labelledby]
steps       .steps                                      needs  ol
steps       .steps                                      needs  li[aria-current=step]
story       .story-head                                 needs  h1
suggest     select[data-suggest]                        needs  &.input[id]
TAB-03      .table thead .table-select                      needs  [data-select-all]
TAB-09      .table:not(.skeleton) tbody td:not([hx-get])  never reads  [-–—]?
TAB-10      .table thead tr                             most 5  th:not(.table-select, .table-menu)
TAB-11      .table-bar .actions                         most 2  .btn
TAB-12      .pages                                      most 9  > *
TAB-22      .table details[name]                        never
TAB-25      .table-levels tbody tr                      needs  input[type=radio][checked]
table       .table:not(.skeleton)                       needs  caption
table       .table th                                   needs  &[scope]
table       .table thead                                most 1  [aria-sort]
table       .table-plain                                needs  &.table
table       .table-plain .table-select                  never
table       .table-levels                               needs  &.table.table-plain
table       .table-levels tbody td                      needs  > label.check > input[type=radio][name] + span
table       .table th > details                         needs  th[aria-label] > &
table       .pages                                      most 1  [aria-current]
THM-01      [data-theme-switch]                         least 3  input
theme       [data-theme-switch]                         needs  &[hidden]
theme       [data-theme-switch]                         needs  legend
thread      .thread                                     needs  &ol
thread      .composer                                   needs  label
thread      .composer                                   needs  textarea
VIG-03      .tiles-view:not([inert])                    holds no  a[href]:not([tabindex="-1"]), button:not([disabled], [tabindex="-1"]), input:not([type=hidden], [disabled], [tabindex="-1"])
tiles       .tiles > li                                 most 1  > div:not(.tiles-view) a
tiles       .tiles-view                                 needs  &[aria-hidden=true]
tiles       .tiles-launch                               needs  &.tiles
tiles       .tiles-launch > li                          needs  > .avatar-group
TIM-05      .timeline li                                most 1  .badge
TIM-08      .timeline time                              never reads  (?i).*\bago|il y a .*
TIM-09      .timeline                                   most 20  li
timeline    .timeline                                   needs  ol
timeline    .timeline li                                needs  > time[datetime]:first-child
timeline    .timeline li                                needs  strong
tooltip     .tooltip                                    never
uptime      .uptime                                     needs  &[aria-label]
uptime      .uptime                                     needs  &[data-from][data-to][data-fine]
uptime      .uptime > li                                needs  strong
uptime      .uptime ol > li                             needs  &[data-state]
"""
# What holds the id of other elements, in the first attribute. An application can have its own `data-views`.
LINKS = (
    "[aria-controls] [aria-describedby] [aria-labelledby] [commandfor] [for] [form] [list] [popovertarget]"
    " [data-copy][data-copied] [data-download][data-filename] .filters[data-filters] .gallery[data-viewer] .image[data-viewer] .segmented[data-views]"
).split()
# An end tag that HTML lets one leave out: what a new element closes, and where to stop looking for it.
ROW = "tr td th"
BLOCKS = "article aside blockquote details dialog div dl fieldset figure footer form h1 h2 h3 h4 h5 h6 header hr main nav ol p pre section table ul"
IMPLIED = {
    "li": ("li", "ul ol menu"),
    **dict.fromkeys(("dt", "dd"), ("dt dd", "dl")),
    **dict.fromkeys(("td", "th"), ("td th", "tr table")),
    "tr": (ROW, "table"),
    **dict.fromkeys(("thead", "tbody", "tfoot"), (f"thead tbody tfoot {ROW}", "table")),
    "option": ("option", "select datalist"),
    **dict.fromkeys(BLOCKS.split(), ("p", "button")),
}


def read_classes():
    """The classes that the CSS draws, then all those of Brume."""
    css = re.sub(r"/\*.*?\*/", "", (KIT / "brume.css").read_text("utf-8"), flags=re.S)
    drawn = set(re.findall(r"\.([a-z]\w*(?:-\w+)*)", css))
    # A few classes only serve the scripts. There, a word after a dot is a class for sure only with its hyphen.
    scripts = "".join((KIT / name).read_text("utf-8") for name in ("brume.js", "charts.js"))
    return drawn, drawn | set(re.findall(r"\.([a-z]\w*(?:-\w+)+)", scripts))


DRAWN, CLASSES = read_classes()
# The components that have variants are the first words that several classes share: `btn` and `btn-primary`,
# `page-top` and `page-side`.
FAMILIES = {word for word, count in Counter(name.split("-")[0] for name in DRAWN).items() if count > 1}
ACCENTS = set(re.findall(r'\[data-accent="?(\w+)', (KIT / "brume.css").read_text("utf-8")))
PICTURES = {name: set(re.findall(r'<symbol[^>]* id="([^"]+)', (KIT / name).read_text("utf-8"))) for name in ("icons.svg", "drawings.svg")}

# The sentences of the rules, from the cards that come with this version.
RULES = {
    rule: re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", sentence)
    for card in (KIT / "docs").glob("*.md")
    for rule, sentence in re.findall(r"^\| \*\*([A-Z]{3}-\d+)\*\* \| (.*?) \|", card.read_text("utf-8"), flags=re.M)
}

# These elements hold nothing, and have no end tag.
VOID = set("area base br col embed hr img input link meta param source track wbr".split())
# Without a text, these say nothing.
EMPTY = set("b code em img small span strong svg use".split())
CONTROLS = {"button", "input", "select", "summary", "textarea"}


class Element:
    def __init__(self, tag, attrs, line, parent, ignored=frozenset()):
        self.tag, self.attrs, self.line, self.parent, self.ignored = tag, attrs, line, parent, ignored
        self.classes = (attrs.get("class") or "").split()
        self.children = []
        # Alpine writes the text and the attributes of `x-text` and `:href` later. An SVG has `xlink:href`.
        self.texts = ["\0"] if "x-text" in attrs else []
        self.later = {name.split(":")[-1]: value or "" for name, value in attrs.items() if ":" in name}

    def value(self, name):
        return (self.attrs[name] or "") if name in self.attrs else self.later.get(name)

    def text(self):
        """What shows. A no-break space holds two parts of the same word."""
        return re.sub(r"[ \t\r\n\f]+", " ", unicodedata.normalize("NFC", "".join(self.texts))).strip()

    def name(self):
        """What a screen reader says, hidden texts included."""
        hidden = (e.text() for e in self.inside() if "visually-hidden" in e.classes)
        return self.value("aria-label") or " ".join(filter(None, [self.text(), *hidden]))

    def around(self):
        """The element, then all those that hold it."""
        element = self
        while element:
            yield element
            element = element.parent

    def inside(self):
        left = self.children[::-1]
        while left:
            element = left.pop()
            yield element
            left += element.children[::-1]

    def before(self):
        """The elements beside this one, from the nearest."""
        siblings = self.parent.children if self.parent else [self]
        return siblings[: siblings.index(self)][::-1]

    def is_unseen(self):
        """A text here does not show on the screen."""
        return self.tag == "svg" or "hidden" in self.attrs or "visually-hidden" in self.classes or self.is_silent()

    def is_silent(self):
        return self.attrs.get("aria-hidden") == "true"

    def is_in_silence(self):
        return any(e.is_silent() for e in self.around())

    def is_in_picture(self):
        """What an element hidden from screen readers holds is a picture of a component: a preview, a miniature."""
        return self.parent is not None and self.parent.is_in_silence()

    def is_apart(self, inside=None, silence=True):
        """Not on the screen when the page opens, or over it: a dialog, a panel, another view. Seen from `inside`, if given.
        With `silence`, a picture of a component too: its links still stop the keyboard."""
        for element in self.around():
            if element is inside:
                return False
            if "hidden" in element.attrs or (silence and element.is_silent()):
                return True
            if element is not self and (element.tag in ("dialog", "template", "noscript") or "popover" in element.attrs):
                return True
        return False

    def is_stop(self):
        """The keyboard stops here."""
        skipped = self.attrs.get("type") == "hidden" or self.attrs.get("tabindex") == "-1" or "disabled" in self.attrs
        is_control = self.tag in CONTROLS or (self.tag == "a" and self.value("href") is not None)
        return is_control and not skipped and not self.is_apart(silence=False)


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.elements = []
        self.current = None
        self.ignored = frozenset()
        self.unexplained = []
        self.feed(html)
        self.close()
        self.body = next((e for e in self.elements if e.tag == "body"), None)

    def handle_starttag(self, tag, attrs):
        closed, limits = (tags.split() for tags in IMPLIED.get(tag, ("", "")))
        for element in self.current.around() if closed and self.current else ():
            if element.tag in limits or element.tag == "template":
                break
            if element.tag in closed:
                self.current = element.parent
        element = Element(tag, dict(reversed(attrs)), self.getpos()[0], self.current, self.ignored)
        self.ignored = frozenset()
        self.elements.append(element)
        if self.current:
            self.current.children.append(element)
        if tag == "img" and not element.is_unseen():
            self.handle_data(element.attrs.get("alt") or "")
        if tag not in VOID:
            self.current = element

    def handle_endtag(self, tag):
        self.ignored = frozenset()
        # Some end tags are optional, and others are one too many.
        opened = next((e for e in self.current.around() if e.tag == tag), None) if self.current else None
        if opened:
            self.current = opened.parent

    def handle_data(self, data):
        if self.current:
            for element in self.current.around():
                element.texts.append(data)
                if element.is_unseen():
                    break

    def handle_comment(self, data):
        """`<!-- brume-ignore BTN-01, nav: the reason -->` is about the next element and what it holds."""
        ignore = re.fullmatch(r"\s*brume-ignore\b([^:]*):?(.*)", data, flags=re.S)
        if ignore:
            codes = frozenset(ignore[1].replace(",", " ").split())
            self.ignored |= codes
            if not codes or not ignore[2].strip():
                self.unexplained.append(self.getpos()[0])


# The part of CSS selectors that the checks use. `&` is the element that is checked.
PIECE = re.compile(
    r"\s*(?P<link>[>+~])\s*|(?P<space>\s+)|\.(?P<cls>[\w-]+)|\[(?P<attr>[\w-]+)(?:(?P<how>[*$]?)=\"?(?P<value>[^\]\"]*)\"?)?\]"
    r"|:(?P<place>first|last)-child|:not\((?P<no>(?:[^()]|\([^()]*\))*)\)|(?P<me>&)|\*|(?P<tag>\w+)"
)


def split_choices(selector):
    """At the commas, except those between parentheses."""
    return re.split(r",\s*(?![^()]*(?:\([^()]*\)[^()]*)*\))", selector)


@lru_cache(maxsize=None)
def read_selector(selector):
    """Each choice of `a, b` is a list of steps, from the last one: what links it to the one before, and its pieces."""
    choices = []
    for choice in split_choices(selector):
        steps, pieces = [], []
        for piece in PIECE.finditer(choice):
            if piece["link"] or piece["space"]:
                steps.append((piece["link"] or " ", pieces))
                pieces = []
            else:
                pieces.append(piece)
        choices.append([(None, pieces), *reversed(steps)])
    return choices


# Alpine writes an attribute such as `:aria-current` later: `later` says whether to count on it. A problem must be sure, so
# what is wrong does not count on it, and what is needed does.
def fits_piece(element, piece, me, later):
    if piece["cls"]:
        return piece["cls"] in element.classes
    if piece["tag"]:
        return element.tag == piece["tag"]
    if piece["attr"]:
        if piece["attr"] not in element.attrs:
            return later and piece["attr"] in element.later
        value = element.attrs[piece["attr"]] or ""
        if piece["value"] is None:
            return True
        if piece["how"]:
            return value.endswith(piece["value"]) if piece["how"] == "$" else piece["value"] in value
        return value == piece["value"]
    if piece["place"] == "first":
        return not element.parent or element.parent.children[0] is element
    if piece["place"] == "last":
        return not element.parent or element.parent.children[-1] is element
    if piece["no"]:
        return not matches(element, piece["no"], me, not later)
    return element is me if piece["me"] else True


def fits(element, steps, me, later):
    (_, pieces), *left = steps
    if not all(fits_piece(element, piece, me, later) for piece in pieces):
        return False
    if not left:
        return True
    link = left[0][0]
    if link in "+~":
        near = element.before()[:1] if link == "+" else element.before()
    else:
        near = [element.parent] if link == ">" else element.parent.around() if element.parent else []
    return any(e and fits(e, left, me, later) for e in near)


def matches(element, selector, me=None, later=False):
    return any(fits(element, steps, me, later) for steps in read_selector(selector))


def find(selector, me, later=False):
    """What the element holds, or itself when the selector says `&`."""
    choices = split_choices(selector)
    full = ", ".join(choice if "&" in choice else f"&{choice}" if choice.startswith(">") else f"& {choice}" for choice in choices)
    return [e for e in (me, *me.inside()) if matches(e, full, me, later)]


ROWS = [re.split(r"\s{2,}", line) for line in CHECKS.split("\n") if line]


def broken_checks(page):
    # Most checks are about a component that the page does not have.
    by_name = defaultdict(list)
    for element in page.elements:
        for name in (element.tag, *element.classes, *element.attrs):
            by_name[name].append(element)
    for code, selector, how, *what in ROWS:
        names = [next((p[key] for p in steps[0][1] for key in ("cls", "tag", "attr") if p[key]), None) for steps in read_selector(selector)]
        candidates = page.elements if None in names else dict.fromkeys(e for name in names for e in by_name[name])
        for element in candidates:
            if matches(element, selector) and not element.is_in_picture():
                yield from ((e, code, RULES.get(code) or message) for e, message in broken(element, selector, how, "".join(what)))


def broken(element, selector, how, what):
    if how == "never":
        yield element, f"`{selector}` is not allowed"
    elif how == "needs" and not find(what, element, later=True):
        # `&[id]` is about the element, `.board > &` about where it is, and the rest about what it holds.
        itself = all(choice.startswith("&") for choice in split_choices(what))
        yield element, f"`{selector}` " + (f"must be `{what.replace('&', '')}`" if itself else f"must match `{what}`" if "&" in what else f"needs `{what}`")
    elif how == "holds no":
        yield from ((e, f"`{selector}` cannot hold `{what}`") for e in find(what, element))
    elif how == "one of":
        both = [name for name in what.split() if name in element.classes]
        if len(both) > 1:
            yield element, f"`{'` and `'.join(both)}` do not go together"
    elif how == "never reads" and re.fullmatch(what, element.text()) and re.fullmatch(what, element.name()):
        # Without a text, a field, a gauge or what a script draws can be the value.
        if element.text() or not any(e.tag not in EMPTY or any(a.startswith(("data-", "hx-")) for a in e.attrs) for e in element.inside()):
            yield element, f"`{selector}` cannot read \"{element.text()}\""
    elif how.startswith(("most", "least")):
        verb, limit = how.split()
        # In a list inside a list, each one counts its own.
        found = [e for e in find(what, element, later=verb == "least") if next(a for a in e.around() if matches(a, selector)) is element]
        if verb == "most":
            found = [e for e in found if not e.is_apart(element)]
            if len(found) > int(limit):
                yield found[int(limit)], f"`{selector}` holds {limit} `{what}` at most"
        elif len(found) < int(limit):
            yield element, f"`{selector}` holds {limit} `{what}` at least"


def broken_rules(page):
    """The rules that no line of CHECKS can write."""
    primary = [e for e in page.elements if "btn-primary" in e.classes and not e.is_apart()]
    for element in primary[1:]:
        yield element, "BTN-01"

    for element in page.elements:
        if element.is_in_silence():
            continue
        is_button = element.tag == "button" or "btn" in element.classes
        if is_button and element.tag != "input" and not any((element.text(), element.value("aria-label"), element.value("aria-labelledby"))):
            yield element, "BTN-06"
        # brume.js gives its address to the link that downloads an enlarged image.
        if element.tag == "a" and "href" not in element.later and element.attrs.get("href", "#") == "#" and "data-viewer-file" not in element.attrs:
            yield element, "BTN-07" if is_button else "LIE-05"

    for table in page.elements:
        if {"rows", "table"} & set(table.classes) and not table.is_in_silence():
            names = set()
            for button in (e for e in table.inside() if e.tag == "button" and "btn" in e.classes and not e.is_apart(table)):
                name = button.name()
                if name in names:
                    yield button, "LIS-03" if "rows" in table.classes else "INF-03"
                names.add(name)

    trails = [next((e for e in page.elements if name in e.classes and not e.is_apart()), None) for name in ("back", "breadcrumb")]
    if page.body and all(trails):
        yield trails[1], "ARI-06"

    level = 0
    for element in page.elements if page.body else ():
        if re.fullmatch("h[1-6]", element.tag) and not element.is_apart():
            if level and int(element.tag[1]) > level + 1:
                yield element, "TYP-04"
            level = int(element.tag[1])

    if page.body and {"page-top", "page-side"} & set(page.body.classes):
        first = next((e for e in page.elements if e.is_stop()), page.body)
        content = next((e.attrs.get("id") for e in page.elements if e.tag == "main"), None)
        if "skip-link" not in first.classes or first.attrs.get("href") != f"#{content}":
            yield first, "PAG-02"


def unknown_names(page):
    """What does not exist in this version of Brume. A `*` is what a template completes."""
    for element in page.elements:
        for name in element.classes:
            if name not in CLASSES and "-" in name and "*" not in name and name.split("-")[0] in FAMILIES:
                yield element, "class", f'unknown class "{name}"'
        picture = re.fullmatch(r".*brume/((?:icons|drawings)\.svg)#([^*\s]+)", element.attrs.get("href") or element.attrs.get("xlink:href") or "") if element.tag == "use" else None
        if picture and picture[2] not in PICTURES[picture[1]]:
            yield element, "icon", f'"{picture[2]}" is not in {picture[1]}'
        for accent in (element.attrs.get("data-accent") or "").split():
            if "*" not in accent and accent not in ACCENTS:
                yield element, "accent", f'unknown main color "{accent}"'


def broken_links(page):
    """In a whole page only: the rest of a fragment is elsewhere."""
    named = [e for e in page.elements if e.attrs.get("id")]
    first = {}
    for element in named:
        # Only one of several `<template>` is in the page at a time.
        if not any(e.tag == "template" for e in element.around()):
            name = element.attrs["id"]
            if first.setdefault(name, element) is not element:
                yield element, "id", f'the id "{name}" is already used on line {first[name].line}'
    ids = {e.attrs["id"] for e in named}
    for selector in LINKS:
        attribute = re.search(r"\[([\w-]+)", selector)[1]
        for element in page.elements:
            for name in (element.attrs.get(attribute) or "").split() if attribute in element.attrs and matches(element, selector) else ():
                if name not in ids and not element.is_in_picture():
                    yield element, "id", f'{attribute}: no element has the id "{name}"'


# What a template writes, then what it only runs: Django, Jinja, Twig, ERB, PHP, Blade…
OUTPUT = r"\{\{.*?\}\}|\{!!.*?!!\}|<%=.*?%>|<\?=.*?\?>|[$#]\{.*?\}"
STATEMENT = r"\{% *comment\b.*?\{% *endcomment *%\}|\{%.*?%\}|\{#.*?#\}|<%.*?%>|<\?.*?(?:\?>|\Z)"


def without_tags(template):
    """The HTML around the tags, on the same lines. A `*` marks a class that a tag completes, as in `btn-{{ kind }}`."""

    def blank(tag):
        picture = re.search(r"brume/(icons|drawings)\.svg", tag[0])
        if picture:
            return picture[0] + "\n" * tag[0].count("\n")
        completes = tag["output"] or template[: tag.start()].endswith("-")
        return ("*" if completes else " ") + "\n" * tag[0].count("\n")

    return re.sub(f"(?P<output>{OUTPUT})|{STATEMENT}", blank, template, flags=re.S)


def template_problems(html):
    return report(page := Page(without_tags(html)), unknown_names(page))


def problems(html):
    page = Page(html)
    rules = ((element, rule, RULES[rule]) for element, rule in broken_rules(page))
    return report(page, unknown_names(page), rules, broken_checks(page), broken_links(page) if page.body else ())


def report(page, *found):
    lines = {(line, "brume-ignore", "write what to ignore, then the reason after a colon") for line in page.unexplained}
    for element, code, message in chain(*found):
        if not any(code in e.ignored for e in element.around()):
            lines.add((element.line, code, message))
    return sorted(lines)


def read_pages(paths, patterns, fail):
    for path in paths:
        if path == "-":
            content = sys.stdin.buffer.read()
            if not content.strip():
                fail("nothing on the standard input")
            yield "stdin", content
            continue
        files = [Path(path)]
        if Path(path).is_dir():
            files = sorted({file for pattern in patterns for file in Path(path).rglob(pattern) if file.is_file()})
        if not files:
            fail(f"no HTML file in {path}")
        for file in files:
            try:
                yield file, file.read_bytes()
            except OSError as error:
                fail(f"cannot read {file}: {error.strerror}")


def main():
    parser = argparse.ArgumentParser(description="Checks the HTML of an application against this version of Brume.")
    parser.add_argument("paths", nargs="+", metavar="path", help="an HTML file, a folder, or - for the standard input")
    parser.add_argument("--templates", action="store_true", help="read templates, and check only the names written in full")
    options = parser.parse_args()
    patterns, check = (["*.html"], problems)
    if options.templates:
        patterns, check = (["*.html", "*.html.*", "*.php"], template_problems)
    files = found = 0
    for name, content in read_pages(options.paths, patterns, parser.error):
        files += 1
        for line, code, message in check(content.decode("utf-8", "replace")):
            found += 1
            print(f"{name}:{line}  {code}  {message}")
    print(f"Files: {files}, problems: {found}", file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
