// Brume. Load it in <head> without `defer`: a forced theme must apply before the first paint.
(() => {
  const KEY = "brume-theme";
  const SWITCH = "[data-theme-switch]";
  const root = document.documentElement;
  // Shown in a preview, or as a live screen: the page around it gives the theme, and nothing chosen here is kept.
  const frame = window.frameElement;
  const around = frame?.matches(".preview > iframe, [inert]") ? parent.document.documentElement : null;

  // Reading or writing localStorage throws when the browser blocks site data: the choice then lasts for the page only.
  function stored() {
    // A frame may ask for one theme: the same screen by day and by night.
    if (frame?.dataset.theme) return frame.dataset.theme;
    if (around) return around.dataset.theme ?? null;
    try {
      return localStorage.getItem(KEY);
    } catch {
      return null;
    }
  }

  function store(theme) {
    if (around) return;
    try {
      if (theme === "auto") localStorage.removeItem(KEY);
      else localStorage.setItem(KEY, theme);
    } catch {}
  }

  function apply(theme) {
    if (theme === "auto") delete root.dataset.theme;
    else root.dataset.theme = theme;
  }

  // Several switches may share a page, and htmx may bring one later.
  function show() {
    const theme = root.dataset.theme ?? "auto";
    for (const control of document.querySelectorAll(SWITCH)) {
      for (const radio of control.querySelectorAll("input")) radio.checked = radio.value === theme;
      control.hidden = false;
    }
  }

  // Another version or another script may have stored something else under this key.
  const known = (theme) => ["light", "dark"].includes(theme);
  let last = stored();
  if (known(last)) apply(last);

  function choose(theme) {
    apply(theme);
    store(theme);
    last = stored();
    show();
  }

  // Only a new stored value counts: without storage, the choice made on this page stays.
  function follow() {
    const theme = stored();
    if (theme !== last) apply(known(theme) ? theme : "auto");
    last = theme;
    show();
  }

  // Capture: an app that listens to the switch must find the new theme already applied.
  document.addEventListener("change", ({ target }) => target.closest(SWITCH) && choose(target.value), true);
  document.addEventListener("click", ({ target }) => {
    const button = target.closest?.("[data-set-theme]");
    if (button) choose(button.dataset.setTheme);
  });
  document.addEventListener("DOMContentLoaded", show);
  document.addEventListener("htmx:after:swap", show);
  // After a return with the Back button, a page kept in memory missed the choices made since,
  // and Chrome ticks the option of the last visit again.
  addEventListener("pageshow", follow);
  // A live screen follows the theme of the page around. A preview is dressed by that page, and only its switches have to
  // agree. Elsewhere, another tab made the choice.
  if (frame?.inert) new MutationObserver(follow).observe(around, { attributeFilter: ["data-theme"] });
  else if (around) new MutationObserver(show).observe(root, { attributeFilter: ["data-theme"] });
  else addEventListener("storage", follow);

  // Inside the menu of a phone, itself a popover, the browser forgets the focus when the panel closes.
  document.addEventListener(
    "beforetoggle",
    ({ target, newState }) => {
      if (newState === "closed" && target.matches(":is(.theme, .page-menu) > :focus-within")) target.previousElementSibling.focus();
    },
    true,
  );

  // Out of its panel with Tab, the focus would go behind it.
  document.addEventListener("focusin", ({ target }) => {
    const panel = document.querySelector(".theme > :popover-open");
    if (panel && !panel.parentElement.contains(target)) panel.hidePopover();
  });
})();

// Waiting buttons: `data-busy` is the label to show when the answer takes more than a second.
(() => {
  const waits = new WeakMap();

  // The label follows the icon; a button that shows an icon only is named by `aria-label`.
  function relabel(button, from, to) {
    if (button.ariaLabel === from) button.ariaLabel = to;
    else if (button.lastChild?.data === from) button.lastChild.data = to;
  }

  function start(button) {
    if (!button?.matches("[data-busy]") || waits.has(button)) return;
    const label = button.ariaLabel ?? button.lastChild.data;
    const timer = setTimeout(() => {
      button.setAttribute("aria-busy", "true");
      relabel(button, label, button.dataset.busy);
    }, 1000);
    waits.set(button, { label, timer });
  }

  function stop(button) {
    const wait = waits.get(button);
    if (!wait) return;
    clearTimeout(wait.timer);
    waits.delete(button);
    button.removeAttribute("aria-busy");
    relabel(button, button.dataset.busy, wait.label);
  }

  // Capture: before htmx, which would queue the second click and send it afterwards.
  document.addEventListener(
    "click",
    (event) => {
      // A player that waits for the network can still be paused.
      const button = event.target.closest?.(".btn:not([data-player])");
      if (!button) return;
      if (!waits.has(button) && !button.matches('[aria-busy="true"], [aria-disabled="true"]')) return;
      event.preventDefault();
      event.stopImmediatePropagation();
    },
    true,
  );

  // An app or htmx that takes over the form prevents its submission. On `window`, to come after their listeners.
  addEventListener("submit", (event) => {
    if (!event.defaultPrevented) start(event.submitter);
  });

  const htmxButton = ({ ctx }) => ctx.request.submitter ?? ctx.sourceElement;
  document.addEventListener("htmx:before:request", ({ detail }) => start(htmxButton(detail)));
  document.addEventListener("htmx:finally:request", ({ detail }) => {
    const { redirect, refresh } = detail.ctx.hx ?? {};
    // The page is about to leave: the button waits until then.
    if (!redirect && !refresh) stop(htmxButton(detail));
  });

  // The browser may keep the page as it is and show it again with the Back button.
  addEventListener("pagehide", () => document.querySelectorAll("[data-busy]").forEach(stop));
})();

// Lists that htmx fills. `data-busy`, on what counts them, is the sentence to show when the answer takes more than a
// second; `data-failed` marks what to show instead of the list when none comes.
(() => {
  const waits = new Map();

  document.addEventListener("htmx:before:request", ({ detail: { ctx } }) => {
    const count = ctx.target?.querySelector("[data-busy]:not(.btn)");
    if (!count) return;
    // `hx-sync="this:replace"`: the new request takes over the wait of the one it cancels.
    const running = waits.get(count);
    if (running) {
      running.ctx = ctx;
      return;
    }

    const { role } = count;
    // A second ahead of its new text: a zone that appears together with its text is often not announced.
    count.role = "status";
    const spinner = document.createElement("span");
    spinner.className = "spinner";
    spinner.textContent = count.dataset.busy;
    const wait = { ctx, role, spinner };
    wait.timer = setTimeout(() => {
      wait.content = [...count.childNodes];
      count.replaceChildren(spinner);
    }, 1000);
    waits.set(count, wait);
  });

  document.addEventListener("htmx:finally:request", ({ detail }) => {
    for (const [count, { ctx, role, spinner, timer, content }] of waits) {
      if (ctx !== detail.ctx) continue;
      clearTimeout(timer);
      waits.delete(count);
      // Without a zone again: the count that comes back is not news.
      count.role = role;
      // A morph may have made the new count out of the element of the sentence, less its class.
      if (count.contains(spinner) && spinner.className) count.replaceChildren(...content);
    }
  });

  function fail(target) {
    // A child only: the failure of a whole page is not that of one of its lists.
    const failed = target?.querySelector(":scope > [data-failed]");
    if (!failed) return false;
    const focused = target.contains(document.activeElement);
    failed.hidden = false;
    target.replaceChildren(failed);
    if (focused) failed.querySelector("a, button").focus();
    return true;
  }

  // The network failed, or the server took too long.
  document.addEventListener("htmx:error", ({ detail }) => fail(detail.ctx?.target));
  // The page of a server that crashed must not land in the list.
  document.addEventListener("htmx:response:error", ({ detail: { ctx } }) => {
    if (ctx.response.status >= 500 && !ctx.hx.retarget && fail(ctx.target)) ctx.swap = "none";
  });
})();

// Tables: the box of the header chooses the rows of the page, and the bar counts them.
(() => {
  const SELECTABLE = ".table:has([data-select-all])";
  const ROWS = "tbody .table-select :enabled";

  function count(table) {
    const rows = [...table.querySelectorAll(ROWS)];
    const chosen = rows.filter((box) => box.checked).length;
    const all = table.querySelector("[data-select-all]");
    all.checked = chosen > 0 && chosen === rows.length;
    all.indeterminate = chosen > 0 && chosen < rows.length;

    const status = table.querySelector("[data-other]");
    if (status.querySelector(".spinner")) return;
    status.dataset.rest ??= status.textContent;
    const { rest, one, other } = status.dataset;
    const text = chosen === 0 ? rest : (chosen === 1 ? one : other).replace("{n}", chosen);
    // Writing the same text again would announce it again.
    if (status.textContent !== text) status.textContent = text;
  }

  const countAll = () => document.querySelectorAll(SELECTABLE).forEach(count);

  document.addEventListener("change", ({ target }) => {
    const table = target.closest(SELECTABLE);
    if (!table) return;
    if (target.matches("[data-select-all]")) {
      for (const box of table.querySelectorAll(ROWS)) box.checked = target.checked;
    }
    count(table);
  });

  // Enter would press the first button of the bar, which may be hidden.
  document.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && event.target.matches?.(".table-select input")) event.preventDefault();
  });

  // Rows may come already chosen: from the browser after a return, or in a response.
  addEventListener("pageshow", countAll);
  document.addEventListener("htmx:after:swap", countAll);
})();

// Forms that go by themselves. `data-submit` on a control sends its form as soon as it changes; on a form, it waits
// until the panel where the choice is made closes.
(() => {
  const changed = new WeakSet();
  const isOpen = (form) => form.querySelector(':popover-open:not(.tooltip), dialog[open], [role="combobox"][aria-expanded="true"]');

  document.addEventListener("change", ({ target }) => {
    const { form } = target;
    if (target.matches("[data-submit]")) form.requestSubmit();
    if (!form?.matches("[data-submit]") || !target.name || !target.closest(".filter, .period, .drawer")) return;
    if (isOpen(form)) changed.add(form);
    else form.requestSubmit();
  });

  // Neither event bubbles.
  for (const type of ["toggle", "close"]) {
    document.addEventListener(
      type,
      ({ target }) => {
        const form = target.closest?.("form");
        // Forgotten even if the form is refused: the panel that opens again must be able to close.
        if (form && !isOpen(form) && changed.delete(form)) form.requestSubmit();
      },
      true,
    );
  }

  document.addEventListener("submit", ({ target }) => changed.delete(target));

  // The browser cannot show what it refuses in a closed panel.
  document.addEventListener(
    "invalid",
    ({ target }) => {
      const part = target.closest(".drawer details");
      if (part) part.open = true;
      else if (!isOpen(target.form)) target.closest(".filter, .period")?.querySelector("[popover]").showPopover();
    },
    true,
  );
})();

// Fields: an error leaves with its cause. A field that its own attributes still refuse keeps it.
document.addEventListener("input", ({ target }) => {
  if (!target.matches('.field [aria-invalid="true"]') || !target.validity.valid) return;
  const field = target.closest(".field");
  for (const input of field.querySelectorAll("[aria-invalid]")) input.removeAttribute("aria-invalid");
  field.querySelector(":scope > .error")?.remove();
});

// Passwords: the button shows or hides, and `data-password-toggle` holds the label of the other state.
(() => {
  function toggle(button) {
    const input = button.parentElement.querySelector("input");
    const label = button.firstChild;
    input.type = input.type === "password" ? "text" : "password";
    [label.data, button.dataset.passwordToggle] = [button.dataset.passwordToggle, label.data];
  }

  document.addEventListener("click", ({ target }) => {
    const button = target.closest("[data-password-toggle]");
    if (button) toggle(button);
  });

  // The browser would remember a shown password as ordinary text.
  document.addEventListener("submit", ({ target }) => {
    target.querySelectorAll('.password > [type="text"] ~ [data-password-toggle]').forEach(toggle);
  });
})();

// Numbers and amounts, written for the language and the country of the person. `charts.js` uses it too.
(() => {
  const UNITS = new Set(Intl.supportedValuesOf("unit"));
  const decimalsOf = (value) => (value.split(".")[1] ?? "").length;

  // A language that says the country wins; otherwise the country is the one of the browser, for this language.
  function locale(node = document.documentElement) {
    const lang = node.closest("[lang]")?.lang;
    return navigator.languages.find((language) => language.startsWith(`${lang}-`)) ?? (lang || undefined);
  }

  function optionsOf(lang, { currency, unit, sign, compact }, values) {
    const options = { signDisplay: sign === undefined ? "auto" : "exceptZero" };
    if (currency) Object.assign(options, { style: "currency", currency });
    else if (unit?.split("-per-").every((part) => UNITS.has(part))) Object.assign(options, { style: "unit", unit });
    if (compact !== undefined) return { ...options, notation: "compact", ...(compact && { maximumSignificantDigits: compact }) };

    const decimals = Math.max(...values.map(decimalsOf));
    if (!currency || !decimals) return { ...options, minimumFractionDigits: decimals, maximumFractionDigits: decimals };
    // The decimals of the currency, or more for a price smaller than its smallest coin.
    const usual = new Intl.NumberFormat(lang, options).resolvedOptions().maximumFractionDigits;
    const needed = Math.max(...values.map((value) => decimalsOf(value.replace(/0+$/, ""))));
    return { ...options, minimumFractionDigits: usual, maximumFractionDigits: Math.max(usual, needed) };
  }

  // `values` holds the text of a number, or of both ends of a range, with a point for decimals.
  function write(node, form, ...values) {
    const lang = locale(node);
    const options = optionsOf(lang, form, values);
    const format = new Intl.NumberFormat(lang, options);
    const [from, to = from] = values.map(Number);
    // The browser may write « −20–10 », which reads as « up to 10 ».
    if (from !== to && from < 0) return values.map((value) => write(node, form, value)).join(" – ");
    const parts = from === to ? format.formatToParts(from) : format.formatRangeToParts(from, to);
    const text = parts
      .map(({ type, value }) => {
        if (type === "minusSign") return value.replace("-", "\u2212");
        // « Ko », to go with « Mo ».
        return type === "unit" ? value.replace(/^k(?=[bo]$)/i, "K") : value;
      })
      .join("")
      // Geist draws the narrow space too thin to be seen.
      .replaceAll("\u202f", "\u00a0");
    return form.unit && !options.style ? `${text}\u00a0${form.unit}` : text;
  }

  function show(data) {
    const { to, ...form } = data.dataset;
    const values = to === undefined ? [data.value] : [data.value, to];
    if (values.some((value) => !value.trim() || Number.isNaN(Number(value)))) return;
    const text = write(data, form, ...values);
    if (data.textContent !== text) data.textContent = text;
  }

  function showAll() {
    for (const data of document.querySelectorAll("data.number")) {
      try {
        show(data);
      } catch (error) {
        // A currency that does not exist must not stop the numbers that follow.
        reportError(error);
      }
    }
  }
  document.addEventListener("DOMContentLoaded", showAll);
  document.addEventListener("htmx:after:swap", showAll);

  globalThis.brume = { locale, write };
})();

// An image that never comes gives its place back to the initials of the avatar. This event does not bubble.
document.addEventListener("error", ({ target }) => target.matches?.(".avatar > img") && target.remove(), true);

// Files to send: the list of what is chosen or dropped, what is refused, then how far the sending has gone.
(() => {
  const ZONE = ".file:has(> template)";
  // The file of each row. A refused one has none: it does not leave.
  const files = new WeakMap();

  const inputOf = (zone) => zone.querySelector('input[type="file"]');
  const rowsOf = (zone) => [...zone.querySelectorAll("li:not([hidden])")];
  const fill = (text, values) => text.replace(/\{(\w+)\}/g, (_, name) => values[name]);

  function weigh(size) {
    const [value, unit] = size >= 1e6 ? [Math.round(size / 1e5) / 10, "megabyte"] : [Math.ceil(size / 1e3), "kilobyte"];
    return brume.write(document.documentElement, { unit }, String(value));
  }

  function last(seconds) {
    const [value, unit] = seconds > 55 ? [seconds / 60, "minute"] : [Math.ceil(seconds / 5) * 5 || 5, "second"];
    return new Intl.NumberFormat(brume.locale(), { style: "unit", unit, unitDisplay: "long" }).format(Math.ceil(value));
  }

  function formatOf({ name }) {
    const end = name.match(/\.(\w{1,5})$/)?.[1].toUpperCase() ?? "";
    return end === "JPG" ? "JPEG" : end;
  }

  function fits({ accept }, { name, type }) {
    const rules = accept.toLowerCase().split(/[\s,]+/).filter(Boolean);
    return (
      rules.length === 0 ||
      rules.some((rule) => {
        if (rule.startsWith(".")) return name.toLowerCase().endsWith(rule);
        // The system does not know every type: the server decides.
        return !type || rule === type || (rule.endsWith("/*") && type.startsWith(rule.slice(0, -1)));
      })
    );
  }

  // On a canvas: a strict policy refuses the address of an image made in the page.
  async function preview(sheet, file) {
    let image;
    try {
      image = await createImageBitmap(file, { resizeWidth: 144, resizeQuality: "medium" });
    } catch {
      // Not an image that this browser can read: the sheet keeps its format.
      return;
    }
    const canvas = document.createElement("canvas");
    [canvas.width, canvas.height] = [image.width, image.height];
    canvas.getContext("2d").drawImage(image, 0, 0);
    image.close();
    sheet.replaceChildren(canvas);
  }

  const describe = (file) => [formatOf(file), weigh(file.size)].filter(Boolean).join(", ");

  function add(zone, file) {
    const input = inputOf(zone);
    const row = zone.querySelector("template").content.firstElementChild.cloneNode(true);
    const sheet = row.querySelector(".file-sheet");
    const error = row.querySelector(".error");
    sheet.textContent = formatOf(file);
    row.querySelector("strong").textContent = file.name;
    row.querySelector("p").textContent = describe(file);
    row.querySelector("button .visually-hidden").textContent = ` ${file.name}`;

    if (!fits(input, file)) error.textContent = error.dataset.wrongFormat;
    else if (file.size > Number(zone.dataset.maxSize ?? Infinity)) error.textContent = error.dataset.tooHeavy;
    else {
      error.remove();
      files.set(row, file);
      if (file.type.startsWith("image/")) preview(sheet, file);
    }
    row.setAttribute("data-new", "");
    zone.querySelector("ul").append(row);
    return row;
  }

  function count(zone, added = []) {
    const status = zone.querySelector(".file-count");
    const rows = rowsOf(zone);
    const leaving = rows.filter((row) => !row.querySelector(".error"));
    const size = leaving.reduce((sum, row) => sum + (files.get(row)?.size ?? Number(row.dataset.size)), 0);
    const { one, other, refused } = status.dataset;
    const n = leaving.length;
    // Without `multiple`, `refused` says that there is no file: false beside one that stays.
    const text = n < rows.length && (!n || inputOf(zone).multiple) ? refused : n === 1 ? one : other;
    status.textContent = rows.length ? fill(text, { n, total: rows.length, size: weigh(size) }) : "";

    // The reason shows in the list; the zone is what a screen reader hears.
    for (const row of added) {
      const error = row.querySelector(".error");
      if (!error) continue;
      const heard = document.createElement("span");
      heard.className = "visually-hidden";
      const space = status.matches(":lang(fr)") ? "\u00a0" : "";
      heard.textContent = `. ${row.querySelector("strong").textContent}${space}: ${error.textContent}`;
      status.append(heard);
    }
  }

  // What leaves is what the list shows.
  function keep(zone) {
    const transfer = new DataTransfer();
    for (const row of rowsOf(zone)) if (files.has(row)) transfer.items.add(files.get(row));
    const input = inputOf(zone);
    input.files = transfer.files;
    if (input.multiple) return;
    // The new file hides the stored one, which comes back if it is removed.
    for (const row of zone.querySelectorAll("li:not([data-new])")) {
      row.hidden = input.files.length > 0;
      for (const box of row.querySelectorAll("input")) box.disabled = row.hidden;
    }
  }

  function choose(zone, chosen) {
    const { multiple } = inputOf(zone);
    const before = rowsOf(zone).filter((row) => row.matches("[data-new]"));
    // Closing the window of the browser without a choice empties the field in some of them.
    const added = (multiple ? chosen : chosen.slice(0, 1)).map((file) => add(zone, file));
    // A refused file takes the place of another refused one only.
    if (added.length && !multiple) for (const row of before) if (files.has(added[0]) || !files.has(row)) row.remove();
    keep(zone);
    count(zone, added);
  }

  // Capture: whoever listens to the field finds it without the refused files.
  document.addEventListener(
    "input",
    ({ target }) => {
      const zone = target.type === "file" && target.closest(ZONE);
      if (zone) choose(zone, [...target.files]);
    },
    true,
  );

  document.addEventListener("click", ({ target }) => {
    const button = target.closest('.file li > button[type="button"]');
    if (!button) return;
    const zone = button.closest(".file");
    const row = button.closest("li");
    const next = (row.nextElementSibling ?? row.previousElementSibling)?.querySelector(":scope > button");
    row.remove();
    keep(zone);
    count(zone);
    (next ?? inputOf(zone)).focus();
  });

  function forget(zone) {
    for (const row of zone.querySelectorAll("[data-new]")) row.remove();
    keep(zone);
    count(zone);
  }

  // The browser may fill the field again after a return, and a morph keeps its files but not their rows.
  function restore() {
    for (const zone of document.querySelectorAll(ZONE)) {
      // A morph may also have made a row of the server out of one of ours.
      for (const row of rowsOf(zone)) if (!row.matches("[data-new]")) files.delete(row);
      const { files: chosen } = inputOf(zone);
      if (chosen.length && !rowsOf(zone).some((row) => files.has(row))) choose(zone, [...chosen]);
    }
  }
  addEventListener("pageshow", restore);
  document.addEventListener("htmx:after:swap", restore);

  // The browser empties the field after the event.
  addEventListener("reset", (event) => {
    if (!event.defaultPrevented) setTimeout(() => event.target.querySelectorAll(ZONE).forEach(forget));
  });

  // Dropping. Beside the zone, the browser would open the file and lose the form.
  let over;
  let leaving;

  function hover(zone) {
    if (over !== zone) over?.removeAttribute("data-over");
    zone?.setAttribute("data-over", "");
    over = zone;
  }

  function drop(event) {
    const { target, dataTransfer, type } = event;
    if (event.defaultPrevented || !dataTransfer?.types.includes("Files") || !document.querySelector(ZONE)) return;
    const zone = target.closest?.(ZONE);
    // Another field of the browser takes its files itself.
    if (!zone && target.matches?.('input[type="file"]')) return hover();
    event.preventDefault();
    const input = zone && !zone.matches("[data-sending]") && inputOf(zone);
    const open = input && !input.matches(":disabled");
    clearTimeout(leaving);
    if (type === "dragover") {
      dataTransfer.dropEffect = open ? "copy" : "none";
      hover(open ? zone : undefined);
      // It repeats as long as the files are over the page, and nothing reliable tells that they left.
      leaving = setTimeout(hover, 500);
      return;
    }
    hover();
    if (!open || !dataTransfer.files.length) return;
    input.files = dataTransfer.files;
    for (const name of ["input", "change"]) input.dispatchEvent(new Event(name, { bubbles: true }));
  }
  document.addEventListener("dragover", drop);
  document.addEventListener("drop", drop);

  // `fetch` does not tell how much has left.
  function upload(url, { method, headers, body, signal }, follow) {
    return new Promise((resolve, reject) => {
      if (signal.aborted) return reject(signal.reason);
      const request = new XMLHttpRequest();
      request.open(method, url);
      request.responseType = "arraybuffer";
      for (const [name, value] of Object.entries(headers)) request.setRequestHeader(name, value);
      request.upload.addEventListener("progress", ({ loaded, total }) => follow(loaded / total));
      request.addEventListener("error", () => reject(new TypeError("The connection was lost")));
      request.addEventListener("load", () => {
        const lines = request.getAllResponseHeaders().trim().split("\r\n");
        const answer = lines.filter(Boolean).map((line) => [line.slice(0, line.indexOf(":")), line.slice(line.indexOf(":") + 1).trim()]);
        const empty = [204, 205, 304].includes(request.status);
        const response = new Response(empty ? null : request.response, { status: request.status, headers: answer });
        // For the address bar: the server may have led to another page.
        Object.defineProperty(response, "url", { value: request.responseURL });
        resolve(response);
      });
      // By the browser itself, when the page stops loading.
      request.addEventListener("abort", () => reject(new DOMException("Aborted", "AbortError")));
      signal.addEventListener("abort", () => {
        reject(signal.reason);
        request.abort();
      });
      request.send(body);
    });
  }

  const sendings = new Map();

  function start(ctx, form, rows) {
    const zones = new Set(rows.map((row) => row.closest(".file")));
    const every = form.querySelectorAll(ZONE);
    const total = rows.reduce((sum, row) => sum + files.get(row).size, 0);
    const began = Date.now();
    const sending = { form, rows, zones, every, total, sent: 0 };
    const failed = form.querySelector("[data-file-failed]");
    if (failed) failed.hidden = true;
    // What is added or removed from now on would not be in the request.
    for (const zone of every) zone.inert = true;

    // Like a button that waits: a short sending shows nothing.
    sending.timer = setTimeout(() => {
      sending.shown = true;
      // From what is about to go away, not from another field where one is typing.
      const { activeElement } = document;
      const lost = activeElement === document.body || (form.contains(activeElement) && activeElement.closest(".actions"));
      for (const zone of zones) {
        zone.inert = false;
        zone.setAttribute("data-sending", "");
      }
      follow(sending.part ?? 0);
      if (lost) form.querySelector(".file[data-sending] > .file-sending button").focus();
    }, 1000);

    function follow(part) {
      sending.part = part;
      sending.sent = part * total;
      if (!sending.shown) return;
      const seconds = (Date.now() - began) / 1000;
      for (const zone of zones) {
        const text = zone.querySelector(".file-sending > p");
        const values = { sent: weigh(sending.sent), size: weigh(total), time: last((seconds / part) * (1 - part)) };
        // Before the first bytes, there is no speed to tell the time from.
        text.textContent = part === 0 ? "" : part < 1 ? fill(text.dataset.sending, values) : text.dataset.received;
      }
      // The browser sends the files one after the other, in the order of the form.
      let left = sending.sent;
      for (const row of rows) {
        const { size, name } = files.get(row);
        const gone = Math.min(size, Math.max(0, left));
        left -= size;
        const detail = row.querySelector("p");
        let bar = row.querySelector("progress");
        row.toggleAttribute("data-sent", gone === size);
        if (gone === size) {
          bar?.remove();
          detail.textContent = describe(files.get(row));
          continue;
        }
        if (!bar) {
          bar = document.createElement("progress");
          bar.ariaLabel = name;
          row.append(bar);
        }
        bar.value = gone / size;
        detail.textContent = fill(gone ? detail.dataset.sending : detail.dataset.waiting, { sent: weigh(gone), size: weigh(size) });
      }
    }

    sendings.set(ctx, sending);
    return follow;
  }

  document.addEventListener("htmx:before:request", ({ detail: { ctx } }) => {
    const { form, body } = ctx.request;
    if (!form || !(body instanceof FormData)) return;
    const rows = [...form.querySelectorAll(ZONE)].flatMap(rowsOf).filter((row) => files.has(row));
    if (!rows.length) return;
    const follow = start(ctx, form, rows);
    // The limit of htmx is that of an answer, not of a heavy file on a slow line.
    clearTimeout(ctx.requestTimeout);
    ctx.fetch = (url, request) => upload(url, request, follow);
  });

  // Capture: before htmx, which would send everything again afterwards.
  document.addEventListener(
    "submit",
    (event) => {
      if (![...sendings.values()].some(({ form }) => form === event.target)) return;
      event.preventDefault();
      event.stopImmediatePropagation();
    },
    true,
  );

  document.addEventListener("click", ({ target }) => {
    const zone = target.closest(".file-sending button")?.closest(".file");
    if (!zone) return;
    for (const [ctx, { zones }] of sendings) if (zones.has(zone)) ctx.request.abort();
  });

  document.addEventListener("htmx:error", ({ detail: { ctx } }) => {
    if (sendings.has(ctx)) sendings.get(ctx).failed = true;
  });

  // Received: they must not leave again with the next answer of the form.
  document.addEventListener("htmx:after:request", ({ detail: { ctx } }) => {
    const { redirect, refresh } = ctx.hx;
    if (!sendings.has(ctx) || ctx.response.status >= 400 || redirect || refresh) return;
    for (const zone of sendings.get(ctx).zones) {
      // The server has replaced them.
      for (const row of zone.querySelectorAll("li[hidden]")) row.remove();
      forget(zone);
    }
  });

  document.addEventListener("htmx:finally:request", ({ detail: { ctx } }) => {
    const sending = sendings.get(ctx);
    if (!sending) return;
    const { form, rows, zones, every, total, sent, timer, shown } = sending;
    clearTimeout(timer);
    sendings.delete(ctx);
    const { redirect, refresh } = ctx.hx ?? {};
    // The page is about to leave: the list stays as it is until then.
    if (redirect || refresh) return;

    const focused = [...zones].some((zone) => zone.querySelector(".file-sending").contains(document.activeElement));
    for (const zone of zones) zone.removeAttribute("data-sending");
    for (const zone of every) zone.inert = false;
    for (const row of rows) {
      // Received, or taken over by an answer of the server.
      if (!files.has(row)) continue;
      row.removeAttribute("data-sent");
      row.querySelector("progress")?.remove();
      row.querySelector("p").textContent = describe(files.get(row));
    }
    const message = sending.failed && form.querySelector("[data-file-failed]");
    if (message) {
      const title = message.querySelector("[data-stopped]");
      if (title) title.textContent = fill(title.dataset.stopped, { sent: weigh(sent), size: weigh(total) });
      message.hidden = false;
      message.focus();
    } else if (shown && focused) ctx.request.submitter?.focus();
  });
})();

// The browser may keep the page as it is and show it again with the Back button: not with its menu open.
addEventListener("pagehide", () => document.querySelector(":is(.page-menu, .page-section > *, .menu):popover-open")?.hidePopover());

// Same page, same menu: an entry that leads to a place of the page would leave it open over that place.
document.addEventListener("click", ({ target }) => {
  const link = target.closest?.(":is(.page-menu, .page-section > *):popover-open a[href]");
  const [page, place] = link?.href.split("#") ?? [];
  if (place !== undefined && page === location.href.split("#")[0]) link.closest(":popover-open").hidePopover();
});

// Menus of actions, opened and closed by the browser.
(() => {
  let pressed = false;

  // Before the action itself, so that a window it opens gives the focus back to the button of the menu.
  document.addEventListener(
    "click",
    ({ target, detail }) => {
      pressed = detail > 0;
      const element = target.closest?.("a, button");
      if (element?.matches(".menu :not([aria-disabled])")) element.closest(".menu:popover-open")?.hidePopover();
    },
    true,
  );

  // WebKit draws the ring of the keyboard on the first action, even after a press: focus it again, without.
  document.addEventListener("focusin", ({ target }) => {
    if (!pressed || !target.matches(".menu [autofocus]")) return;
    pressed = false;
    target.blur();
    target.focus({ focusVisible: false });
  });

  // Out with Tab, the focus would go behind the menu. Around it, it comes from a press on something that takes no focus.
  document.addEventListener("focusin", ({ target }) => {
    const menu = document.querySelector(".menu:popover-open");
    if (menu && !menu.contains(target) && !target.contains(menu) && target.popoverTargetElement !== menu) {
      menu.hidePopover();
    }
  });
})();

// Icons alone: the button or the link says its name, which screen readers already get, to the pointer and to the keyboard.
(() => {
  // Without anchors, the browser would put the name in the middle of the screen.
  if (!CSS.supports("position-area", "top")) return;

  const tip = document.createElement("div");
  tip.className = "tooltip";
  tip.popover = "manual";
  tip.ariaHidden = "true";

  let over = null; // The control under the pointer, `rested` once it has stayed there.
  let rested = false;
  let focused = null;
  let quiet = null; // Its name was put away, by Escape or by a press, until the pointer and the focus leave.
  let timer;

  const controlOf = (target) => target.closest?.(":is(a, button):has(> .icon)") ?? null;

  function nameOf(control) {
    const text = control.textContent.trim();
    if (!text) return control.ariaLabel;
    // The word is there, but hidden: the theme button in the top bar, the cross of a file. What follows it is for
    // screen readers only.
    const word = control.querySelector(":scope > span");
    return word?.textContent.trim() === text && getComputedStyle(word).clipPath !== "none" ? word.firstChild.data : null;
  }

  // A press may change the name: the button that cut the sound now puts it back.
  const renamed = new MutationObserver(() => {
    quiet = null;
    show();
  });

  function show() {
    tip.remove();
    renamed.disconnect();
    if (quiet !== over && quiet !== focused) quiet = null;
    const control = rested ? over : focused;
    if (!control?.isConnected) return;
    renamed.observe(control, { attributeFilter: ["aria-label"] });
    const name = control !== quiet && nameOf(control);
    if (!name) return;
    tip.textContent = name;
    control.append(tip);
    // A panel that closes moves the focus before it is closed, and nothing may show until then.
    setTimeout(() => tip.isConnected && tip.showPopover());
  }

  function moveTo(control) {
    if (control === over) return;
    over = control;
    rested = false;
    show();
    clearTimeout(timer);
    if (!control) return;
    // Not at once: names would flash all along a table that the pointer goes through.
    timer = setTimeout(() => {
      rested = true;
      show();
    }, 300);
  }

  // A finger already acts: it gets no name.
  document.addEventListener("pointerover", ({ target, pointerType }) => {
    if (pointerType !== "touch") moveTo(controlOf(target));
  });
  document.addEventListener("pointerout", ({ relatedTarget }) => relatedTarget || moveTo(null));

  document.addEventListener("focusin", ({ target, relatedTarget }) => {
    if (!target.matches(":focus-visible")) return;
    // A window that opens puts the focus on its cross: nobody asked for a name, and Escape must close the window.
    const layer = target.closest("dialog[open], :popover-open");
    if (layer && !layer.contains(relatedTarget)) return;
    focused = controlOf(target);
    // The pointer may have been left on another icon.
    if (focused) {
      clearTimeout(timer);
      rested = false;
    }
    show();
  });
  document.addEventListener("focusout", () => {
    focused = null;
    show();
  });

  // Capture, for both: before the action itself, and before what else Escape would close.
  document.addEventListener(
    "click",
    (event) => {
      if (tip.contains(event.target)) {
        event.preventDefault();
        event.stopImmediatePropagation();
        return;
      }
      const control = controlOf(event.target);
      if (!control || (control !== over && control !== focused)) return;
      quiet = control;
      if (control === over) rested = true;
      show();
    },
    true,
  );
  document.addEventListener(
    "keydown",
    (event) => {
      if (event.key !== "Escape" || !tip.matches(":popover-open")) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      quiet = tip.parentElement;
      show();
    },
    true,
  );
})();

// Notifications: what comes into their area shows over the page, whoever puts it there. The simple ones then go.
(() => {
  const LIMIT = 3;
  const DELAY = 8000;
  // Nobody has to hurry to use an action, and neither a failure nor a task under way is over.
  const STAYS = ".notification-danger, :has(> :is(a, form, button:not([data-notification-close])), progress)";

  let area;
  let focused; // By the keyboard, in the area.
  let before; // The last one that had the focus elsewhere.
  let order = [];
  // By `id`, which outlives the element when the server sends the task again.
  const titles = new Map();
  const timers = new Map();

  const keyOf = (news) => news.id || news;
  const isShown = () => area.matches(":popover-open");
  // Under a window, a video that fills the screen or the menu of a phone, nothing could be seen or reached: they wait.
  const isCovered = () => document.querySelector(":modal, :is(.page-menu, .page-section > *):popover-open");
  // A finger leaves its mark after it has gone.
  const isPointed = () => matchMedia("(hover: hover)").matches && area.matches(":hover");

  // What a screen reader is told must be there before its text is, and stay there when the area closes.
  const status = document.createElement("p");
  status.className = "visually-hidden";
  status.role = "status";
  let words = [];

  function say(news) {
    if (!words.length) {
      status.textContent = "";
      setTimeout(() => {
        status.textContent = words.join(" ");
        words = [];
      }, 100);
    }
    words.push(...[...news.querySelectorAll("p")].map((line) => line.textContent.trim()));
  }

  function place() {
    if (!area || !isShown()) return;
    const bar = document.querySelector(".page-header")?.getBoundingClientRect();
    const { left, width } = (area.closest("main") ?? document.body).getBoundingClientRect();
    // A menu on the left is as tall as the screen: nothing to stay clear of.
    area.style.setProperty("--top", `${bar && bar.bottom < innerHeight ? Math.max(0, bar.bottom) : 0}px`);
    area.style.setProperty("--middle", `${left + width / 2}px`);
  }

  function pace() {
    if (!area) return;
    const isHeld = document.hidden || isCovered() || isPointed() || area.matches(":has(:focus-visible)");
    for (const [news, timer] of timers) {
      if (!isHeld && news.parentNode === area && !news.matches(STAYS)) continue;
      clearTimeout(timer);
      timers.delete(news);
    }
    if (isHeld) return;
    for (const news of area.children) {
      if (!timers.has(news) && !news.matches(STAYS)) timers.set(news, setTimeout(() => news.remove(), DELAY));
    }
  }

  // The new state of the pointer and of the focus is not there yet during their events. A window that opens moves the focus.
  const paceSoon = () => setTimeout(pace);

  function show(isAnchored) {
    // Tab goes from the pressed button to the area, then back to the page. Not from a field, where one is typing.
    const source = document.activeElement?.closest("a, button, summary") ?? undefined;
    if (isAnchored && isShown() && !area.contains(source) && !isPointed()) area.hidePopover();
    if (isShown()) return;
    area.showPopover({ source });
    place();
  }

  // The one that had the focus has left: to its new version, otherwise to the next one, otherwise back to the page.
  function refocus() {
    if (!focused || focused.isConnected || document.activeElement !== document.body) return;
    const news = focused.closest(".notification");
    const all = [...area.children];
    const heir =
      all.find((one) => one === news || (one.id && one.id === news?.id)) ??
      order.slice(order.indexOf(news) + 1).find((one) => all.includes(one)) ??
      all.at(-1);
    (heir?.querySelector("[data-notification-close]") ?? before)?.focus();
  }

  function refresh() {
    if (!area?.isConnected) return;
    // Here, because a morph of the page takes it off.
    area.popover = "manual";
    if (isCovered()) return paceSoon();
    while (area.children.length > LIMIT) {
      const older = [...area.children].slice(1);
      (older.findLast((news) => !news.matches(STAYS)) ?? older.at(-1)).remove();
    }
    const all = [...area.children];
    const keys = all.map(keyOf);
    for (const key of titles.keys()) if (!keys.includes(key)) titles.delete(key);

    const fresh = all.filter((news) => !titles.has(keyOf(news)));
    if (all.length) show(fresh.length > 0);
    else if (isShown()) area.hidePopover();
    refocus();
    order = all;

    if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
      for (const news of fresh) news.animate({ opacity: [0, 1], translate: ["0 -12px", "0 0"] }, { duration: 200, easing: "ease-out" });
    }
    for (const news of all) {
      // The progress of a task is not news, its end is.
      const title = news.querySelector("strong")?.textContent;
      if (titles.get(keyOf(news)) === title) continue;
      titles.set(keyOf(news), title);
      clearTimeout(timers.get(news));
      timers.delete(news);
      say(news);
    }
    pace();
  }

  const watcher = new MutationObserver(refresh);

  function start() {
    area = document.querySelector(".notifications");
    if (!area) return;
    if (!status.isConnected) document.body.append(status);
    watcher.observe(area, { childList: true, subtree: true, characterData: true });
    for (const name of ["pointerenter", "pointerleave"]) area.addEventListener(name, paceSoon);
    refresh();
  }

  document.addEventListener("DOMContentLoaded", start);
  document.addEventListener("htmx:after:swap", start);

  document.addEventListener("click", ({ target }) => {
    const id = target.closest?.("[data-notify]")?.dataset.notify;
    if (id) area?.prepend(document.getElementById(id).content.cloneNode(true));
    target.closest?.("[data-notification-close]")?.closest(".notification").remove();
  });
  document.addEventListener("keydown", ({ key, target }) => {
    if (key === "Escape" && area?.contains(target)) target.closest(".notification")?.remove();
  });

  document.addEventListener("focusin", ({ target }) => {
    const isInside = area?.contains(target);
    // A press of the mouse on the cross leaves the page where it is.
    focused = isInside && target.matches(":focus-visible") ? target : null;
    if (!isInside) before = target;
    paceSoon();
  });
  document.addEventListener("focusout", paceSoon);

  // Neither bubbles.
  document.addEventListener("close", refresh, true);
  document.addEventListener("toggle", refresh, true);
  document.addEventListener("fullscreenchange", refresh);
  document.addEventListener("visibilitychange", paceSoon);
  addEventListener("scroll", place, { passive: true });
  addEventListener("resize", place);
})();

// Copy: `data-copy` is the id of what to copy, `data-copied` the label once it is done, announced by the next element.
(() => {
  const marks = new WeakMap();

  const isField = (source) => source.matches("input, textarea");
  // `innerText` is empty while the code is folded.
  const read = (source) => (isField(source) ? source.value : source.innerText || source.textContent);

  // A page shows many snippets: each one is soon ready again, and so is a value. Codes to keep stay marked as copied.
  function mark(button) {
    const { label, timer } = marks.get(button) ?? { label: button.lastChild.data };
    const use = button.querySelector("use");
    const swap = (from, to) => use.setAttribute("href", use.getAttribute("href").replace(from, to));
    const reset = () => {
      marks.delete(button);
      swap("#check", "#copy");
      button.lastChild.data = label;
      button.nextElementSibling.textContent = "";
    };
    clearTimeout(timer);
    swap("#copy", "#check");
    marks.set(button, { label, timer: setTimeout(reset, 2000) });
  }

  document.addEventListener("click", async ({ target }) => {
    const button = target.closest?.("[data-copy]");
    if (!button) return;
    const source = document.getElementById(button.dataset.copy);
    try {
      await navigator.clipboard.writeText(read(source));
    } catch {
      // Refused, or absent outside HTTPS: select the text, which must show, and copy it the old way.
      const folded = source.closest("details");
      if (folded) folded.open = true;
      const { hidden } = source;
      source.hidden = false;
      // The selection of a field only counts while it has the focus.
      if (isField(source)) {
        source.focus();
        source.select();
      } else getSelection().selectAllChildren(source);
      const done = document.execCommand("copy");
      source.hidden = hidden;
      if (!done) return;
      if (isField(source)) button.focus();
    }
    if (button.matches(":is(.snippet, .copy-value) > *")) mark(button);
    button.lastChild.data = button.dataset.copied;
    button.nextElementSibling.textContent = button.dataset.copied;
  });

  // Download: `data-download` is the id of what to save, `data-filename` the name of the file.
  document.addEventListener("click", ({ target }) => {
    const button = target.closest?.("[data-download]");
    if (!button) return;
    const text = read(document.getElementById(button.dataset.download));
    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob([`${text}\n`], { type: "text/plain" }));
    link.download = button.dataset.filename;
    link.click();
    // Safari reads the file after the click.
    setTimeout(() => URL.revokeObjectURL(link.href), 60_000);
  });
})();

// Windows open and close through `command` and `closedby`. The rest is for browsers from before 2026, which ignore them.
if (!("commandForElement" in HTMLButtonElement.prototype)) {
  document.addEventListener("click", ({ target }) => {
    const button = target.closest?.("button[commandfor]");
    if (!button) return;
    const dialog = document.getElementById(button.getAttribute("commandfor"));
    const command = button.getAttribute("command");
    if (command === "show-modal") dialog.showModal();
    if (command === "close") dialog.close();
  });
}

if (!("closedBy" in HTMLDialogElement.prototype)) {
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && document.querySelector('dialog[open][closedby="none"]')) event.preventDefault();
  });
  // Pressed beside the window, not only released there: a text selected in a field may end on the veil.
  let beside = false;
  document.addEventListener("pointerdown", ({ target, clientX: x, clientY: y }) => {
    const box = target.matches?.('dialog[closedby="any"]') && target.getBoundingClientRect();
    beside = box && (x < box.left || x > box.right || y < box.top || y > box.bottom);
  });
  document.addEventListener("click", ({ target }) => beside && target.matches('dialog[closedby="any"]') && target.close());
}

// Quick search, and fields with suggestions: the list is in the page. The script keeps what matches, best first, and
// moves the chosen line while the focus stays in the field.
(() => {
  const MAC = /Mac|iPhone|iPad/.test(navigator.platform);
  const orders = new WeakMap(); // For each list open: its groups and their options, as the page wrote them.
  let ids = 0;

  // One character for one, so that a place in the result is the same in the text.
  const plain = (text) => text.normalize("NFD").replace(/\p{M}/gu, "").replaceAll("’", "'").toLowerCase();
  const inputOf = (box) => box.querySelector('[role="combobox"]');
  const listOf = (box) => box.querySelector('[role="listbox"]');
  const optionsOf = (box) => [...box.querySelectorAll('[role="option"]:not([hidden])')];
  const wordsOf = (text) => plain(text).split(/\s+/).filter(Boolean);

  // Where a word of the text starts with these letters, or -1.
  function find(text, letters) {
    let at = text.indexOf(letters);
    while (at > 0 && /[\p{L}\p{N}]/u.test(text[at - 1])) at = text.indexOf(letters, at + 1);
    return at;
  }

  // The lower, the better: the start of the name, another word of it, another name, the description.
  function rank(option, letters) {
    const textOf = (selector) => plain(option.querySelector(selector)?.textContent ?? "");
    const at = find(textOf("strong"), letters);
    if (at >= 0) return Math.min(at, 1);
    if (find(`${plain(option.dataset.words ?? "")} ${textOf("code")}`, letters) >= 0) return 2;
    return find(textOf("small"), letters) >= 0 ? 3 : Infinity;
  }

  function mark(element, words) {
    const text = element.textContent.normalize("NFC");
    const found = words.map((letters) => [find(plain(text), letters), letters.length]).filter(([at]) => at >= 0);
    let end = 0;
    element.replaceChildren();
    for (const [at, length] of found.sort(([a, long], [b, longer]) => a - b || longer - long)) {
      if (at < end) continue;
      const part = document.createElement("mark");
      part.textContent = text.slice(at, at + length);
      element.append(text.slice(end, at), part);
      end = at + length;
    }
    element.append(text.slice(end));
  }

  function choose(box, option) {
    const input = inputOf(box);
    for (const other of listOf(box).querySelectorAll('[role="option"]')) other.ariaSelected = other === option;
    if (option) input.setAttribute("aria-activedescendant", option.id);
    else input.removeAttribute("aria-activedescendant");
  }

  // Hides what does not match, and returns the groups, best first.
  function sift(groups, words) {
    const ranks = new Map();
    for (const [group, options] of groups) {
      for (const option of options) {
        ranks.set(option, Math.max(0, ...words.map((letters) => rank(option, letters))));
        option.hidden = ranks.get(option) === Infinity;
        for (const element of option.querySelectorAll("strong, small")) mark(element, words);
      }
      ranks.set(group, Math.min(...options.map((option) => ranks.get(option))));
      group.hidden = ranks.get(group) === Infinity;
      group.append(...options.toSorted((a, b) => ranks.get(a) - ranks.get(b)));
    }
    return [...groups.keys()].sort((a, b) => ranks.get(a) - ranks.get(b));
  }

  // Round the list. With no line chosen, from one of its ends.
  function move(box, key) {
    const options = optionsOf(box);
    if (!options.length) return;
    const at = options.findIndex((option) => option.ariaSelected === "true");
    const next = options.at(key === "ArrowDown" ? (at + 1) % options.length : Math.max(at, 0) - 1);
    choose(box, next);
    next.scrollIntoView({ block: "nearest" });
  }

  function filter(search) {
    const input = inputOf(search);
    const list = listOf(search);
    // Replaced while the search is open.
    if ([...list.children].some((group) => !orders.get(search).has(group))) return start(search);
    list.append(...sift(orders.get(search), wordsOf(input.value)));
    list.scrollTop = 0;

    const [first] = optionsOf(search);
    const none = search.querySelector(".search-none > p");
    none.querySelector("span").textContent = first ? "" : input.value.trim();
    none.hidden = Boolean(first);
    list.hidden = !first;
    input.ariaExpanded = Boolean(first);
    choose(search, first);
  }

  function start(search) {
    const list = listOf(search);
    orders.set(search, new Map([...list.children].map((group) => [group, [...group.children]])));
    // Neither the list, which scrolls, nor its lines take a stop of the Tab key: the arrows go through them.
    list.tabIndex = -1;
    for (const option of optionsOf(search)) {
      option.id ||= `${list.id}-${++ids}`;
      option.tabIndex = -1;
    }
    filter(search);
  }

  document.addEventListener("focusin", ({ target }) => {
    const search = target.closest(".search");
    if (search && !orders.has(search)) start(search);
  });

  document.addEventListener(
    "close",
    ({ target }) => {
      if (!orders.has(target)) return;
      inputOf(target).value = "";
      filter(target);
      orders.delete(target);
    },
    true,
  );

  document.addEventListener("input", ({ target }) => {
    if (target.matches('.search [role="combobox"]')) filter(target.closest(".search"));
  });

  document.addEventListener("keydown", (event) => {
    const { target, key } = event;
    if (!target.matches?.('.search [role="combobox"]') || event.isComposing) return;
    const search = target.closest(".search");
    if (key === "Enter") {
      event.preventDefault();
      listOf(search).querySelector('[aria-selected="true"]')?.click();
    } else if (key === "ArrowDown" || key === "ArrowUp") {
      event.preventDefault();
      move(search, key);
    }
  });

  document.addEventListener("pointermove", ({ target }) => {
    const option = target.closest?.('.search [role="option"]');
    if (option && option.ariaSelected !== "true") choose(option.closest(".search"), option);
  });

  // The focus stays in the field while the list is pressed.
  document.addEventListener("mousedown", (event) => {
    if (event.target.closest?.('.search [role="listbox"], .suggest-list')) event.preventDefault();
  });

  // Before the action itself, so that a window it opens gives the focus back to the button of the page.
  document.addEventListener(
    "click",
    ({ target }) => target.closest?.('.search [role="option"]')?.closest("dialog").close(),
    true,
  );

  document.addEventListener("keydown", (event) => {
    const pressed = MAC ? event.metaKey && !event.ctrlKey : event.ctrlKey && !event.metaKey;
    if (!pressed || event.defaultPrevented || event.altKey || event.shiftKey || event.key.toLowerCase() !== "k") return;
    const button = document.querySelector(".search-open");
    if (!button) return;
    event.preventDefault();
    if (document.querySelector("dialog[open]")) return;
    // The browser would close an open panel without giving its focus back.
    document.querySelector(":popover-open:not(.tooltip, .notifications)")?.hidePopover();
    button.click();
  });

  function name() {
    for (const key of document.querySelectorAll(".search-open > kbd")) key.textContent = "⌘ K";
  }
  if (MAC) {
    document.addEventListener("DOMContentLoaded", name);
    document.addEventListener("htmx:after:swap", name);
  }

  /* Suggestions: a list with `data-suggest` becomes a field where one types. It stays in the page, hidden: it is what
     the form sends, and its options are read again at each opening. */

  const LIST = "select[data-suggest]";
  const FIELD = ".suggest > input";
  const COPIED = ["disabled", "aria-invalid", "aria-describedby"];
  const sources = new WeakMap(); // For each line of a list open: its option in the list of the page.
  const typings = new WeakMap(); // For each list open: what was typed since, or nothing.
  const selectOf = (box) => box.previousElementSibling;
  const popupOf = (box) => box.querySelector(".suggest-list");
  const isOpen = (box) => !popupOf(box).hidden;
  const emptyOf = (select) => select.querySelector('option[value=""]');

  function element(tag, attributes, ...children) {
    const node = document.createElement(tag);
    for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
    node.append(...children);
    return node;
  }

  // At rest, the field says what will be sent.
  function write(select) {
    const input = inputOf(select.nextElementSibling);
    const [option] = select.selectedOptions;
    input.placeholder = emptyOf(select)?.text ?? "";
    input.value = option?.value ? option.text : "";
  }

  // The browser cannot show what it refuses in a hidden list: the field answers for `required`.
  function follow(select) {
    const box = select.nextElementSibling;
    const input = inputOf(box);
    for (const name of COPIED) {
      if (select.hasAttribute(name)) input.setAttribute(name, select.getAttribute(name));
      else input.removeAttribute(name);
    }
    if (select.required) {
      input.required = true;
      select.required = false;
    }
    if (!isOpen(box)) return write(select);
    const typed = typings.get(box);
    if (typed === undefined) write(select);
    open(box);
    suggest(box, typed);
  }

  // Another script, or an answer of the server, changes the list of the page.
  const watcher = new MutationObserver((records) => {
    for (const select of new Set(records.map(({ target }) => target.closest(LIST)))) {
      if (select?.nextElementSibling?.matches(".suggest")) follow(select);
    }
  });

  function replace(select) {
    const { id } = select;
    const focused = document.activeElement === select;
    const input = element("input", {
      class: "input",
      id,
      type: "text",
      role: "combobox",
      "aria-expanded": "false",
      "aria-controls": `${id}-list`,
      "aria-autocomplete": "list",
      autocomplete: "off",
      spellcheck: "false",
    });
    if (select.hasAttribute("form")) input.setAttribute("form", select.getAttribute("form"));
    const label = select.labels[0].textContent.trim();
    const list = element("div", { role: "listbox", id: `${id}-list`, "aria-label": label, tabindex: "-1" });
    // What a screen reader is told must be there before its text is: outside what opens.
    const none = element("p", { hidden: "", "aria-hidden": "true" });
    const status = element("p", { class: "visually-hidden", role: "status" });
    const popup = element("div", { class: "suggest-list", hidden: "" }, list, none);
    // Over everything, even the edge of a window. Without anchors, the browser would put it in the middle of the screen.
    if (CSS.supports("position-area: bottom")) popup.popover = "manual";
    select.removeAttribute("id");
    select.hidden = true;
    select.after(element("div", { class: "suggest" }, input, popup, status));
    follow(select);
    watcher.observe(select, { attributeFilter: [...COPIED, "required"], childList: true, subtree: true });
    if (focused) input.focus();
  }

  function toggle(box, open) {
    const popup = popupOf(box);
    popup.hidden = !open;
    if (popup.popover) popup.togglePopover(open);
  }

  function lineOf(option) {
    const line = element("div", { role: "option", id: `suggest-${++ids}`, "data-words": option.dataset.words ?? "" });
    line.append(element("strong", {}, option.text));
    line.toggleAttribute("data-chosen", option.selected);
    sources.set(line, option);
    return line;
  }

  function open(box) {
    const select = selectOf(box);
    const offered = `:scope > option:not(:disabled, [hidden]${inputOf(box).required ? ', [value=""]' : ""})`;
    const groups = new Map();
    for (const parent of [select, ...select.querySelectorAll("optgroup")]) {
      const lines = [...parent.querySelectorAll(offered)].map(lineOf);
      const title = parent === select ? {} : { role: "group", "aria-label": parent.label };
      if (lines.length) groups.set(element("div", title), lines);
    }
    orders.set(box, groups);
    listOf(box).replaceChildren();
    toggle(box, true);
  }

  // `typed` is missing when the list just opens.
  function suggest(box, typed) {
    if (!isOpen(box)) open(box);
    typings.set(box, typed);
    const list = listOf(box);
    const words = wordsOf(typed ?? "");
    list.append(...sift(orders.get(box), words));
    const options = optionsOf(box);
    const none = popupOf(box).querySelector(":scope > p");
    none.textContent = options.length ? "" : selectOf(box).dataset.suggest.replace("{text}", () => typed?.trim() ?? "");
    box.querySelector(":scope > p").textContent = none.textContent;
    none.hidden = options.length > 0;
    list.hidden = !options.length;
    inputOf(box).ariaExpanded = options.length > 0;

    // Just opened, the list stands on the value in use; emptied, on the line without a value.
    const atRest = (line) => (typed === undefined ? sources.get(line).selected : !sources.get(line).value);
    const line = words.length ? options[0] : options.find(atRest);
    choose(box, line);
    list.scrollTop = line ? line.offsetTop - (list.clientHeight - line.offsetHeight) / 2 : 0;
  }

  function close(box) {
    const input = inputOf(box);
    toggle(box, false);
    box.querySelector(":scope > p").textContent = "";
    input.ariaExpanded = false;
    choose(box);
    write(selectOf(box));
    // What is typed next replaces the choice.
    if (document.activeElement === input) input.select();
  }

  // Keeps the chosen line, or no value when an optional field was emptied; otherwise the choice made before.
  function keep(box) {
    const select = selectOf(box);
    const input = inputOf(box);
    const line = listOf(box).querySelector('[aria-selected="true"]');
    const option = line ? sources.get(line) : !input.required && !input.value.trim() && emptyOf(select);
    const changed = option && !option.selected;
    if (changed) option.selected = true;
    close(box);
    if (!changed) return;
    for (const type of ["input", "change"]) select.dispatchEvent(new Event(type, { bubbles: true }));
  }

  // What is typed is not a choice: neither the form nor htmx hears of it.
  for (const type of ["input", "change"]) {
    document.addEventListener(
      type,
      (event) => {
        const { target } = event;
        if (!target.matches(FIELD)) return;
        event.stopPropagation();
        if (type === "input") suggest(target.parentElement, target.value);
      },
      true,
    );
  }

  document.addEventListener("keydown", (event) => {
    const { target, key, altKey, isComposing } = event;
    if (!target.matches?.(FIELD) || isComposing) return;
    const box = target.parentElement;
    if (key === "ArrowDown" || key === "ArrowUp") {
      event.preventDefault();
      if (!isOpen(box)) suggest(box);
      else if (!altKey) move(box, key);
    } else if (isOpen(box) && (key === "Enter" || key === "Escape")) {
      event.preventDefault();
      if (key === "Enter") keep(box);
      else close(box);
    }
  });

  document.addEventListener("focusin", ({ target }) => {
    if (target.matches(FIELD) && !isOpen(target.parentElement)) target.select();
  });

  document.addEventListener("click", ({ target }) => {
    const box = target.closest?.(".suggest");
    if (!box) return;
    const line = target.closest('[role="option"]');
    if (line) {
      choose(box, line);
      keep(box);
    } else if (target.matches(FIELD) && !isOpen(box)) {
      suggest(box);
      target.select();
    }
  });

  document.addEventListener("focusout", ({ target }) => {
    if (!target.matches?.(FIELD)) return;
    // Chrome also says so of a field that a script is taking away, and that has nothing to keep: wait for that script.
    queueMicrotask(() => {
      const box = target.parentElement;
      // Another window took the focus: the field is still the active element, and nothing is over.
      if (target.isConnected && isOpen(box) && document.activeElement !== target) keep(box);
    });
  });

  document.addEventListener("change", ({ target }) => {
    if (target.matches(LIST) && target.hidden) write(target);
  });
  // The form is put back after the event.
  document.addEventListener("reset", ({ target }) => {
    setTimeout(() => [...target.elements].filter((control) => control.matches(LIST)).forEach(write));
  });

  function refresh() {
    for (const select of document.querySelectorAll(LIST)) {
      const box = select.nextElementSibling;
      const known = box?.matches(".suggest");
      if (known && select.hidden) {
        if (!isOpen(box)) write(select);
        continue;
      }
      // Another list took the place of the one that this field served.
      if (known) box.remove();
      replace(select);
    }
  }
  document.addEventListener("DOMContentLoaded", refresh);
  document.addEventListener("htmx:after:swap", refresh);
  // The browser puts back the values of the last visit.
  addEventListener("pageshow", refresh);
})();

// Images: a link under `data-viewer` opens its file in the window of that id, among the other links of the same block.
(() => {
  // Not the links of a caption.
  const LINK = "[data-viewer] a:has(> img)";
  let links = [];
  let index;

  function show(viewer, to) {
    index = Math.min(Math.max(to, 0), links.length - 1);
    const link = links[index];
    const small = link.querySelector("img");
    const figure = link.closest(".image");
    const name = figure ? figure.querySelector("figcaption") : link.querySelector("span");
    // A new element each time: the old image would stay under the new title until the next one is there.
    const image = new Image();
    image.src = link.href;
    image.alt = small.alt;
    viewer.querySelector(":scope > img")?.remove();
    viewer.querySelector("header").after(image);
    viewer.querySelector("h2").textContent = name?.textContent ?? small.alt;
    const count = viewer.querySelector("[data-viewer-count]");
    const values = { index: index + 1, total: links.length };
    count.textContent = links.length > 1 ? count.dataset.viewerCount.replace(/{(\w+)}/g, (_, name) => values[name]) : "";
    const file = viewer.querySelector("[data-viewer-file]");
    file.href = link.href;
    file.lastChild.data = file.dataset.viewerFile.replace("{file}", link.dataset.file);
    viewer.querySelector("footer").hidden = links.length === 1;
    for (const button of viewer.querySelectorAll("[data-viewer-step]")) {
      button.setAttribute("aria-disabled", !links[index + Number(button.dataset.viewerStep)]);
    }
  }

  document.addEventListener("click", (event) => {
    const step = event.target.closest?.("[data-viewer-step]");
    if (step) return show(step.closest("dialog"), index + Number(step.dataset.viewerStep));
    const link = event.target.closest?.(LINK);
    if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const block = link.closest("[data-viewer]");
    const viewer = document.getElementById(block.dataset.viewer);
    if (!viewer) return;
    event.preventDefault();
    links = [...block.querySelectorAll(LINK)];
    show(viewer, links.indexOf(link));
    viewer.showModal();
  });

  // With another key held, an arrow belongs to the browser: Alt and left go back.
  document.addEventListener("keydown", (event) => {
    const step = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
    const viewer = document.querySelector(".viewer[open]");
    if (step && viewer && !event.altKey && !event.ctrlKey && !event.metaKey) show(viewer, index + step);
  });

  // Back to the image one was looking at, which is not always the one that opened the window.
  // An answer of the server may have replaced it: its twin leads to the same file.
  document.addEventListener(
    "close",
    ({ target }) => {
      if (!target.matches(".viewer") || !links[index]) return;
      const { href, isConnected } = links[index];
      const link = isConnected ? links[index] : [...document.querySelectorAll(LINK)].find((other) => other.href === href);
      link?.focus();
    },
    true,
  );

  // `hx-boost` would put the file itself in the page.
  document.addEventListener("htmx:before:init", (event) => event.target.matches(LINK) && event.preventDefault());
})();

// Players: the page carries the controls of the browser. This bar takes their place once it can work.
(() => {
  const MEDIA = ".player > audio, .player-screen > video";
  const rootOf = (element) => element.closest?.(".player[data-ready]");
  const part = (root, name) => root.querySelector(`[data-player="${name}"]`);

  function clock(time) {
    const seconds = Math.floor(time);
    const pad = (value) => String(value).padStart(2, "0");
    const minutes = Math.floor(seconds / 60);
    if (minutes < 60) return `${minutes}:${pad(seconds % 60)}`;
    return `${Math.floor(minutes / 60)}:${pad(minutes % 60)}:${pad(seconds % 60)}`;
  }

  // The icon, the name and the other name change together.
  function swap(button, from, to) {
    const use = button.querySelector("use");
    if (!use.getAttribute("href").endsWith(`#${from}`)) return;
    use.setAttribute("href", use.getAttribute("href").replace(`#${from}`, `#${to}`));
    const label = button.getAttribute("aria-label");
    button.setAttribute("aria-label", button.dataset.label);
    button.dataset.label = label;
  }

  function show(media) {
    const root = rootOf(media);
    const range = root.querySelector("[data-position]");
    // A live sound has no end, nor does a recording whose file does not tell it.
    const endless = media.duration === Infinity;
    const duration = endless ? 0 : media.duration || 0;
    const [at, end] = [clock(media.currentTime), clock(duration)];
    range.max = duration;
    range.value = media.currentTime;
    range.setAttribute("aria-valuetext", range.dataset.position.replace("{at}", at).replace("{duration}", end));
    range.parentElement.style.setProperty("--at", `${duration && (media.currentTime / duration) * 100}%`);
    (range.closest(".player-wave") ?? range).hidden = endless;
    const now = document.createElement("b");
    now.textContent = at;
    const total = document.createElement("span");
    total.textContent = endless ? "" : `/ ${end}`;
    root.querySelector(".player-time").replaceChildren(now, " ", total);
  }

  // The buttons follow the sound, whoever changed it: a person, the browser or an answer of the server.
  function sync(media) {
    const [play, mute, volume] = ["play", "mute", "volume"].map((name) => part(rootOf(media), name));
    if (media.paused) swap(play, "player-pause", "player-play");
    else swap(play, "player-play", "player-pause");
    if (volume) {
      volume.value = media.muted ? 0 : media.volume * 100;
      volume.style.setProperty("--at", `${volume.value}%`);
    }
    if (!mute) return;
    if (media.muted) swap(mute, "volume", "volume-off");
    else swap(mute, "volume-off", "volume");
  }

  // Before the first play, one button over the picture is enough. When it fails, a sentence is.
  function reveal(media) {
    const root = rootOf(media);
    const first = part(root, "start");
    const failed = Boolean(media.error);
    const begun = !first || !media.paused || media.currentTime > 0;
    root.querySelector(".player-error").hidden = !failed;
    root.querySelector(".player-bar").hidden = failed || !begun;
    if (!first) return;
    const focused = first === document.activeElement;
    first.hidden = failed || begun;
    if (focused && begun) part(root, "play").focus();
  }

  // An iPhone leaves the volume to its own keys: what is asked here is not kept.
  function adjustable() {
    const probe = new Audio();
    probe.volume = 0.5;
    return probe.volume === 0.5;
  }

  function start(media) {
    const root = media.closest(".player");
    if ("ready" in root.dataset) return;
    root.dataset.ready = "";
    media.controls = false;
    const wave = root.querySelector(".player-wave > svg");
    wave?.after(wave.cloneNode(true));
    if (media.textTracks[0]) writeCaptions(media);
    const whole = part(root, "fullscreen");
    if (whole) whole.hidden = !document.fullscreenEnabled && !media.webkitEnterFullscreen;
    const volume = part(root, "volume");
    if (volume) volume.hidden = !adjustable();
    reveal(media);
    sync(media);
    show(media);
  }

  // Browsers cut a long caption on a phone, or lay the bar over it: it is written here instead.
  const silenced = new WeakSet();
  function writeCaptions(media) {
    const [track] = media.textTracks;
    const line = document.createElement("p");
    line.className = "player-captions";
    line.ariaHidden = "true";
    media.after(line);
    track.mode = "hidden";
    if (silenced.has(media)) part(rootOf(media), "captions")?.setAttribute("aria-pressed", false);
    writeCaption(line, track);
  }

  function writeCaption(line, track) {
    const text = document.createElement("span");
    text.textContent = [...(track.activeCues ?? [])].map((cue) => cue.getCueAsHTML().textContent).join("\n");
    line.replaceChildren(...(text.textContent ? [text] : []));
  }

  // Caught on the <track>, which an answer of the server may keep while it replaces the line.
  document.addEventListener(
    "cuechange",
    ({ target }) => {
      const line = rootOf(target)?.querySelector(".player-captions");
      if (line) writeCaption(line, target.track);
    },
    true,
  );

  const startAll = () => document.querySelectorAll(MEDIA).forEach(start);
  document.addEventListener("DOMContentLoaded", startAll);
  document.addEventListener("htmx:after:swap", startAll);

  // Media events do not bubble: they are caught on their way down.
  function on(names, act) {
    for (const name of names) {
      document.addEventListener(name, ({ target }) => target.matches?.(MEDIA) && rootOf(target) && act(target), true);
    }
  }
  const wait = (media, waits) => part(rootOf(media), "play").setAttribute("aria-busy", waits);

  on(["loadedmetadata", "durationchange", "timeupdate", "seeking"], show);
  // `emptied`: another file has taken the place of the one that played.
  on(["play", "pause", "volumechange", "emptied"], sync);
  on(["play", "loadedmetadata", "error"], reveal);
  on(["play"], (media) => {
    for (const other of document.querySelectorAll(MEDIA)) if (other !== media) other.pause();
    // The browser may have put back the speed chosen before a reload.
    media.playbackRate = rootOf(media).querySelector("select")?.value ?? 1;
  });
  on(["waiting"], (media) => wait(media, true));
  on(["playing", "canplay", "pause", "emptied", "error"], (media) => wait(media, false));

  const mediaOf = (control) => rootOf(control)?.querySelector(MEDIA);

  function toggle(media) {
    // Refused when the file cannot be read: the error is shown by its own event.
    if (media.paused) media.play().catch(() => {});
    else media.pause();
  }

  document.addEventListener("click", ({ target }) => {
    const button = target.closest?.("[data-player]");
    const media = button && mediaOf(button);
    if (!media) return;
    if (["play", "start"].includes(button.dataset.player)) toggle(media);
    if (button.dataset.player === "mute") media.muted = !media.muted;
    if (button.dataset.player === "captions") {
      const shown = button.getAttribute("aria-pressed") === "true";
      button.setAttribute("aria-pressed", !shown);
      if (shown) silenced.add(media);
      else silenced.delete(media);
    }
    if (button.dataset.player === "fullscreen") {
      if (document.fullscreenElement) document.exitFullscreen();
      else if (document.fullscreenEnabled) rootOf(media).requestFullscreen();
      // An iPhone only gives the whole screen to its own player.
      else media.webkitEnterFullscreen();
    }
  });

  // Down to nothing, the sound is cut: its button then gives back the volume from before the gesture.
  // A key held down is one gesture, though `change` comes at every step.
  let before = null;
  let held = false;
  document.addEventListener("keydown", () => (held = true), true);
  for (const name of ["keyup", "pointerdown"]) {
    document.addEventListener(name, () => {
      held = false;
      before = null;
    }, true);
  }
  function setVolume(media, volume) {
    before ??= media.volume;
    media.muted = volume === 0;
    media.volume = volume / 100 || before;
  }

  document.addEventListener("input", ({ target }) => {
    const media = target.type === "range" && mediaOf(target);
    if (!media) return;
    if (target.dataset.player === "volume") {
      setVolume(media, target.valueAsNumber);
      return;
    }
    media.currentTime = target.value;
    show(media);
  });

  document.addEventListener("change", ({ target }) => {
    if (target.dataset.player === "volume" && !held) before = null;
    const media = target.matches("select") && mediaOf(target);
    if (media) media.playbackRate = target.value;
  });

  document.addEventListener("keydown", (event) => {
    // The browser would move by a hundredth of the file: seconds here, minutes there.
    const step = { ArrowLeft: -5, ArrowDown: -5, ArrowRight: 5, ArrowUp: 5 }[event.key];
    const media = step && event.target.matches("[data-position]") && mediaOf(event.target);
    // With another key held, an arrow belongs to the browser: Alt and left go back.
    if (!media || event.altKey || event.ctrlKey || event.metaKey) return;
    event.preventDefault();
    media.currentTime = Math.min(Math.max(media.currentTime + step, 0), media.duration || 0);
  });

  // The bar over a picture leaves after three seconds without a move, never under the pointer or the keyboard.
  const timers = new WeakMap();
  // Not `:focus-visible`, which a list opened with the mouse matches too.
  let keyboard = false;
  document.addEventListener("keydown", () => (keyboard = true), true);
  document.addEventListener("pointerdown", () => (keyboard = false), true);
  // On a phone, the hover of a finger would stay after the touch.
  const hover = matchMedia("(hover: hover)");
  function wake(media) {
    if (!media.matches("video")) return;
    const root = rootOf(media);
    delete root.dataset.idle;
    clearTimeout(timers.get(media));
    const sleep = () => {
      const bar = root.querySelector(".player-bar");
      const used = (hover.matches && bar.matches(":hover")) || (keyboard && bar.contains(document.activeElement));
      if (used) wake(media);
      else if (!media.paused) root.dataset.idle = "";
    };
    timers.set(media, setTimeout(sleep, 3000));
  }
  on(["playing", "pause"], wake);

  // A touch on the bare picture brings the bar back, the next one pauses.
  let woken = false;
  document.addEventListener("pointerdown", ({ target, pointerType }) => {
    woken = pointerType === "touch" && rootOf(target)?.dataset.idle === "";
  });
  for (const name of ["pointermove", "pointerdown", "keydown", "focusin"]) {
    document.addEventListener(name, ({ target }) => {
      const media = mediaOf(target);
      if (media) wake(media);
    });
  }
  document.addEventListener("click", ({ target }) => {
    if (!woken && target.matches("video") && target.matches(MEDIA) && !target.controls) toggle(target);
  });

  document.addEventListener("fullscreenchange", () => {
    for (const button of document.querySelectorAll('[data-player="fullscreen"]')) {
      if (document.fullscreenElement?.contains(button)) swap(button, "maximize", "minimize");
      else swap(button, "minimize", "maximize");
    }
  });

  // The player of an iPhone only knows the captions of the browser.
  const nativeCaptions = (mode) => (media) => {
    if (part(rootOf(media), "captions")?.getAttribute("aria-pressed") === "true") media.textTracks[0].mode = mode;
  };
  on(["webkitbeginfullscreen"], nativeCaptions("showing"));
  on(["webkitendfullscreen"], nativeCaptions("hidden"));
})();

// Periods and dates. A period is two dates, set by shortcuts, by arrows, by hand or in a calendar drawn here;
// a shortcut may add hours. A date in a form shares this calendar.
(() => {
  const { min, max } = Math;
  const HOST = ":is(.period, .date)";
  const views = new WeakMap(); // For each of them: the last month shown, the day in focus, the first day chosen.

  const at = (year, month, day) => new Date(year, month, day);
  const monthOf = (date) => at(date.getFullYear(), date.getMonth(), 1);
  const endOfMonth = (date) => at(date.getFullYear(), date.getMonth() + 1, 0);
  // One month after the 31st of January is the last day of February.
  function move(date, months, days) {
    const month = at(date.getFullYear(), date.getMonth() + months, 1);
    return at(month.getFullYear(), month.getMonth(), min(date.getDate(), endOfMonth(month).getDate()) + days);
  }
  const read = (text) => (text ? at(...text.split("-").map((part, i) => part - (i === 1))) : null);
  const pad = (number) => String(number).padStart(2, "0");
  const write = (date) => (date ? `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}` : "");
  const format = (options) => new Intl.DateTimeFormat(locale(), options);
  const capital = (text) => text[0].toLocaleUpperCase() + text.slice(1);
  const monthName = (date) => capital(format({ month: "long", year: "numeric" }).format(date));

  const inputs = (period) => period.querySelectorAll('[type="date"]');
  const range = (period) => [...inputs(period)].map((input) => read(input.value));
  const isDate = (host) => host.matches(".date");
  const chosen = (host) => (isDate(host) ? read(inputOf(host).value) : range(host)[1]);
  const start = (host) => (isDate(host) ? read(inputOf(host).min) : null);
  const limit = (host) => read(isDate(host) ? inputOf(host).max : host.dataset.max);
  const isBefore = (date, first) => first !== null && date < first;
  const isAfter = (date, last) => last !== null && date > last;
  const isOutside = (host, date) => isBefore(date, start(host)) || isAfter(date, limit(host));
  function clamp(host, date) {
    if (isBefore(date, start(host))) return start(host);
    return isAfter(date, limit(host)) ? limit(host) : date;
  }

  // "13:00-14:00" when a shortcut has chosen hours, otherwise nothing.
  const hours = (period) => period.querySelector("[data-period-hours]")?.value ?? "";
  // In UTC, where every day has 24 hours: one of ours has 23 or 25 when the clocks change.
  const moment = (date, time) =>
    new Date(Date.UTC(date.getFullYear(), date.getMonth(), date.getDate(), ...time.split(":")));
  const dayOf = (moment) => at(moment.getUTCFullYear(), moment.getUTCMonth(), moment.getUTCDate());
  const moments = (dates, times) => times.split("-").map((time, i) => moment(dates[i], time));
  const clock = (moment) => moment.toISOString().slice(11, 16);
  const isChosen = (period, { dataset }) => {
    const [from, to] = range(period).map(write);
    return dataset.from === from && dataset.to === to && (dataset.hours ?? "") === hours(period);
  };

  // The number of whole months between two dates, or 0.
  function wholeMonths(from, to) {
    if (from.getDate() !== 1 || +to !== +endOfMonth(to)) return 0;
    return (to.getFullYear() - from.getFullYear()) * 12 + to.getMonth() - from.getMonth() + 1;
  }

  function name(period) {
    const [from, to] = range(period);
    for (const shortcut of period.querySelectorAll("[data-from]")) {
      if (isChosen(period, shortcut)) return shortcut.textContent;
    }
    if (hours(period)) {
      const minutes = format({ day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", timeZone: "UTC" });
      return minutes.formatRange(...moments([from, to], hours(period)));
    }
    const days = format({ day: "numeric", month: "short", year: "numeric" });
    if (!from || !to) return `${from ? days.format(from) : "…"} – ${to ? days.format(to) : "…"}`;
    const months = wholeMonths(from, to);
    if (months === 1) return monthName(from);
    if (months === 12 && from.getMonth() === 0) return String(from.getFullYear());
    return days.formatRange(from, to);
  }

  function setHours(period, times) {
    const input = period.querySelector("[data-period-hours]");
    if (input) input.value = times;
  }

  function fill(period, from, to, times = "") {
    const [first, last] = inputs(period);
    first.value = write(from);
    last.value = write(to);
    for (const input of [first, last]) if (texts.has(input)) rewrite(input);
    setHours(period, times);
  }

  let setting = false; // Tells the events sent here from a date typed by hand, which gives up the hours.

  function set(period, from, to, times) {
    fill(period, from, to, times);
    const [first] = inputs(period);
    setting = true;
    for (const type of ["input", "change"]) first.dispatchEvent(new Event(type, { bubbles: true }));
    setting = false;
  }

  function shift(period, way) {
    const [from, to] = range(period);
    if (hours(period)) {
      const [start, end] = moments([from, to], hours(period));
      const moved = [start, end].map((date) => new Date(+date + way * (end - start)));
      return set(period, ...moved.map(dayOf), moved.map(clock).join("-"));
    }
    const months = way * wholeMonths(from, to);
    if (months) return set(period, move(from, months, 0), endOfMonth(move(monthOf(to), months, 0)));
    const days = Math.round((to - from) / 864e5);
    let end = move(to, 0, way * (days + 1));
    if (isAfter(end, limit(period))) end = limit(period);
    set(period, move(end, 0, -days), end);
  }

  function element(tag, attributes, ...children) {
    const node = document.createElement(tag);
    for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
    node.append(...children);
    return node;
  }

  function monthTable(host, month) {
    const { focus } = views.get(host);
    const long = format({ weekday: "long", day: "numeric", month: "long", year: "numeric" });
    const today = write(new Date());

    const weekdays = [...Array(7).keys()].map((i) => {
      const date = at(2024, 0, firstDay() + i); // January 1, 2024 is a Monday.
      const label = { scope: "col", abbr: format({ weekday: "long" }).format(date) };
      return element("th", label, format({ weekday: "short" }).format(date).slice(0, 2));
    });
    const days = Array.from({ length: endOfMonth(month).getDate() }, (_, i) => {
      const date = move(month, 0, i);
      const day = element("button", { type: "button", "data-day": write(date), "aria-label": long.format(date) }, i + 1);
      day.tabIndex = +date === +focus ? 0 : -1;
      if (isOutside(host, date)) day.setAttribute("aria-disabled", "true");
      if (write(date) === today) day.setAttribute("aria-current", "date");
      return element("td", {}, day);
    });
    const cells = [...Array.from({ length: weekdayOf(month) }, () => element("td", {})), ...days];
    const weeks = [];
    while (cells.length) weeks.push(element("tr", {}, ...cells.splice(0, 7)));
    return element(
      "table",
      {},
      element("caption", {}, monthName(month)),
      element("thead", {}, element("tr", {}, ...weekdays)),
      element("tbody", {}, ...weeks),
    );
  }

  // The chosen days, or those between the first one and `over` while the second is awaited.
  function paint(host, over) {
    const { pending } = views.get(host);
    let [from, to] = isDate(host) ? [chosen(host), chosen(host)] : range(host);
    if (pending) [from, to] = [new Date(min(pending, over ?? pending)), new Date(max(pending, over ?? pending))];
    // This month runs to its last day, but the calendar stops with the days that can be chosen.
    if (to && isAfter(to, limit(host))) to = limit(host);
    for (const day of host.querySelectorAll("[data-day]")) {
      const date = read(day.dataset.day);
      const inside = from && to && date >= from && date <= to;
      const ends = inside ? [+date === +from && "first", +date === +to && "last"].filter(Boolean) : [];
      day.setAttribute("aria-pressed", ends.length > 0);
      if (inside) day.parentElement.dataset.in = ends.join(" ");
      else delete day.parentElement.dataset.in;
    }
  }

  // Two months for a period, one for a date.
  const firstMonth = (host) => move(views.get(host).month, isDate(host) ? 0 : -1, 0);

  function draw(host) {
    const calendar = host.querySelector(".calendar");
    const view = views.get(host);
    const first = firstMonth(host);
    if (view.focus < first || view.focus > endOfMonth(view.month)) view.focus = clamp(host, view.month);
    for (const table of calendar.querySelectorAll("table")) table.remove();
    if (!isDate(host)) calendar.append(monthTable(host, first));
    calendar.append(monthTable(host, view.month));
    const [previous, next] = calendar.querySelectorAll("[data-month-step]");
    previous.setAttribute("aria-disabled", isBefore(move(first, 0, -1), start(host)));
    next.setAttribute("aria-disabled", isAfter(move(view.month, 1, 0), limit(host)));
    paint(host);
  }

  function open(host) {
    const now = new Date();
    const today = at(now.getFullYear(), now.getMonth(), now.getDate());
    const focus = clamp(host, chosen(host) ?? (isDate(host) ? null : limit(host)) ?? today);
    views.set(host, { month: monthOf(focus), focus, pending: null });
    draw(host);
  }

  // The first day shows in the dates but is not a choice yet: nothing hears of it, and closing undoes it.
  function choose(period, date) {
    const view = views.get(period);
    const { pending } = view;
    view.focus = date;
    if (pending) set(period, new Date(min(pending, date)), new Date(max(pending, date)));
    else {
      view.before = [...range(period), hours(period)];
      view.pending = date;
      fill(period, date, null);
      refresh(period);
    }
    draw(period);
    focusDay(period);
  }

  function undo(period) {
    const { pending, before } = views.get(period);
    if (!pending) return;
    fill(period, ...before);
    refresh(period);
  }

  const focusDay = (host) => host.querySelector('[data-day][tabindex="0"]').focus();

  function pick(host, date) {
    inputOf(host).value = write(date);
    host.querySelector(".date-panel").hidePopover();
    for (const type of ["input", "change"]) inputOf(host).dispatchEvent(new Event(type, { bubbles: true }));
  }

  // The hours end with those of the shortcut, the days with the last one that can be chosen.
  function isLast(period, from, to) {
    const shortcut = period.querySelector("[data-hours]")?.dataset;
    if (hours(period) && shortcut) {
      const [, end] = moments([from, to], hours(period));
      return end >= moments([read(shortcut.from), read(shortcut.to)], shortcut.hours)[1];
    }
    const last = limit(period);
    return last !== null && to >= last;
  }

  function refresh(period) {
    const label = name(period);
    const value = period.querySelector(".period-value");
    if (value.textContent !== label) value.textContent = label;
    const [from, to] = range(period);
    for (const shortcut of period.querySelectorAll("[data-from]")) {
      shortcut.setAttribute("aria-pressed", isChosen(period, shortcut));
    }
    for (const arrow of period.querySelectorAll("[data-period-step]")) {
      const stuck = !from || !to || (arrow.dataset.periodStep === "1" && isLast(period, from, to));
      arrow.setAttribute("aria-disabled", stuck);
    }
  }

  // Dates typed by hand: neither the form nor htmx hears of a year half typed or of an end before the start.
  function check(event) {
    const { target } = event;
    const period = target.closest?.(".period");
    if (!period || target.type !== "date") return;
    const [first, last] = inputs(period);
    if (!setting) setHours(period, "");
    const wrong = Boolean(first.value && last.value && first.value > last.value);
    if (wrong) last.setAttribute("aria-invalid", "true");
    else last.removeAttribute("aria-invalid");
    const error = period.querySelector(".error > span");
    error.hidden = !wrong;
    last.setCustomValidity(wrong ? error.textContent : "");
    if (wrong || [first, last].some(({ value }) => value && value < "1000")) return event.stopPropagation();
    refresh(period);
    const view = views.get(period);
    if (!view) return;
    view.pending = null;
    paint(period);
  }

  const STEPS = {
    ArrowLeft: () => [0, -1],
    ArrowRight: () => [0, 1],
    ArrowUp: () => [0, -7],
    ArrowDown: () => [0, 7],
    Home: (weekday) => [0, -weekday],
    End: (weekday) => [0, 6 - weekday],
    PageUp: () => [-1, 0],
    PageDown: () => [1, 0],
  };

  document.addEventListener("input", check, true);
  document.addEventListener("change", check, true);

  document.addEventListener("click", ({ target }) => {
    const button = target.closest?.(`${HOST} button`);
    if (!button || button.ariaDisabled === "true") return;
    const host = button.closest(HOST);
    const { periodStep, monthStep, day, from, to, hours: times } = button.dataset;
    if (periodStep) shift(host, Number(periodStep));
    if (day) (isDate(host) ? pick : choose)(host, read(day));
    if (monthStep) {
      const view = views.get(host);
      view.month = move(view.month, Number(monthStep), 0);
      draw(host);
    }
    if (from !== undefined) {
      set(host, read(from), read(to), times);
      button.closest("[popover]").hidePopover();
    }
  });

  document.addEventListener("keydown", (event) => {
    const day = event.target.closest?.(".calendar [data-day]");
    if (!day || !STEPS[event.key]) return;
    event.preventDefault();
    const host = day.closest(HOST);
    const view = views.get(host);
    const date = read(day.dataset.day);
    view.focus = clamp(host, move(date, ...STEPS[event.key](weekdayOf(date))));
    // One month only shows on a phone: the one of the day in focus.
    const alone = !host.querySelector(".calendar table").checkVisibility();
    if (alone || view.focus > endOfMonth(view.month) || view.focus < firstMonth(host)) {
      view.month = monthOf(view.focus);
    }
    draw(host);
    if (view.pending) paint(host, view.focus);
    focusDay(host);
  });

  document.addEventListener("pointerover", ({ target }) => {
    const day = target.closest?.(".calendar [data-day]");
    const host = day?.closest(HOST);
    if (day && views.get(host).pending) paint(host, read(day.dataset.day));
  });

  // Before the panel shows, so that the calendar is in it from the first frame.
  document.addEventListener(
    "beforetoggle",
    ({ target, newState }) => {
      if (!target.matches(".period-panel, .date-panel")) return;
      const host = target.closest(HOST);
      if (newState === "open") open(host);
      else undo(host);
    },
    true,
  );

  // The calendar of a date is all its panel holds: the focus goes straight to the day.
  document.addEventListener(
    "toggle",
    ({ target, newState }) => {
      if (newState === "open" && target.matches(".date-panel")) focusDay(target.closest(".date"));
    },
    true,
  );

  const inputOf = (host) => host.querySelector('[type="date"]');

  // The day in words: a date misunderstood shows at once.
  function spell(host) {
    const words = host.querySelector(".date-words");
    const date = chosen(host);
    if (!date) return words.replaceChildren();
    const now = new Date();
    const distance = Math.round((date - at(now.getFullYear(), now.getMonth(), now.getDate())) / 864e5);
    const parts = [format({ weekday: "long", day: "numeric", month: "long" }).format(date)];
    if (Math.abs(distance) <= 60) {
      const relative = new Intl.RelativeTimeFormat(locale(), { numeric: "auto" });
      parts.push(`, ${relative.format(distance, "day")}`);
    }
    words.replaceChildren(...parts.map((part) => element("span", {}, part)));
  }

  /* The browser writes a date and an hour in the language of its menus, whatever the page. On a computer, a text field
     takes the place of its own, in the language of the page and for the country the browser is set to. The field of the
     browser stays under it, hidden: it holds what the form sends. A phone follows its own settings. */

  const precise = matchMedia("(pointer: fine)");
  const SOURCE = ':is(.date > [type="date"], .period-dates [type="date"], .input-time[type="time"])';
  const COPIED = ["disabled", "readonly", "required", "aria-invalid", "aria-describedby"];
  const texts = new WeakMap(); // For each field of the browser: the text field over it.
  const sources = new WeakMap(); // The other way round.
  let writing; // The text field being typed in: what it says is not to be written again.
  let heard; // The field whose new value the page got while it was typed, before the end of the typing.
  let held; // What had the focus before htmx changed the page.
  let ids = 0;

  const { locale } = brume;
  // From 1, Monday, to 7, Sunday. Chrome had a property before the method, Firefox had nothing before its version 153.
  function firstDay() {
    const language = new Intl.Locale(locale() ?? navigator.language);
    return (language.getWeekInfo?.() ?? language.weekInfo)?.firstDay ?? 1;
  }
  // The place of a day in its week, from 0 to 6.
  const weekdayOf = (date) => (date.getDay() - firstDay() + 7) % 7;
  const DIGITS = { calendar: "gregory", numberingSystem: "latn" };
  const numeric = (options) => new Intl.DateTimeFormat(locale(), { ...options, ...DIGITS });
  const days = () => numeric({ day: "2-digit", month: "2-digit", year: "numeric" });
  const LENGTHS = { day: 2, month: 2, year: 4 };

  // `read` gives the value the browser expects, or nothing when the text is not a date or an hour.
  const KINDS = {
    date: {
      // « jj/mm/aaaa »: the initial of each part, in the languages where they tell the parts apart.
      pattern() {
        const names = new Intl.DisplayNames(locale(), { type: "dateTimeField" });
        const initials = Object.keys(LENGTHS).map((type) => names.of(type)[0].toLowerCase());
        if (new Set(initials).size < 3 || !/^\p{Script=Latin}+$/u.test(initials.join(""))) return "";
        const letters = Object.fromEntries(Object.keys(LENGTHS).map((type, i) => [type, initials[i]]));
        const parts = days().formatToParts(new Date());
        return parts.map(({ type, value }) => letters[type]?.repeat(LENGTHS[type]) ?? value).join("");
      },
      show: (value) => (value ? days().format(read(value)) : ""),
      read(text) {
        const order = days().formatToParts(new Date()).flatMap(({ type }) => (LENGTHS[type] ? type : []));
        let numbers = text.match(/\d+/g) ?? [];
        if (/^\d{8}$/.test(text)) {
          let from = 0;
          numbers = order.map((type) => text.slice(from, (from += LENGTHS[type])));
        }
        if (numbers.length !== 3) return "";
        const types = numbers[0].length === 4 ? ["year", "month", "day"] : order;
        const { day, month, year } = Object.fromEntries(types.map((type, i) => [type, numbers[i]]));
        if (![2, 4].includes(year.length)) return "";
        const date = at(year.length === 2 ? 2000 + Number(year) : Number(year), month - 1, Number(day));
        return date.getMonth() === month - 1 && date.getDate() === Number(day) ? write(date) : "";
      },
    },
    time: {
      pattern: () => "hh:mm",
      show: (value) => value.replace(/^(\d\d:\d\d):00(\.0+)?$/, "$1"),
      read(text) {
        const parts = /^(\d{1,2})\s*[:h.]?\s*(?:(\d{2})(?::(\d{2}))?)?$/i.exec(text.trim()) ?? [];
        const [, hour, minute = "00", second] = parts;
        if (!(hour < 24 && minute < 60) || second > 59) return "";
        return `${pad(hour)}:${minute}${second ? `:${second}` : ""}`;
      },
    },
  };
  const kindOf = (source) => KINDS[source.type];

  // The browser cannot show what it refuses in a hidden field: the text field says it, in the words of the browser.
  function judge(source) {
    const text = texts.get(source);
    const unread = text.value.trim() && !source.value;
    const model = text.placeholder || kindOf(source).show(write(new Date()));
    text.setCustomValidity(unread ? model : source.validationMessage);
  }

  function rewrite(source) {
    texts.get(source).value = kindOf(source).show(source.value);
    judge(source);
  }

  function create(source) {
    // Copied by a script of the page together with its field: this one knows nothing of the copy.
    if (source.nextElementSibling?.matches(".date-text")) source.nextElementSibling.remove();
    const text = element("input", { type: "text", class: source.className, autocomplete: "off" });
    text.classList.remove("visually-hidden");
    text.classList.add("date-text");
    text.placeholder = kindOf(source).pattern();
    texts.set(source, text);
    sources.set(text, source);
    if (source.hasAttribute("form")) text.setAttribute("form", source.getAttribute("form"));
    rewrite(source);
    // The browser empties its own field of a value it cannot read: the one the server refused is in the attribute.
    if (!source.value && !kindOf(source).read(source.defaultValue)) text.value = source.defaultValue;
    watcher.observe(source, { attributeFilter: [...COPIED, "min", "max", "step"] });
  }

  // Also after a morph of htmx, which takes the text field away and undoes what is set here.
  function follow(source) {
    if (!texts.has(source)) create(source);
    const text = texts.get(source);
    if (source.nextElementSibling !== text) source.after(text);
    source.classList.add("visually-hidden");
    source.tabIndex = -1;
    source.ariaHidden = "true";
    for (const name of COPIED) {
      if (source.hasAttribute(name)) text.setAttribute(name, source.getAttribute(name));
      else text.removeAttribute(name);
    }
    for (const label of source.labels) label.id ||= `date-label-${++ids}`;
    text.setAttribute("aria-labelledby", [...source.labels].map(({ id }) => id).join(" "));
    // Something half typed says nothing yet, and stays.
    if (source.value && kindOf(source).read(text.value) !== source.value) rewrite(source);
    else judge(source);
  }

  const watcher = new MutationObserver((records) => new Set(records.map(({ target }) => target)).forEach(follow));

  function followAll() {
    const isShort = !numeric({ hour: "numeric" }).resolvedOptions().hour12;
    for (const source of document.querySelectorAll(SOURCE)) {
      if (precise.matches && (isShort || source.type === "date")) follow(source);
    }
    document.querySelectorAll(".date:has(> .date-words)").forEach(spell);
    if (sources.has(held) && document.activeElement === document.body) held.focus();
  }

  // The page hears of the hidden field only, and of a date once it is whole: « 20/01/20 » may be on its way to 2027.
  function type(event) {
    const { target: text } = event;
    const source = sources.get(text);
    if (!source) return;
    event.stopPropagation();
    const done = event.type === "change";
    const value = kindOf(source).read(text.value);
    let next = done || kindOf(source).show(value) === text.value ? value : "";
    // A period keeps its date until there is another: without one, its list would show everything for a moment.
    const kept = !next && text.value.trim() && source.closest(".period");
    if (kept) next = source.value;
    const changed = next !== source.value;
    source.value = next;
    if (done && (next || kept)) text.value = kindOf(source).show(next);
    judge(source);
    writing = source;
    if (changed) {
      heard = source;
      source.dispatchEvent(new Event("input", { bubbles: true }));
    }
    if (done) {
      if (!kept || heard === source) source.dispatchEvent(new Event("change", { bubbles: true }));
      heard = null;
    }
    writing = null;
  }

  // Capture: before what the page does of it.
  for (const name of ["input", "change"]) {
    document.addEventListener(name, type, true);
    document.addEventListener(
      name,
      ({ target }) => {
        if (texts.has(target) && target !== writing) rewrite(target);
        if (target.matches('.date > [type="date"]')) spell(target.parentElement);
      },
      true,
    );
  }

  // The label, a link or a script gives the focus to the field of the browser. Safari has no `focusin` for a date.
  document.addEventListener("focus", ({ target }) => texts.get(target)?.focus(), true);
  // Firefox follows a link to a date without giving it the focus.
  document.addEventListener("click", ({ target }) => {
    const link = target.closest?.('a[href^="#"]');
    const text = link && texts.get(document.getElementById(link.hash.slice(1)));
    if (text) setTimeout(() => text.focus());
  });
  document.addEventListener("invalid", (event) => texts.has(event.target) && event.preventDefault(), true);

  // A text that says nothing goes as it is, in the place of the empty value: the server refuses it and gives it back.
  document.addEventListener("formdata", ({ target, formData }) => {
    for (const source of target.elements) {
      const text = texts.get(source)?.value.trim();
      if (!text || source.value || !source.name || source.matches(":disabled")) continue;
      const values = formData.getAll(source.name);
      values[values.indexOf("")] = kindOf(source).read(text) || text;
      formData.delete(source.name);
      for (const value of values) formData.append(source.name, value);
    }
  });

  // The fields take their first values after this event.
  document.addEventListener("reset", () => setTimeout(followAll));

  document.addEventListener("click", (event) => {
    const host = event.target.closest?.(".date");
    if (!host) return;
    if (event.target.closest(".date-words")) inputOf(host).focus();
    // The phone has its own calendar.
    if (event.target.closest("[popovertarget]") && !texts.has(inputOf(host))) {
      event.preventDefault();
      inputOf(host).showPicker();
    }
  });

  const refreshAll = () => document.querySelectorAll(".period:has(.period-value)").forEach(refresh);
  addEventListener("pageshow", refreshAll);
  document.addEventListener("htmx:after:swap", refreshAll);

  document.addEventListener("DOMContentLoaded", followAll);
  addEventListener("pageshow", followAll);
  document.addEventListener("htmx:before:swap", () => (held = document.activeElement));
  document.addEventListener("htmx:after:swap", followAll);
})();

// A choice between views already in the page: the parts of the others hide.
(() => {
  function show(choice) {
    const chosen = choice.querySelector(":checked")?.value;
    const views = document.getElementById(choice.dataset.views)?.querySelectorAll("[data-view]") ?? [];
    for (const part of views) part.hidden = part.dataset.view !== chosen;
  }

  document.addEventListener("change", ({ target }) => {
    const choice = target.closest("[data-views]");
    if (choice) show(choice);
  });

  const showAll = () => document.querySelectorAll("[data-views]").forEach(show);
  document.addEventListener("reset", () => setTimeout(showAll));
  addEventListener("pageshow", showAll);
  document.addEventListener("htmx:after:swap", showAll);
})();

// Two views of the same thing: the line between them follows the slider.
(() => {
  const VIEWS = ".compare > input";
  const slide = (input) => input.parentElement.style.setProperty("--split", input.value);

  function showAll() {
    for (const input of document.querySelectorAll(VIEWS)) {
      input.hidden = false;
      slide(input);
    }
  }

  document.addEventListener("input", ({ target }) => target.matches(VIEWS) && slide(target));
  // A finger that lands on it to scroll the page moves the line too: it goes back.
  let before;
  document.addEventListener("pointerdown", ({ target }) => target.matches(VIEWS) && (before = target.value));
  document.addEventListener("pointercancel", ({ target }) => {
    if (!target.matches(VIEWS)) return;
    target.value = before;
    slide(target);
  });
  document.addEventListener("DOMContentLoaded", showAll);
  // After a return with the Back button, the browser gives the slider its last place.
  addEventListener("pageshow", showAll);
  document.addEventListener("htmx:after:swap", showAll);
})();

// A screen of a reel that shows by its edge only is in view for the browser, which leaves it there with the focus.
document.addEventListener("focusin", ({ target }) => {
  if (target.matches(".reel a:focus-visible")) target.parentElement.scrollIntoView({ block: "nearest", inline: "start" });
});

// The main color comes with its logo: for the page, or for a screen that it previews.
(() => {
  const KEY = "brume-accent";
  const SWITCH = "[data-accent-switch]";
  // Shown in a preview: the page around it gives the color.
  const frame = window.frameElement;
  const previewed = frame?.matches(".preview > iframe");
  const live = !previewed && frame?.inert;
  const TOOLS = "[data-preview]";
  const root = document.documentElement;
  const frameOf = (tools) => document.getElementById(tools.dataset.preview);
  const chosen = (tools, name) => tools.querySelector(`[data-preview-${name}] :checked`);

  function wear(place, accent, logo) {
    if (place.documentElement.dataset.accent !== accent) place.documentElement.dataset.accent = accent;
    // Around a live screen, the page may show no logo.
    if (!logo) return;
    for (const image of place.querySelectorAll(".brand img, .page-footer > div:last-child > p > img[alt=''], .page-art image, .so-far > header > img")) {
      // Not in a part that has a color of its own.
      if (image.closest("[data-accent]") !== place.documentElement) continue;
      // In a drawing, the logo is an image of the SVG.
      const address = image.matches("img") ? "src" : "href";
      if (image.getAttribute(address) !== logo) image.setAttribute(address, logo);
    }
    // The .ico beside it serves the browsers that do not read an SVG.
    const tab = place.querySelector('link[rel="icon"]:not([href$=".ico"])');
    if (tab && tab.href !== logo) tab.href = logo;
  }

  // The address of the logo goes with the name: the page needs it before it has read the options.
  function stored() {
    if (previewed) return null;
    // A live screen has the color of the page around it, unless it keeps the one of its own logo.
    if (frame?.dataset.accent) return { accent: frame.dataset.accent, logo: new URL(frame.dataset.logo, parent.document.baseURI).href };
    if (live) {
      const { accent } = parent.document.documentElement.dataset;
      const logo = parent.document.querySelector(".brand img")?.src;
      return accent ? { accent, logo } : null;
    }
    try {
      const [accent, logo] = (localStorage.getItem(KEY) ?? "").split(" ");
      return /^[a-z]+$/.test(accent) && logo ? { accent, logo } : null;
    } catch {
      return null;
    }
  }

  function show() {
    for (const control of document.querySelectorAll(SWITCH)) {
      // A page that names no color keeps the option that its HTML chose.
      if (root.dataset.accent) for (const radio of control.querySelectorAll("input")) radio.checked = radio.value === root.dataset.accent;
      control.hidden = false;
    }
    // In a sky, the chosen cloud is the one of the logo.
    const near = document.querySelector(".sky-clouds :checked + img");
    if (near) for (const cloud of document.querySelectorAll(".sky-cloud")) cloud.src = near.src;
  }

  function follow() {
    const last = stored();
    if (last) wear(document, last.accent, last.logo);
    show();
  }

  if (stored()) {
    // With the page as it is read, so that nothing changes under the eyes.
    const reading = new MutationObserver(() => wear(document, stored().accent, stored().logo));
    reading.observe(document, { childList: true, subtree: true });
    document.addEventListener("DOMContentLoaded", () => reading.disconnect());
  }

  document.addEventListener("change", ({ target }) => {
    if (!target.closest(SWITCH)) return;
    // The cloud of a sky is not the logo: its option says where the logo is.
    const logo = target.dataset.logo ? new URL(target.dataset.logo, document.baseURI).href : target.closest("label").querySelector("img").src;
    wear(document, target.value, logo);
    show();
    if (previewed) return;
    try {
      localStorage.setItem(KEY, `${target.value} ${logo}`);
    } catch {}
  });
  document.addEventListener("DOMContentLoaded", follow);
  document.addEventListener("htmx:after:swap", follow);
  addEventListener("pageshow", follow);
  if (live) new MutationObserver(follow).observe(parent.document.documentElement, { attributeFilter: ["data-accent"] });
  else addEventListener("storage", follow);

  /* The preview of a whole screen: its page, its width, its theme and its color. */

  function dress(tools) {
    const frame = frameOf(tools);
    if (!frame) return;
    const width = chosen(tools, "width")?.value;
    if (width) frame.width = width;
    else frame.removeAttribute("width");

    const accent = chosen(tools, "accent");
    const logo = accent?.closest("label").querySelector("img");
    if (accent) {
      const button = tools.querySelector("[data-preview-accent] > button");
      button.querySelector("img").src = logo.src;
      button.querySelector("span:not(.visually-hidden)").textContent = accent.closest("label").textContent.trim();
    }

    const screen = frame.contentDocument?.documentElement;
    if (!screen) return;
    const theme = chosen(tools, "theme")?.value ?? "auto";
    const next = theme === "auto" ? root.dataset.theme : theme;
    if (next) screen.dataset.theme = next;
    else delete screen.dataset.theme;
    if (accent) wear(frame.contentDocument, accent.value, logo.src);
  }

  const dressAll = () => document.querySelectorAll(TOOLS).forEach(dress);

  document.addEventListener("change", ({ target }) => {
    const tools = target.closest(TOOLS);
    if (!tools) return;
    // In the place of the last one: the Back button leaves the page, not the choice.
    if (target.matches("[data-preview-page]")) frameOf(tools).contentWindow.location.replace(new URL(target.value, document.baseURI));
    else dress(tools);
  });

  // Capture: this event does not bubble. A link inside the screen loads a page too.
  document.addEventListener(
    "load",
    ({ target }) => {
      const tools = target.id && document.querySelector(`[data-preview="${CSS.escape(target.id)}"]`);
      if (!tools) return;
      const pages = tools.querySelector("[data-preview-page]");
      const page = [...(pages?.options ?? [])].find(({ value }) => new URL(value, document.baseURI).pathname === target.contentWindow.location.pathname);
      if (page) pages.value = page.value;
      dress(tools);
    },
    true,
  );
  document.addEventListener("DOMContentLoaded", dressAll);
  addEventListener("pageshow", dressAll);
  document.addEventListener("htmx:after:swap", dressAll);
  // The theme of the page around has changed.
  new MutationObserver(dressAll).observe(root, { attributeFilter: ["data-theme"] });
})();

// Filters: the button of each one says what is chosen. A drawer gathers them all; a bar lets experts type them.
(() => {
  const CHOICES = '[type="checkbox"], [type="radio"]';
  const parts = new WeakMap(); // While the drawer is open: where the fields of each filter are.
  const bars = new WeakMap();
  const totals = new WeakMap(); // What the count of a list says before any filter.

  const plain = (text) => text.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
  const filtersOf = (form) => [...form.querySelectorAll(".filter")];
  const nameOf = (filter) => filter.querySelector(".filter-name").textContent;
  const valueOf = (filter) => filter.querySelector(".filter-value").textContent;
  const fieldsOf = (filter) => [...(parts.get(filter) ?? filter.querySelector(".panel")).querySelectorAll("[name]")];

  // The text of a choice, without the number that follows it.
  const labelOf = (input) =>
    [...input.closest("label").childNodes]
      .filter((node) => node.nodeType === Node.TEXT_NODE)
      .map((node) => node.data)
      .join("")
      .trim();

  function rangeText(filter, min, max) {
    const { between, from, upTo, currency, unit } = filter.dataset;
    const text = min && max ? between : min ? from : upTo;
    const number = (value) => brume.write(filter, { currency, unit }, value);
    return text.replace("{min}", number(min)).replace("{max}", number(max));
  }

  // The reason waits for the end of the typing: 2 comes before 20.
  function checkRange(range, typing) {
    const [first, last] = range.querySelectorAll("input");
    const wrong = Boolean(first.value && last.value && Number(first.value) > Number(last.value));
    const error = range.parentElement.querySelector(".error > span");
    last.setCustomValidity(wrong ? error.textContent : "");
    if (typing && wrong) return wrong;
    error.hidden = !wrong;
    if (wrong) last.setAttribute("aria-invalid", "true");
    else last.removeAttribute("aria-invalid");
    return wrong;
  }

  function summary(filter) {
    const fields = fieldsOf(filter);
    if (!fields.length) return "";
    if (fields[0].matches(CHOICES)) {
      const chosen = fields.filter((input) => input.checked).map(labelOf);
      return chosen.length > 2 ? `${chosen[0]} +${chosen.length - 1}` : chosen.join(", ");
    }
    const [first, second] = fields.map((input) => input.value);
    return second === undefined || !(first || second) ? first : rangeText(filter, first, second);
  }

  function refresh(form) {
    const filters = filtersOf(form);
    for (const filter of filters) {
      const text = summary(filter);
      for (const place of [filter.querySelector(".filter-value"), parts.get(filter)?.querySelector(".drawer-value")]) {
        if (place && place.textContent !== text) place.textContent = text;
      }
    }
    const count = form.querySelector(".filters-count");
    if (count) count.textContent = filters.filter(valueOf).length || "";
    const bar = form.querySelector(".query");
    if (bar) draw(barOf(bar));
    if (form.dataset.filters) sift(form);
  }

  // What a preview holds is a sample: it says nothing of the item.
  const textOf = (node) =>
    node.nodeType === Node.TEXT_NODE
      ? node.data
      : node.ariaHidden === "true"
        ? ""
        : [...node.childNodes].map(textOf).join("");

  // A list already in the page: what does not match hides.
  function sift(form) {
    const list = document.getElementById(form.dataset.filters);
    if (!list) return;
    const words = plain(form.querySelector(".filters-search input")?.value ?? "").split(/\s+/);
    const inputs = filtersOf(form).flatMap(fieldsOf).filter((input) => input.matches(CHOICES) && input.value);
    const chosen = Map.groupBy(inputs.filter((input) => input.checked), (input) => input.name);
    const holds = (item, { name, value }) => item.getAttribute(`data-${name}`) === value;
    const items = [...list.querySelectorAll("[data-words]")];
    const found = items.filter((item) => {
      const text = plain(`${textOf(item)} ${item.dataset.words}`);
      return words.every((word) => text.includes(word));
    });
    // Without the filter of that name, for the numbers beside its own values.
    const kept = (except) =>
      found.filter((item) => [...chosen].every(([name, any]) => name === except || any.some((input) => holds(item, input))));

    const shown = new Set(kept());
    for (const item of items) item.hidden = !shown.has(item);
    for (const group of list.querySelectorAll("[data-filters-group]")) {
      group.hidden = !group.querySelector("[data-words]:not([hidden])");
    }
    for (const [name, values] of Map.groupBy(inputs, (input) => input.name)) {
      const left = kept(name);
      for (const input of values) {
        const number = input.closest("label").querySelector(".check-count");
        if (number) number.textContent = left.filter((item) => holds(item, input)).length;
      }
    }
    const none = list.querySelector("[data-filters-none]");
    if (none) none.hidden = shown.size > 0;
    const count = list.querySelector("[data-filters-shown]");
    if (count) tally(count, shown.size, items.length);
  }

  // Any other text than the last one written here is a new total, from the server.
  function tally(count, shown, total) {
    const last = totals.get(count);
    const whole = last?.written === count.textContent ? last.whole : count.textContent;
    const part = count.dataset.filtersShown.replace("{shown}", shown).replace("{total}", total);
    const written = shown === total ? whole : part;
    if (count.textContent !== written) count.textContent = written;
    totals.set(count, { whole, written });
  }

  // As if by hand, for the form, for htmx and for the text of the button.
  function tell(input) {
    for (const type of ["input", "change"]) input.dispatchEvent(new Event(type, { bubbles: true }));
  }

  function clear(filters) {
    const filled = filters.flatMap(fieldsOf).filter((input) => (input.matches(CHOICES) ? input.checked : input.value));
    for (const input of filled) {
      if (input.matches(CHOICES)) input.checked = false;
      else input.value = "";
    }
    for (const input of filled) {
      const range = input.closest(".filter-range");
      if (range) checkRange(range);
    }
    if (filled.length) tell(filled[0]);
  }

  /* The drawer borrows the fields of the panels: each one exists, and is sent, once. */

  function openDrawer(form) {
    const drawer = form.querySelector(".drawer");
    for (const filter of filtersOf(form)) {
      const part = document.createElement("details");
      const title = document.createElement("summary");
      const value = document.createElement("span");
      value.className = "drawer-value";
      title.append(nameOf(filter), value, filter.querySelector("[popovertarget] > .icon:last-child").cloneNode(true));
      part.open = valueOf(filter) !== "";
      part.append(title, ...filter.querySelector(".panel").childNodes);
      drawer.querySelector(".drawer-body").append(part);
      parts.set(filter, part);
    }
    refresh(form);
    drawer.showModal();
  }

  function emptyDrawer(form) {
    for (const filter of filtersOf(form)) {
      const part = parts.get(filter);
      if (!part) continue;
      part.querySelector("summary").remove();
      filter.querySelector(".panel").append(...part.childNodes);
      part.remove();
      parts.delete(filter);
    }
  }

  function find(input) {
    const place = input.parentElement;
    const labels = [...place.querySelectorAll("label")];
    for (const label of labels) {
      label.hidden = !plain(labelOf(label.querySelector("input"))).includes(plain(input.value.trim()));
    }
    place.querySelector(".filter-none").hidden = labels.some((label) => !label.hidden);
  }

  /* The bar: `editing` is the filter whose values are listed, `current` the option in focus. */

  function barOf(element) {
    const query = element.closest(".filters .query");
    if (query && !bars.has(query)) {
      const input = query.querySelector('[role="combobox"]');
      const list = query.querySelector('[role="listbox"]');
      const { placeholder } = input;
      const { title } = list.dataset;
      bars.set(query, { query, input, list, title, placeholder, editing: null, items: [], current: -1 });
    }
    return bars.get(query);
  }

  // What a person types, « <1,250 » or « >€50 », as « <1250 » and « >50 ». The same comma starts the thousands in English
  // and the decimals in French: it depends on the page, and on the three digits that follow the thousands.
  function unformat(text, filter) {
    const { currency } = filter.dataset;
    const format = new Intl.NumberFormat(brume.locale(filter), currency ? { style: "currency", currency } : {});
    const { group, currency: symbol } = Object.fromEntries(format.formatToParts(12345.6).map(({ type, value }) => [type, value]));
    let typed = text.toUpperCase();
    if (currency) typed = typed.replaceAll(currency.toUpperCase(), "").replaceAll(symbol.toUpperCase(), "");
    typed = typed.replace(/[\s'’\p{Sc}]/gu, "");
    if (group === "," || group === ".") {
      // By three digits, or by two before the last three, as in India: « 12,34,567 ».
      const thousands = new RegExp(`(?<![\\d${group}])[1-9]\\d{0,2}(\\${group}\\d{2,3})*\\${group}\\d{3}(?![\\d${group}])`, "g");
      typed = typed.replace(thousands, (number) => number.replaceAll(group, ""));
    }
    return typed.replaceAll(",", ".");
  }

  // « >50 », « <50 », « 50-200 », or « 50 », which may mean either end.
  function ranges(text, filter) {
    const typed = unformat(text, filter);
    const number = "(\\d+(?:\\.\\d+)?)";
    const [, sign, first, second] = typed.match(new RegExp(`^([<>]?)${number}(?:[-–]${number})?\\D?$`)) ?? [];
    if (!first) return [];
    if (second) return [[first, second].sort((a, b) => a - b)];
    if (sign) return [sign === ">" ? [first, ""] : ["", first]];
    return [
      [first, ""],
      ["", first],
    ];
  }

  function suggest({ query, input, editing }) {
    const text = input.value.trim();
    const filters = editing ? [editing] : [...query.querySelectorAll(".filter")];
    if (!text && !editing) return filters.map((filter) => ({ filter }));
    const values = [];
    const names = [];
    const texts = [];
    for (const filter of filters) {
      const fields = fieldsOf(filter);
      if (!editing && plain(nameOf(filter)).startsWith(plain(text))) names.push({ filter });
      if (!fields.length) continue;
      if (fields[0].matches(CHOICES)) {
        const found = fields.filter((field) => plain(labelOf(field)).includes(plain(text)));
        values.push(...found.map((field) => ({ filter, field })));
      } else if (fields.length === 2) {
        values.unshift(...ranges(text, filter).map((typed) => ({ filter, typed, label: rangeText(filter, ...typed) })));
      } else if (text) {
        texts.push({ filter, typed: [text], label: text });
      }
    }
    return [...names, ...(editing ? values : values.slice(0, 7)), ...texts];
  }

  function option({ list, editing, current }, { filter, field, label }, i) {
    const row = document.createElement("div");
    row.id = `${list.id}-${i}`;
    row.role = "option";
    row.dataset.option = i;
    row.ariaSelected = Boolean(field?.checked);
    row.classList.toggle("is-current", i === current);
    const mark = field ? document.createElement("span") : filter.querySelector(".filter-icon")?.cloneNode(true);
    if (mark) row.append(mark);
    if (field) mark.className = "query-tick";

    const text = label ?? (field ? labelOf(field) : nameOf(filter));
    if ((field || label) && !editing) {
      const name = document.createElement("span");
      name.className = "muted";
      name.textContent = `${nameOf(filter)}${filter.matches(":lang(fr)") ? "\u00a0" : ""}:`;
      row.append(name, " ");
    }
    row.append(text);
    const count = field?.closest("label").querySelector(".check-count");
    if (count) row.append(count.cloneNode(true));
    return row;
  }

  function draw(bar) {
    const { query, input, list, editing, title, placeholder } = bar;
    for (const filter of query.querySelectorAll(".filter")) filter.toggleAttribute("data-editing", filter === editing);
    bar.items = suggest(bar);
    bar.current = Math.min(bar.current, bar.items.length - 1);
    if (editing) list.dataset.title = nameOf(editing);
    else list.dataset.title = input.value.trim() ? "" : title;
    input.placeholder = editing ? (editing.dataset.hint ?? "") : placeholder;
    list.replaceChildren(...bar.items.map((item, i) => option(bar, item, i)));
    input.ariaExpanded = !list.hidden && bar.items.length > 0;
    if (bar.current < 0 || list.hidden) input.removeAttribute("aria-activedescendant");
    else input.setAttribute("aria-activedescendant", `${list.id}-${bar.current}`);
  }

  function show(bar) {
    bar.list.hidden = false;
    draw(bar);
  }

  function hide(bar) {
    if (bar.list.hidden) return;
    bar.list.hidden = true;
    bar.input.value = "";
    bar.editing = null;
    bar.current = -1;
    draw(bar);
    // Like a panel: a form that goes by itself was waiting for it.
    bar.list.dispatchEvent(new Event("close"));
  }

  function edit(bar, filter) {
    bar.editing = filter;
    bar.current = 0;
    bar.input.value = "";
    bar.input.focus();
    show(bar);
  }

  function choose(bar, { filter, field, typed }) {
    if (!field && !typed) return edit(bar, filter);
    bar.input.value = "";
    // Several values can follow each other; the rest is chosen once.
    if (bar.editing && field?.type !== "checkbox") bar.editing = null;
    if (!bar.editing) bar.current = -1;
    if (typed) {
      const fields = fieldsOf(filter);
      fields.forEach((input, i) => (input.value = typed[i]));
      return tell(fields[0]);
    }
    field.checked = !field.checked;
    tell(field);
  }

  const KEYS = {
    ArrowDown: (bar) => (bar.current + 1) % bar.items.length,
    ArrowUp: (bar) => (Math.max(bar.current, 0) || bar.items.length) - 1,
  };

  function press(bar, event) {
    const { key } = event;
    if (KEYS[key]) {
      event.preventDefault();
      if (bar.list.hidden) return show(bar);
      if (!bar.items.length) return;
      bar.current = KEYS[key](bar);
      draw(bar);
      bar.list.children[bar.current].scrollIntoView({ block: "nearest" });
    } else if (key === "Enter" && !bar.list.hidden) {
      // Nothing typed, nothing in focus: the form goes.
      if (!bar.input.value && bar.current < 0) return;
      event.preventDefault();
      if (bar.items[bar.current]) choose(bar, bar.items[bar.current]);
    } else if (key === "Escape" && !bar.list.hidden) {
      event.preventDefault();
      hide(bar);
    } else if (key === "Backspace" && !bar.input.value) {
      const last = bar.editing ?? [...bar.query.querySelectorAll(".filter")].findLast(valueOf);
      bar.editing = null;
      if (last && valueOf(last)) clear([last]);
      else draw(bar);
    }
  }

  for (const type of ["input", "change"]) {
    document.addEventListener(
      type,
      (event) => {
        const range = event.target.closest?.(".filter-range");
        if (range && checkRange(range, type === "input")) event.stopPropagation();
      },
      true,
    );
  }

  // When a panel closes on a filter it has emptied, the button that opened it is no longer there.
  document.addEventListener(
    "toggle",
    ({ target, newState }) => {
      if (newState !== "closed" || !target.matches(".filters .filter > .panel")) return;
      const { activeElement } = document;
      const filter = target.parentElement;
      if (filter.checkVisibility() || (activeElement !== document.body && !filter.contains(activeElement))) return;
      target.closest(".filters").querySelector("[data-filters-all]")?.focus();
    },
    true,
  );

  // What is typed to find a value is not a choice: neither the form nor htmx hears of it.
  document.addEventListener(
    "input",
    (event) => {
      const { target } = event;
      if (target.matches("[data-filter-find]")) find(target);
      else if (target.matches('.query > [role="combobox"]')) {
        const bar = barOf(target);
        bar.current = target.value ? 0 : -1;
        show(bar);
      } else return;
      event.stopPropagation();
    },
    true,
  );

  document.addEventListener("input", ({ target }) => {
    if (target.form?.matches(".filters")) refresh(target.form);
  });

  document.addEventListener("keydown", (event) => {
    const { target } = event;
    if (event.key === "Enter" && target.matches?.("[data-filter-find]")) event.preventDefault();
    if (target.matches?.('.query > [role="combobox"]')) press(barOf(target), event);
  });

  document.addEventListener("click", (event) => {
    const { target } = event;
    const form = target.closest?.(".filters");
    if (!form) return;
    const bar = barOf(target);
    const filter = target.closest(".filter");
    const row = target.closest("[data-option]");

    if (target.closest("[data-filter-clear]")) {
      if (bar?.editing === filter) bar.editing = null;
      clear([filter]);
      const next = [filter.querySelector("[popovertarget]"), form.querySelector("[data-filters-all]")];
      (bar?.input ?? next.find((button) => button?.checkVisibility()))?.focus();
    } else if (row) {
      choose(bar, bar.items[row.dataset.option]);
    } else if (bar && target.closest(".filter > [popovertarget]")) {
      event.preventDefault();
      edit(bar, filter);
    } else if (bar && !target.closest(".panel")) {
      bar.input.focus();
      show(bar);
    }
    if (target.closest("[data-filters-all]")) openDrawer(form);
    if (target.closest("[data-filters-clear]")) clear(filtersOf(form));
    if (target.closest("[data-filters-close]") || target.matches(".drawer")) form.querySelector(".drawer").close();
  });

  // The focus stays in the field while the rest of the bar is pressed.
  document.addEventListener("mousedown", (event) => {
    const { target } = event;
    if (target.closest?.(".filters .query") && !target.closest('[role="combobox"], [popover]')) event.preventDefault();
  });

  document.addEventListener("focusin", ({ target }) => {
    if (target.matches('.query > [role="combobox"]')) show(barOf(target));
  });

  document.addEventListener("focusout", ({ target, relatedTarget }) => {
    const bar = target.closest && barOf(target);
    // Another window took the focus: the field is still the active element, and nothing is over.
    if (bar && !bar.query.contains(relatedTarget) && document.activeElement !== target) hide(bar);
  });

  // On the window, to give the fields back before a form that goes by itself hears of it.
  // Browsers do not agree on which of the two events comes first.
  for (const type of ["toggle", "close"]) {
    addEventListener(
      type,
      ({ target }) => {
        if (target.matches?.(".filters .drawer:not([open])")) emptyDrawer(target.closest("form"));
      },
      true,
    );
  }

  // The fields take their first values after this event. A button that goes with the empty state hands the focus over.
  document.addEventListener("reset", ({ target }) => {
    if (!target.matches(".filters[data-filters]")) return;
    const byKeyboard = document.activeElement.matches('[type="reset"]:focus-visible');
    setTimeout(() => {
      target.querySelectorAll("[data-filter-find]").forEach(find);
      refresh(target);
      if (byKeyboard) target.querySelector(".filters-search input")?.focus();
    });
  });

  // Sent with Enter: what was open has served.
  document.addEventListener("submit", (event) => {
    const { target } = event;
    if (!target.matches(".filters")) return;
    if (target.dataset.filters) event.preventDefault();
    for (const panel of target.querySelectorAll(":popover-open")) panel.hidePopover();
    target.querySelector(".drawer[open]")?.close();
    if (bars.has(target.querySelector(".query"))) hide(bars.get(target.querySelector(".query")));
  });

  const refreshAll = () => document.querySelectorAll(".filters").forEach(refresh);
  addEventListener("pageshow", refreshAll);
  document.addEventListener("htmx:after:swap", refreshAll);
})();
