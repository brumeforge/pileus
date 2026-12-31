// Charts of Brume, for the pages that have some. Each one is drawn from the table or the list that the page already
// holds: without this file, that is what is read.
(() => {
  const { ceil, floor, max, min, round } = Math;
  // French puts a space before a colon and a semicolon.
  const space = document.documentElement.matches(":lang(fr)") ? "\u00a0" : "";

  function fill(node, attributes, children) {
    for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
    node.append(...children);
    return node;
  }
  const html = (name, attributes = {}, ...children) => fill(document.createElement(name), attributes, children);
  const svg = (name, attributes = {}, ...children) =>
    fill(document.createElementNS("http://www.w3.org/2000/svg", name), attributes, children);

  const between = (value, low, high) => max(low, min(value, high));

  // ---- Reading a place, with a pointer or with the arrow keys.

  // For each drawing: `draw`, its `tip`, the `place` read last, and `reader`, renewed each time it is drawn:
  // { count, at(x, y), say(i), show(i), hide(), follow(i), columns, dated }.
  const plots = new WeakMap();

  function surface(name, draw) {
    const tip = html("div", { class: "plot-tip", hidden: "" });
    const plot = html("div", { class: "plot", tabindex: 0, role: "slider", "aria-label": name, "aria-valuemin": 0 }, tip);
    plots.set(plot, { draw, tip });
    resizes.observe(plot);
    return plot;
  }

  // The values shown over the old drawing go with it, unless the keyboard is reading them.
  function redraw(plot) {
    const { draw, tip } = plots.get(plot);
    tip.hidden = true;
    draw(plot);
    if (plot.matches(":focus-visible")) show(plot);
  }

  function canvas(plot) {
    plot.querySelector("svg")?.remove();
    const root = svg("svg", { width: plot.clientWidth, height: plot.clientHeight, "aria-hidden": "true" });
    plot.prepend(root);
    return root;
  }

  function setReader(plot, reader) {
    const state = plots.get(plot);
    state.reader = reader;
    state.place = min(state.place ?? Infinity, reader.count - 1);
    plot.setAttribute("aria-valuemax", reader.count - 1);
    tell(plot);
  }

  function tell(plot) {
    const { place, reader } = plots.get(plot);
    plot.setAttribute("aria-valuenow", place);
    plot.setAttribute("aria-valuetext", reader.say(place));
  }

  // Charts of the same moments are read together.
  function mirror(plot, action) {
    const { dated, count } = plots.get(plot).reader;
    if (!dated) return;
    for (const other of plot.closest("[data-chart-together]")?.querySelectorAll(".plot") ?? []) {
      const reader = plots.get(other)?.reader;
      if (other !== plot && other.clientWidth && reader?.dated && reader.count === count) action(other);
    }
  }

  function light(plot, i) {
    const { reader } = plots.get(plot);
    reader.hide();
    reader.show(i);
  }

  function unlight(plot) {
    const { reader, tip } = plots.get(plot);
    reader.hide();
    tip.hidden = true;
  }

  function show(plot, i = plots.get(plot).place) {
    plots.get(plot).place = i;
    tell(plot);
    light(plot, i);
    mirror(plot, (other) => light(other, i));
  }

  function leave(plot) {
    unlight(plot);
    mirror(plot, unlight);
  }

  const plotOf = ({ target }) => target.closest?.(".plot");
  function under(plot, event) {
    const box = plot.getBoundingClientRect();
    return plots.get(plot).reader.at(event.clientX - box.left, event.clientY - box.top);
  }

  let touched = null; // The drawing that a finger reads: it keeps its values until another place is touched.

  for (const type of ["pointerdown", "pointermove"]) {
    document.addEventListener(type, (event) => {
      const plot = plotOf(event);
      if (type === "pointerdown") {
        if (touched && touched !== plot) leave(touched);
        touched = event.pointerType === "mouse" ? null : plot;
      }
      if (!plot) return;
      const i = under(plot, event);
      if (i === null) leave(plot);
      else show(plot, i);
    });
  }

  document.addEventListener("pointerout", (event) => {
    const plot = plotOf(event);
    if (!plot || plot === touched || plot.contains(event.relatedTarget)) return;
    if (plot.matches(":focus-visible")) show(plot);
    else leave(plot);
  });

  document.addEventListener("focusin", (event) => {
    const plot = plotOf(event);
    if (plot?.matches(":focus-visible")) show(plot);
  });

  document.addEventListener("focusout", (event) => {
    const plot = plotOf(event);
    if (plot && plot !== touched) leave(plot);
  });

  document.addEventListener("keydown", (event) => {
    const plot = plotOf(event);
    // With another key held, an arrow belongs to the browser: Alt and left go back.
    if (!plot || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    const { place, reader } = plots.get(plot);
    // Up is more, except in a grid, where it is the row above.
    const { count, columns = -1 } = reader;
    if (event.key === "Escape") return leave(plot);
    if (event.key === "Enter") return reader.follow?.(place, new MouseEvent("click", { bubbles: true, cancelable: true }));
    const places = {
      ArrowLeft: place - 1,
      ArrowRight: place + 1,
      ArrowUp: place - columns,
      ArrowDown: place + columns,
      Home: 0,
      End: count - 1,
    };
    if (!(event.key in places)) return;
    event.preventDefault();
    if (places[event.key] >= 0 && places[event.key] < count) show(plot, places[event.key]);
  });

  // The values of a place: beside it, never over it.
  function showTip(plot, title, lines, x) {
    const { tip } = plots.get(plot);
    tip.replaceChildren(
      html("b", {}, title),
      ...lines.map(({ key, value = "", name = "" }) =>
        html("p", key ? { "data-series": key } : {}, html("b", {}, value), html("span", {}, name)),
      ),
    );
    tip.hidden = false;
    const left = x > plot.clientWidth / 2 ? x - tip.offsetWidth - 14 : x + 14;
    tip.style.left = `${between(left, 0, max(0, plot.clientWidth - tip.offsetWidth))}px`;
    return tip;
  }

  // ---- Charts, drawn from their table.

  // The text of a cell, without the note that a <small> adds.
  const words = (cell) =>
    [...cell.childNodes].map((node) => (node.nodeName === "SMALL" ? "" : node.textContent)).join("").trim();

  const numberIn = (cell) => cell.querySelector("data.number");
  const rawOf = (cell) => numberIn(cell)?.value ?? cell.dataset.value;
  const valueOf = (cell) => (rawOf(cell) ? Number(rawOf(cell)) : null);

  function read(figure) {
    const { tHead, tBodies } = figure.querySelector("table");
    const { unit = "", missing = "" } = figure.dataset;
    const body = [...tBodies[0].rows];
    let rank = 0;
    const rows = body.map((row) => {
      const [head] = row.cells;
      return {
        label: words(head),
        short: head.dataset.short ?? words(head),
        note: head.querySelector("small")?.textContent,
        partial: "partial" in row.dataset,
        link: head.querySelector("a"),
      };
    });
    const series = [...tHead.rows[0].cells].slice(1).map((head, i) => {
      const cells = body.map((row) => row.cells[i + 1]);
      return {
        name: words(head),
        short: head.dataset.short ?? words(head),
        key: head.dataset.series ?? String((rank += 1)),
        texts: cells.map((cell) => cell.textContent.trim() || missing),
        values: cells.map(valueOf),
      };
    });
    return { rows, series, unit };
  }

  // Writes a sum or a step of the axis like the numbers of the table.
  function writerOf(figure) {
    const cells = [...figure.querySelectorAll("tbody td")];
    const first = cells.map(numberIn).find(Boolean);
    const form = { unit: figure.dataset.unit, ...first?.dataset };
    const decimals = max(...cells.map((cell) => (rawOf(cell)?.split(".")[1] ?? "").length));
    return {
      // Without a <data>, the value may be more precise than its text.
      sum: (value) => brume.write(figure, form, first ? value.toFixed(decimals) : String(Number(value.toFixed(2)))),
      step: (value, digits, compact) => (value ? brume.write(figure, { ...form, compact }, value.toFixed(digits)) : "0"),
    };
  }

  // Round steps, five at most, that hold every value.
  function scale(low, high, whole) {
    const span = high - low || 1;
    const power = 10 ** floor(Math.log10(span / 4));
    let step = [1, 2, 2.5, 5, 10].map((n) => n * power).find((n) => span / n <= 4.4);
    if (whole) step = max(1, ceil(step));
    const from = floor(low / step + 1e-9);
    const to = max(from + 1, ceil(high / step - 1e-9));
    return Array.from({ length: to - from + 1 }, (_, n) => Number(((from + n) * step).toPrecision(12)));
  }

  // The end away from zero is round, "up" or "down"; a part covered by another has none.
  function barPath(x, y, width, height, end) {
    const r = min(4, width / 2, height);
    const side = width - 2 * r;
    if (end === "up") return `M${x} ${y + height}V${y + r}q0 ${-r} ${r} ${-r}h${side}q${r} 0 ${r} ${r}V${y + height}z`;
    if (end === "down") return `M${x} ${y}v${height - r}q0 ${r} ${r} ${r}h${side}q${r} 0 ${r} ${-r}V${y}z`;
    return `M${x} ${y}h${width}v${height}h${-width}z`;
  }

  function widthIn(root, text) {
    const node = root.appendChild(svg("text", {}, text));
    const length = node.getComputedTextLength();
    node.remove();
    return length;
  }

  // As many labels as fit, counted from the last one, the most looked at. An empty one is left out.
  function drawLabels(root, rows, { x, left, width, height, widthOf }) {
    const named = rows.map(({ short }, i) => ({ i, text: short, half: widthOf(short) / 2 })).filter(({ text }) => text);
    if (!named.length) return;
    const last = named.at(-1);
    const step = named.length > 1 ? x(last.i) - x(named.at(-2).i) : width;
    const pushed = max(0, x(last.i) + last.half - width);
    const every = max(1, ceil((2 * max(...named.map(({ half }) => half)) + 14 + pushed) / step));
    let next = Infinity;
    for (let n = named.length - 1; n >= 0; n -= every) {
      const { i, text, half } = named[n];
      const middle = min(i ? x(i) : max(x(i), left + half), width - half);
      if (middle - half < left - 8 || middle + half + 8 > next) continue;
      next = middle - half;
      root.append(svg("text", { x: middle, y: height - 6, "text-anchor": "middle" }, text));
    }
  }

  // Each uninterrupted run of a series: a measure that is missing breaks the line, it never drops to zero.
  function runsOf(values) {
    const runs = [];
    values.forEach((value, i) => {
      if (value === null) return;
      if (i && values[i - 1] !== null) runs.at(-1).push(i);
      else runs.push([i]);
    });
    return runs;
  }

  const isCurrent = ({ key }) => key !== "previous";
  const dotAt = (key, cx, cy) => svg("circle", { class: "dot", "data-series": key, cx, cy, r: 4 });

  function drawLines(root, { rows, series }, { x, y }) {
    const alone = series.filter(isCurrent).length === 1;
    // The first series goes on top: it is the one the chart is about.
    for (const one of series.toReversed()) {
      const { key, values } = one;
      const path = (list) => list.map((i, n) => `${n ? "L" : "M"}${x(i).toFixed(1)} ${y(values[i]).toFixed(1)}`).join("");
      const runs = runsOf(values);
      for (const run of runs) {
        const last = run.at(-1);
        if (run.length === 1) {
          root.append(dotAt(key, x(last), y(values[last])));
          continue;
        }
        if (alone && isCurrent(one)) {
          const wash = `${path(run)}L${x(last)} ${y(0)}L${x(run[0])} ${y(0)}z`;
          root.append(svg("path", { class: "wash", "data-series": key, d: wash }));
        }
        const [head, tail] = [rows[run[0]].partial, rows[last].partial];
        const whole = run.slice(head ? 1 : 0, tail ? -1 : undefined);
        root.append(svg("path", { class: "line", "data-series": key, d: path(whole) }));
        for (const end of [head && run.slice(0, 2), tail && run.slice(-2)]) {
          if (end) root.append(svg("path", { class: "line partial", "data-series": key, d: path(end) }));
        }
      }
      const end = runs.at(-1)?.at(-1);
      if (isCurrent(one) && end !== undefined) root.append(dotAt(key, x(end), y(values[end])));
    }
  }

  function drawBars(root, { rows, series }, { x, y, left, width, band, touching, widthOf, stacked, sums, tallest, write }) {
    const previous = series.find((one) => !isCurrent(one));
    const thick = max(1, touching ? band - 2 : min(rows.length > 12 ? 24 : 40, band * 0.68));
    rows.forEach(({ partial }, i) => {
      for (const end of ["up", "down"]) {
        const parts = stacked.filter(({ values }) => (end === "up" ? values[i] > 0 : values[i] < 0));
        const tall = ({ values }) => Math.abs(y(values[i]) - y(0));
        const largest = max(...parts.map(tall));
        // Thinner than a pixel, a part would only blur the end of every bar: the table and the pointer give it.
        const seen = parts.filter((part) => tall(part) >= 1 || tall(part) === largest);
        let base = 0;
        seen.forEach(({ key, values }, n) => {
          const [head, foot] = [y(base), y(base + values[i])].sort((a, b) => a - b);
          base += values[i];
          const last = n === seen.length - 1;
          // Two pixels of ground between the parts, taken from the one nearer to zero.
          const gap = last || foot - head < 4 ? 0 : 2;
          const place = [x(i) - thick / 2, end === "up" ? head + gap : head, thick, max(1, foot - head - gap)];
          const d = barPath(...place, last ? end : null);
          root.append(svg("path", { class: partial ? "bar partial" : "bar", "data-series": key, d }));
        });
      }
      const before = previous?.values[i] ?? null;
      if (before !== null) {
        const reach = min(band / 2 - 1, thick / 2 + 4);
        root.append(svg("line", { class: "mark", x1: x(i) - reach, x2: x(i) + reach, y1: y(before), y2: y(before) }));
      }
      if (i !== tallest || !sums[i]) return;
      const text = stacked.length === 1 ? stacked[0].texts[i] : write.sum(sums[i]);
      const half = widthOf(text) / 2;
      const level = min(y(sums[i]), before === null ? Infinity : y(before)) - 6;
      const middle = between(x(i), left + half, width - half);
      root.append(svg("text", { class: "peak", x: middle, y: level, "text-anchor": "middle" }, text));
    });
  }

  function drawChart(figure, plot) {
    const data = read(figure);
    const { rows, series } = data;
    const { chart } = figure.dataset;
    const limitName = figure.querySelector("caption")?.textContent.trim() ?? "";
    const limit = figure.dataset.limit ? Number(figure.dataset.limit) : null;
    const lines = chart === "lines";
    const { clientWidth: width, clientHeight: height } = plot;
    const root = canvas(plot);
    const widthOf = (text) => widthIn(root, text);

    const known = series.flatMap(({ values }) => values).filter((value) => value !== null);
    const stacked = series.filter(isCurrent);
    // What is above zero and what is below do not make up for each other.
    const stackedOn = (side) => rows.map((_, i) => stacked.reduce((sum, { values }) => sum + side(0, values[i]), 0));
    const sums = stackedOn(max);
    const tallest = sums.indexOf(max(...sums));
    const reach = [0, limit, ...known, ...(lines ? [] : [...sums, ...stackedOn(min)])];
    const ticks = scale(min(...reach), max(...reach), known.every(Number.isInteger));
    const [from, to] = [ticks[0], ticks.at(-1)];

    // One way of writing on the whole axis, with the digits that tell its steps apart.
    const digitsOf = (method, start) => {
      let digits = start;
      while (ticks.some((value) => Number(value[method](digits)) !== value)) digits += 1;
      return digits;
    };
    const write = writerOf(figure);
    const decimals = digitsOf("toFixed", 0);
    const compact = to >= 10000 ? digitsOf("toPrecision", 1) : undefined;
    const tick = (value) => write.step(value, decimals, compact);
    const left = ceil(max(...ticks.map((value) => widthOf(tick(value))))) + 10;
    // A note goes above the drawing, and above what may be written there: the limit, the figure of the tallest bar.
    const crowded = limit !== null || (!lines && rows[tallest].note);
    const top = !rows.some(({ note }) => note) ? 20 : crowded ? 42 : 26;
    const bottom = height - 26;
    const spare = lines ? max(8, widthOf(rows.at(-1).short) / 2) : 0;
    const band = (width - left - spare) / (lines ? max(1, rows.length - 1) : rows.length);
    const x = (i) => left + (lines ? (rows.length > 1 ? i * band : (width - left) / 2) : (i + 0.5) * band);
    const y = (value) => bottom - ((value - from) / (to - from)) * (bottom - top);
    const across = (name, value) => {
      const at = round(y(value)) + 0.5;
      return svg("line", { class: name, x1: left, x2: width, y1: at, y2: at });
    };

    for (const value of ticks) {
      root.append(across(value ? "grid" : "axis", value));
      root.append(svg("text", { x: left - 10, y: round(y(value)) + 4.5, "text-anchor": "end" }, tick(value)));
    }
    drawLabels(root, rows, { x, left, width, height, widthOf });

    const here = root.appendChild(svg("rect", { class: lines ? "here hair" : "here", y: top, height: bottom - top, width: 0 }));

    rows.forEach(({ note }, i) => {
      if (!note) return;
      const at = round(x(i)) + 0.5;
      const before = at + widthOf(note) + 6 > width;
      root.append(svg("line", { class: "note", x1: at, x2: at, y1: 6, y2: bottom }));
      const place = { x: at + (before ? -6 : 6), y: 14, "text-anchor": before ? "end" : "start" };
      root.append(svg("text", { class: "note", ...place }, note));
    });

    if (limit !== null) {
      root.append(across("limit", limit));
      // At the start, or at the end when the drawing goes that high there.
      const room = widthOf(limitName) + 8;
      const crossed = rows.some((_, i) => x(i) < left + room && series.some(({ values }) => values[i] > limit * 0.95));
      const place = crossed ? { x: width - 4, "text-anchor": "end" } : { x: left + 4 };
      root.append(svg("text", { class: "limit", y: round(y(limit)) - 5.5, ...place }, limitName));
    }

    if (lines) drawLines(root, data, { x, y });
    else drawBars(root, data, { x, y, left, width, band, touching: chart === "histogram", widthOf, stacked, sums, tallest, write });

    const dots = root.appendChild(svg("g"));
    const linked = rows.some(({ link }) => link);
    plot.classList.toggle("plot-links", linked);
    setReader(plot, {
      dated: true,
      count: rows.length,
      at(px) {
        if (px < left - band / 2) return null;
        return between(lines ? round((px - left) / band) : floor((px - left) / band), 0, rows.length - 1);
      },
      say: (i) => [rows[i].label, ...series.map(({ name, texts }) => `${name} ${texts[i]}`)].join(", "),
      show(i) {
        here.setAttribute("x", lines ? round(x(i)) : x(i) - band / 2);
        here.setAttribute("width", lines ? 1 : band);
        const marks = lines ? series.filter(({ values }) => values[i] !== null) : [];
        dots.replaceChildren(...marks.map(({ key, values }) => dotAt(key, x(i), y(values[i]))));
        const name = (one) => (series.length > 1 ? one.name : "");
        const values = series.map((one) => ({ key: one.key, value: one.texts[i], name: name(one) }));
        showTip(plot, rows[i].label, values, x(i));
      },
      hide() {
        here.setAttribute("width", 0);
        dots.replaceChildren();
      },
      follow: linked ? (i, click) => rows[i].link?.dispatchEvent(click) : undefined,
    });
  }

  // Two entries, such as the days and the hours: the darker, the more.
  function drawHeat(figure, plot) {
    const { rows, series, unit } = read(figure);
    const { clientWidth: width, clientHeight: height } = plot;
    const root = canvas(plot);
    const left = ceil(max(...rows.map(({ short }) => widthIn(root, short)))) + 10;
    const wide = (width - left) / series.length;
    const tall = (height - 24) / rows.length;
    const high = max(...series.flatMap(({ values }) => values)) || 1;
    // Steps that suit hours as well as months.
    const every = [1, 3, 6, 12].find((n) => n * wide >= 40) ?? series.length;
    const cells = rows.flatMap((row, r) => {
      root.append(svg("text", { x: left - 10, y: (r + 0.5) * tall + 4.5, "text-anchor": "end" }, row.short));
      return series.map(({ name, values, texts }, c) => {
        const place = { x: left + c * wide + 1, y: r * tall + 1, width: max(1, wide - 2), height: tall - 2, rx: min(3, wide / 4) };
        const level = values[r] === null ? {} : { "data-level": ceil((values[r] / high) * 5) };
        const mark = root.appendChild(svg("rect", { class: "cell", ...level, ...place }));
        return { r, c, mark, title: `${row.label}, ${name}`, value: texts[r], name: values[r] === null ? "" : unit };
      });
    });
    series.forEach(({ short }, c) => {
      if (c % every === 0) root.append(svg("text", { x: left + c * wide + 1, y: height - 6 }, short));
    });

    setReader(plot, {
      count: cells.length,
      columns: series.length,
      at(px, py) {
        const [r, c] = [floor(py / tall), floor((px - left) / wide)];
        return c >= 0 && c < series.length && r >= 0 && r < rows.length ? r * series.length + c : null;
      },
      say(i) {
        const { title, value, name } = cells[i];
        return `${title}${space}: ${value} ${name}`.trim();
      },
      show(i) {
        const { r, c, mark, title, value, name } = cells[i];
        mark.classList.add("lit");
        const tip = showTip(plot, title, [{ value, name }], left + (c + 0.5) * wide);
        tip.style.top = `${r > 2 ? r * tall - tip.offsetHeight - 6 : (r + 1) * tall + 6}px`;
      },
      hide: () => root.querySelector(".lit")?.classList.remove("lit"),
    });
  }

  // The names of the series come from the table, so that the drawing and the table cannot diverge.
  function legendOf(figure) {
    const { chart, less, more } = figure.dataset;
    if (chart === "heat") {
      const steps = [0, 1, 2, 3, 4, 5].map((level) => html("i", { class: "cell", "data-level": level }));
      return html("p", { class: "legend legend-scale" }, less, ...steps, more);
    }
    const { series } = read(figure);
    if (series.length < 2) return null;
    const names = series.map(({ key, name }) => html("li", { "data-series": key }, name));
    return html("ul", { class: chart === "lines" ? "legend legend-lines" : "legend" }, ...names);
  }

  function setUpChart(figure) {
    const holder = figure.querySelector(".chart-table");
    const button = figure.querySelector("[data-chart-switch]");
    const title = figure.querySelector("figcaption :is(h2, h3, h4)");
    const heat = figure.dataset.chart === "heat";
    const plot = surface(title.textContent, (target) => (heat ? drawHeat : drawChart)(figure, target));
    const limit = figure.dataset.limit && figure.querySelector("caption");
    if (limit) plot.setAttribute("aria-description", limit.textContent.trim());
    const legend = legendOf(figure);
    holder.before(plot);
    if (heat) holder.after(legend);
    else if (legend) figure.querySelector("figcaption").append(legend);
    holder.hidden = true;
    if (button) {
      button.hidden = false;
      // Every chart has the same button.
      button.setAttribute("aria-description", title.textContent);
    }
  }

  document.addEventListener("click", (event) => {
    const button = event.target.closest?.("[data-chart-switch]");
    if (button) {
      const figure = button.closest("figure");
      const holder = figure.querySelector(".chart-table");
      holder.hidden = !holder.hidden;
      figure.querySelector(".plot").hidden = !holder.hidden;
      const label = button.textContent;
      button.textContent = button.dataset.chartSwitch;
      button.dataset.chartSwitch = label;
    }
    const plot = plotOf(event);
    // A finger reads the values; the links are in the table.
    if (!plot || plot === touched) return;
    const i = under(plot, event);
    // The same click, so that Ctrl opens another tab.
    if (i !== null) plots.get(plot).reader.follow?.(i, new MouseEvent("click", event));
  });

  // ---- Rankings: each row gets its bar, on the scale of the longest.

  function drawRanking(table) {
    const cells = [...table.querySelectorAll("tbody th + td")].filter((cell) => valueOf(cell) !== null);
    const high = max(0, ...cells.map(valueOf)) || 1;
    for (const cell of cells) {
      const bar = html("i");
      const value = valueOf(cell);
      bar.hidden = value < 0;
      bar.style.inlineSize = `${(100 * value) / high}%`;
      cell.prepend(html("span", { class: "ranking-bar" }, bar));
    }
  }

  // ---- Shares: one strip above the table, cut like its rows.

  function drawShare(table) {
    const parts = [...table.tBodies[0].rows].map((row) => {
      const part = html("i", { "data-series": row.dataset.series });
      part.style.flexGrow = valueOf(row.cells[1]);
      return part;
    });
    table.before(html("div", { class: "share-bar", "aria-hidden": "true" }, ...parts));
  }

  // ---- Uptime, day after day. The page lists the incidents only; every other day went well.

  const DAY = 864e5;

  function drawUptime(item, plot) {
    const { from, to, fine } = item.closest(".uptime").dataset;
    const start = Date.parse(from);
    const days = round((Date.parse(to) - start) / DAY) + 1;
    const incidents = [...item.querySelectorAll("ol > li")].map((incident) => {
      const time = incident.querySelector("time");
      return {
        day: floor((Date.parse(time.dateTime.slice(0, 10)) - start) / DAY),
        state: incident.dataset.state,
        when: time.textContent,
        what: incident.querySelector("span").textContent,
      };
    });
    // Short of room, a line stands for several days, and shows the worst of them.
    const group = ceil((days * 5) / plot.clientWidth);
    // Read once: after each line that is added, the browser would lay out the page again to answer.
    const full = plot.clientHeight;
    const count = ceil(days / group);
    const step = plot.clientWidth / count;
    const root = canvas(plot);
    const dayName = new Intl.DateTimeFormat(brume.locale(item), { day: "numeric", month: "long", timeZone: "UTC" });
    const parts = Array.from({ length: count }, (_, i) => {
      const here = incidents.filter(({ day }) => floor(day / group) === i);
      const { state } = here.find((incident) => incident.state === "fail") ?? here[0] ?? {};
      const [first, last] = [i * group, min(days, (i + 1) * group) - 1].map((day) => start + day * DAY);
      const height = { fail: full, warning: 18 }[state] ?? 10;
      const place = { x: i * step, y: (full - height) / 2, width: max(1, step - 2), height, rx: min(2, step / 4) };
      const mark = root.appendChild(svg("rect", { class: "day", ...(state && { "data-state": state }), ...place }));
      return { here, mark, title: here.length === 1 ? here[0].when : dayName.formatRange(first, last) };
    });
    setReader(plot, {
      count,
      at: (px) => between(floor(px / step), 0, count - 1),
      say(i) {
        const { here, title } = parts[i];
        return `${title}${space}: ${here.map(({ when, what }) => (here.length > 1 ? `${when}, ${what}` : what)).join(`${space}; `) || fine}`;
      },
      show(i) {
        const { here, mark, title } = parts[i];
        mark.classList.add("lit");
        const lines = here.map(({ state, when, what }) => ({ key: state, value: what, name: here.length > 1 ? when : "" }));
        showTip(plot, title, lines.length ? lines : [{ name: fine }], (i + 0.5) * step);
      },
      hide: () => root.querySelector(".lit")?.classList.remove("lit"),
    });
  }

  function setUpUptime(item) {
    const name = `${item.querySelector("strong").textContent}, ${item.closest(".uptime").ariaLabel}`;
    const plot = surface(name, (target) => drawUptime(item, target));
    plot.classList.add("plot-uptime");
    item.querySelector("strong").after(plot);
    const list = item.querySelector("ol");
    if (list) list.hidden = true;
  }

  // ---- Trends: a line beside a figure that is written anyway.

  function drawTrend(node) {
    const values = node.dataset.trend.trim().split(/\s+/).map(Number);
    const [width, height] = [96, 28];
    const low = min(...values);
    const span = max(...values) - low || 1;
    const x = (i) => 3 + (i * (width - 7)) / max(1, values.length - 1);
    const y = (value) => height - 4 - ((value - low) / span) * (height - 8);
    const points = values.map((value, i) => `${x(i).toFixed(1)} ${y(value).toFixed(1)}`);
    const line = svg("path", { class: "line", d: `M${points.join("L")}` });
    const dot = svg("circle", { class: "dot", cx: x(values.length - 1), cy: y(values.at(-1)), r: 3 });
    node.append(svg("svg", { width, height, "aria-hidden": "true" }, line, dot));
  }

  // ---- Setting up, for what the page holds and for what htmx brings later.

  const resizes = new ResizeObserver((entries) => {
    for (const { target } of entries) if (target.clientWidth) redraw(target);
  });
  // Texts are measured: their font may come after them.
  document.fonts.addEventListener("loadingdone", () => {
    for (const plot of document.querySelectorAll(".plot")) if (plot.clientWidth) redraw(plot);
  });

  // What to draw, and what shows that it is done.
  const KINDS = [
    ["figure[data-chart]:has(tbody tr):not(:has(.plot))", setUpChart],
    ["table.ranking:has(tbody td):not(:has(.ranking-bar))", drawRanking],
    ["table.share:has(tbody tr):not(.share-bar + *)", drawShare],
    [".uptime > li:not(:has(.plot))", setUpUptime],
    ["[data-trend]:empty", drawTrend],
  ];

  function setUp() {
    for (const [selector, draw] of KINDS) document.querySelectorAll(selector).forEach(draw);
  }
  document.addEventListener("DOMContentLoaded", setUp);
  document.addEventListener("htmx:after:swap", setUp);
})();
