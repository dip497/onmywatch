// Walks a problem step by step and shows where every part is. Without this script the page still
// lists every rule, step, box and move.
(() => {
  const data = JSON.parse(document.getElementById("data").textContent);
  const $ = (q, el = document) => el.querySelector(q);
  const $$ = (q, el = document) => [...el.querySelectorAll(q)];
  const root = document.documentElement;
  root.classList.add("js");
  const LANE = 8, FOLD_ABOVE = 8;
  const stage = $(".stage"), grid = $(".parts"), still = $(".still"), where = $("#where"), walk = $(".walk");
  const why = $(".why"), causesBox = $("input", why), all = $(".all"), count = $(".count");
  const back = $(".back"), next = $(".next");
  const parts = $$(".part").map((el, i) => ({
    el, i, map: $(".map", el), svg: $("svg", el), fold: $(".fold", el), now: $(".now", el), others: $(".others", el),
    boxes: $$(".boxes>li", el), moves: data.moves[i], all: false,
  }));
  const problems = $$("details[data-story]");
  let story = null, step = 0;

  // ---------- arrows: down the right side, up the left side, straight to the next box ----------
  const lanes = (arcs) => {
    const ends = [];
    arcs.sort((a, b) => (a.bottom - a.top) - (b.bottom - b.top));
    const taken = [];
    for (const arc of arcs) {
      let lane = 0;
      while (taken[lane]?.some((o) => arc.top < o.bottom && o.top < arc.bottom)) lane++;
      (taken[lane] ??= []).push(arc);
      arc.lane = lane;
      ends.push(lane + 1);
    }
    return Math.max(0, ...ends);
  };
  const draw = (part) => {
    if (part.el.classList.contains("folded")) return;
    const shown = part.boxes.map((li, i) => (li.hidden ? null : i)).filter((i) => i !== null);
    const row = new Map(shown.map((b, r) => [b, r]));
    const places = story === null ? null : data.stories[story].at;
    const used = new Set(), now = places && step ? `${places[step - 1][part.i]}>${places[step][part.i]}` : "";
    if (places) for (let k = 1; k <= step; k++) used.add(`${places[k - 1][part.i]}>${places[k][part.i]}`);
    const arcs = [];
    for (const [from, to] of part.moves) {
      if (!row.has(from) || !row.has(to)) continue;
      const a = row.get(from), b = row.get(to), id = `${from}>${to}`;
      const open = part.boxes[from].classList.contains("open");
      arcs.push({ from, to, top: Math.min(a, b), bottom: Math.max(a, b), look: id === now ? "go" : used.has(id) ? "was" : "",
        side: b === a + 1 && !open ? "straight" : b > a ? "right" : "left" });
    }
    const right = arcs.filter((x) => x.side === "right"), left = arcs.filter((x) => x.side === "left");
    part.map.style.setProperty("--right", `${10 + LANE * lanes(right)}px`);
    part.map.style.setProperty("--left", `${10 + LANE * lanes(left)}px`);
    const box = (i) => {
      const b = $(".box", part.boxes[i]), m = part.map.getBoundingClientRect(), r = b.getBoundingClientRect();
      return { left: r.left - m.left, right: r.right - m.left, top: r.top - m.top, bottom: r.bottom - m.top, height: r.height };
    };
    // Give each arrow that touches the same side of a box its own height on it.
    const touch = new Map();
    for (const arc of [...right, ...left])
      for (const end of ["from", "to"]) {
        const key = `${arc.side} ${arc[end]}`;
        if (!touch.has(key)) touch.set(key, []);
        touch.get(key).push({ arc, end, other: row.get(arc[end === "from" ? "to" : "from"]) });
      }
    for (const list of touch.values()) {
      list.sort((a, b) => a.other - b.other);
      list.forEach((t, k) => { t.arc[`${t.end}Y`] = (k + 1) / (list.length + 1); });
    }
    const out = [];
    for (const arc of arcs.sort((a, b) => (a.look === "go") - (b.look === "go"))) {
      const a = box(arc.from), b = box(arc.to);
      let line, tip;
      if (arc.side === "straight") {
        const x = (a.left + a.right) / 2;
        line = `M${x} ${a.bottom}V${b.top - 6}`;
        tip = `M${x - 5} ${b.top - 8}h10l-5 8z`;
      } else {
        const s = arc.side === "right" ? 1 : -1, edge = arc.side;
        const y1 = a.top + a.height * arc.fromY, y2 = b.top + b.height * arc.toY;
        const x = (s > 0 ? Math.max(a.right, b.right) : Math.min(a.left, b.left)) + s * (10 + LANE * arc.lane), r = 5, d = Math.sign(y2 - y1) || 1;
        line = `M${a[edge]} ${y1}H${x - s * r}Q${x} ${y1} ${x} ${y1 + d * r}V${y2 - d * r}Q${x} ${y2} ${x - s * r} ${y2}H${b[edge] + s * 6}`;
        tip = `M${b[edge] + s * 8} ${y2 - 5}v10l${-s * 8} -5z`;
      }
      out.push(`<path class="${arc.look}" d="${line}"/><path class="tip ${arc.look}" d="${tip}"/>`);
    }
    part.svg.innerHTML = out.join("");
  };

  // Put each part under the shortest column, so a short part leaves no hole. A part keeps its column
  // until the problem or the number of columns changes, so nothing jumps while the reader works.
  const ROW = 4, GAP = 16;
  let columns = 0;
  const place = () => {
    const now = getComputedStyle(grid).gridTemplateColumns.split(" ").length;
    if (now !== columns) for (const part of parts) part.column = undefined;
    columns = now;
    const ends = Array(columns).fill(0);
    grid.classList.add("placed");
    for (const part of parts.filter((p) => p.el.parentElement === grid)) {
      part.column ??= ends.indexOf(Math.min(...ends));
      const rows = Math.ceil((part.el.offsetHeight + GAP) / ROW);
      part.el.style.gridArea = `${ends[part.column] + 1} / ${part.column + 1} / span ${rows}`;
      ends[part.column] += rows;
    }
  };
  const redraw = () => { parts.forEach(draw); place(); };

  // ---------- one step ----------
  const fold = (part, closed) => {
    part.el.classList.toggle("folded", closed);
    part.fold.setAttribute("aria-expanded", String(!closed));
  };
  const show = () => {
    const s = story === null ? null : data.stories[story];
    stage.classList.toggle("walking", !!s);
    walk.hidden = all.hidden = !s;
    for (const part of parts) {
      const at = s?.at[step][part.i], before = s && step ? s.at[step - 1][part.i] : at;
      const moved = !!s && step > 0 && at !== before, last = !!s && step === s.at.length - 1;
      const ever = new Set(s ? s.at.map((x) => x[part.i]) : []), been = new Set(s ? s.at.slice(0, step + 1).map((x) => x[part.i]) : []);
      part.el.classList.toggle("moved", moved && !last);
      part.el.classList.toggle("broke", moved && last);
      const few = part.boxes.length <= FOLD_ABOVE || !s || part.all;
      part.boxes.forEach((li, i) => {
        li.hidden = !few && !ever.has(i);
        li.classList.toggle("at", !!s && i === at);
        li.classList.toggle("been", been.has(i));
        i === at && s ? li.setAttribute("aria-current", "true") : li.removeAttribute("aria-current");
      });
      const more = part.boxes.filter((li) => li.hidden).length;
      part.others.classList.toggle("some", more > 0 || (part.all && !!s && part.boxes.length > FOLD_ABOVE));
      part.others.textContent = more ? `Show ${more} more ${more === 1 ? "box" : "boxes"}` : "Show only this problem";
      part.now.textContent = s ? part.boxes[at].querySelector(".box").firstChild.textContent : `${part.boxes.length} boxes`;
    }
    where.textContent = !s ? (parts.length > 1 ? "All parts" : "The whole flow") : step ? s.text[step] : "Where everything starts";
    if (s) {
      count.textContent = `${step} of ${s.at.length - 1}`;
      back.setAttribute("aria-disabled", String(step === 0));
      next.setAttribute("aria-disabled", String(step === s.at.length - 1));
    }
    for (const li of $$(".steps li.here")) { li.classList.remove("here"); $("button", li).removeAttribute("aria-current"); }
    if (s) {
      const button = $(`[data-story="${story}"] [data-step="${step}"]`);
      button.parentElement.classList.add("here");
      button.setAttribute("aria-current", "step");
      const list = $(".rules"), r = button.parentElement.getBoundingClientRect(), l = list.getBoundingClientRect();
      if (getComputedStyle(list).position === "sticky" && (r.top < l.top + 8 || r.bottom > Math.min(l.bottom, innerHeight) - 8))
        list.scrollTop += r.top - l.top - l.height / 2;
    }
    redraw();
    const hash = s ? `#problem-${story + 1}/${step}` : "#all";
    if (location.hash !== hash) history.replaceState(null, "", hash);
  };
  const go = (to) => { step = Math.max(0, Math.min(data.stories[story].at.length - 1, to)); show(); };
  // Parts that this problem moves stay open; the rest fold to one line each, below them.
  const choose = (which, at = 0) => {
    story = which;
    step = 0;
    const moves = (part) => story === null || data.stories[story].at.some((x) => x[part.i] !== data.stories[story].at[0][part.i]);
    for (const part of parts) {
      part.all = false;
      part.column = undefined;
      part.el.style.gridArea = "";
      fold(part, !moves(part));
    }
    const quiet = parts.filter((part) => !moves(part));
    grid.append(...parts.filter(moves).map((p) => p.el));
    $(".parts", still).append(...quiet.map((p) => p.el));
    still.hidden = !quiet.length;
    story === null ? show() : go(at);
  };

  // ---------- what the reader can do ----------
  for (const d of problems)
    d.addEventListener("toggle", () => {
      const mine = Number(d.dataset.story);
      if (d.open && story !== mine) choose(mine);
      else if (!d.open && story === mine && !problems.some((o) => o.open)) choose(null);
    });
  document.addEventListener("click", (ev) => {
    const b = ev.target.closest("button");
    if (!b) return;
    if (b.dataset.step) return go(Number(b.dataset.step));
    if (b === back) return go(step - 1);
    if (b === next) return go(step + 1);
    if (b === all) {
      const open = problems.find((d) => d.open);
      $("summary", open).focus();
      open.open = false;
      return;
    }
    const part = parts.find((p) => p.el.contains(b));
    if (!part) return;
    if (b === part.fold) { fold(part, !part.el.classList.contains("folded")); redraw(); }
    else if (b === part.others) { part.all = !part.all; show(); }
    else { const open = b.parentElement.classList.toggle("open"); b.setAttribute("aria-expanded", String(open)); redraw(); }
  });
  document.addEventListener("keydown", (ev) => {
    if (story === null || ev.altKey || ev.ctrlKey || ev.metaKey || ev.shiftKey) return;
    if (ev.key === "ArrowRight") { ev.preventDefault(); go(step + 1); }
    if (ev.key === "ArrowLeft") { ev.preventDefault(); go(step - 1); }
  });
  const causes = (on) => {
    causesBox.checked = on;
    for (const li of $$(".boxes>li")) { li.classList.toggle("open", on); $(".box", li).setAttribute("aria-expanded", String(on)); }
    redraw();
  };
  why.hidden = false;
  causesBox.addEventListener("change", () => causes(causesBox.checked));

  // ---------- light or dark: follow the system until the reader picks the other one ----------
  const theme = $(".theme"), system = matchMedia("(prefers-color-scheme: dark)");
  const dark = () => (root.dataset.theme ? root.dataset.theme === "dark" : system.matches);
  const label = () => {
    theme.classList.toggle("dark", dark());
    theme.title = `Use the ${dark() ? "light" : "dark"} theme`;
    theme.setAttribute("aria-label", theme.title);
  };
  theme.hidden = false;
  theme.addEventListener("click", () => {
    const to = dark() ? "light" : "dark";
    if ((to === "dark") === system.matches) delete root.dataset.theme; else root.dataset.theme = to;
    label();
  });
  system.addEventListener("change", label);
  label();

  new ResizeObserver(redraw).observe(stage);
  document.fonts?.ready.then(redraw);
  causes(data.causes);
  const asked = /^#problem-(\d+)\/(\d+)$/.exec(location.hash);
  const first = asked && data.stories[asked[1] - 1] ? asked[1] - 1 : data.stories.length && location.hash !== "#all" ? 0 : null;
  if (first === null) choose(null);
  else { $(`[data-story="${first}"]`).open = true; choose(first, asked ? Number(asked[2]) : 0); }
})();
