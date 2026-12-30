const INK = DATA.ink, SKY = DATA.sky, RED = '#e63950', GREEN = '#12a36d', BLUE = '#3f6df6', ORANGE = '#ff9d3b',
  YELLOW = '#ffd447', PURPLE = '#8a5cf0', GREY = '#9aa9a6';
const ICONS = {
  page: '<path d="M-24-32H12L24-20V32H-24z"/><path d="M-12-6H12M-12 8H12M-12 20H4"/>',
  list: '<path d="M-26-30h52v60h-52z"/><path d="M-14-14h28M-14 0h28M-14 14h28"/>',
  stage: '<path d="M-32 28h20v-18h20v-18h22"/><path d="M12-30l14 10l-14 10z"/>',
  link: '<path fill="none" d="M-4 8l-12 12a13 13 0 0 1-18-18l12-12M4-8l12-12a13 13 0 0 1 18 18l-12 12M-10 10l20-20"/>',
  key: '<circle cx="-16" r="14"/><path fill="none" d="M-2 0h36v14M20 0v12"/>',
  people: '<circle cx="-14" cy="-14" r="10"/><circle cx="16" cy="-14" r="10"/><path d="M-32 26v-10a18 16 0 0 1 32 0v10zM4 26v-10a14 16 0 0 1 28 0v10z"/>',
  laptop: '<path d="M-26-24h52v36h-52zM-36 24h72"/>',
  chat: '<path d="M-32-26h64v40h-36l-14 14v-14h-14z"/><path d="M-18-12h36M-18 0h22"/>',
  search: '<circle cx="-6" cy="-6" r="20"/><path d="M9 9l20 20"/>',
  spark: '<path d="M0-34l9 25l25 9l-25 9l-9 25l-9-25l-25-9l25-9z"/>',
  phone: '<path d="M-18-34h36v68h-36z"/><path d="M-5 24h10"/>',
  shield: '<path d="M0-34l28 10v20q0 26-28 38q-28-12-28-38v-20z"/>',
  bell: '<path d="M-24 18q8-8 8-26a16 16 0 0 1 32 0q0 18 8 26zM-6 28h12M0-34v8"/>',
  bin: '<path d="M-20-18h40l-5 50h-30zM-28-18h56M-9-28h18"/>',
  hand: '<path d="M-30-24h60v48h-60z"/><path fill="none" d="M-16 0l10 11l20-22"/>',
  loop: '<path fill="none" d="M24-6a26 26 0 1 0 2 14M26-26v20h-20"/>',
  gear: '<circle r="22"/><circle r="9"/><path d="M0-34v12M0 34v-12M-34 0h12M34 0h-12M-24-24l8 8M24 24l-8-8M-24 24l8-8M24-24l-8 8"/>',
  pen: '<path d="M-26 10l34-36l14 14l-34 34l-18 4zM-30 32h60"/>',
  door: '<path d="M-20-32h40v64h-40z"/><circle cx="9" cy="2" r="3"/>',
  clock: '<circle r="28"/><path fill="none" d="M0-16v16l12 9"/>',
  truck: '<path d="M-34-18h40v34h-40zM6-6h16l12 12v10h-28z"/><circle cx="-18" cy="20" r="7"/><circle cx="20" cy="20" r="7"/>',
  database: '<path d="M-24-22v44a24 9 0 0 0 48 0v-44"/><ellipse cy="-22" rx="24" ry="9"/><path fill="none" d="M-24 0a24 9 0 0 0 48 0"/>',
  mail: '<path d="M-32-22h64v44h-64z"/><path fill="none" d="M-32-22l32 26l32-26"/>',
  chart: '<path d="M-24 28v-22h12v22zM-6 28v-40h12v40zM12 28v-56h12v56zM-34 28h68"/>',
  lock: '<path fill="none" d="M-14-6v-12a14 14 0 0 1 28 0v12"/><path d="M-24-6h48v36h-48z"/><path d="M0 8v8"/>',
};

const escapeText = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const text = (x, y, words, size = 20, colour = INK) =>
  `<text x="${x}" y="${y}" font-size="${size}" text-anchor="middle" fill="${colour}">${escapeText(words)}</text>`;
const person = (x, y, scale = 1, colour = BLUE) => `<g transform="translate(${x} ${y}) scale(${scale})">
  <circle cy="-92" r="17" fill="#c98a5e"/><path d="M-18-93a18 18 0 0 1 36 0q-9-9-20-8-9 0-16 8z" fill="${INK}"/>
  <path d="M-23-26v-26a23 20 0 0 1 46 0v26z" fill="${colour}"/><path d="M-13-28h11v28h-11zM2-28h11v28h-11z" fill="${INK}"/></g>`;
const bubble = (x, y, width, lines, fill = '#fff', tailX = x + width / 2) => {
  const h = 38 + lines.length * 25;
  return `<path d="M${x + 8} ${y}h${width - 16}a8 8 0 0 1 8 8v${h - 16}a8 8 0 0 1-8 8H${tailX + 12}l-12 18l-12-18H${x + 8}a8 8 0 0 1-8-8v-${h - 16}a8 8 0 0 1 8-8z" fill="${fill}" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>` +
    lines.map((line, i) => text(x + width / 2, y + 33 + i * 25, line, 19)).join('');
};
const sign = (x, y, width, words, fill = INK, colour = '#fff') =>
  `<rect x="${x - width / 2}" y="${y - 22}" width="${width}" height="44" rx="6" fill="${fill}" stroke="${INK}" stroke-width="4"/>` +
  text(x, y + 7, words, 20, colour);
const icon = (name, x, y, scale = 1) => `<g transform="translate(${x} ${y}) scale(${scale})" fill="#fff" stroke="${INK}"
  stroke-width="${5 / scale}" stroke-linejoin="round" stroke-linecap="round">${ICONS[name]}</g>`;
const pin = (x, y, id) => {
  const ask = id[0] === 'q', label = ask ? '?' : id.slice(1);
  return `<g class="pin" tabindex="0" role="link" aria-label="${ask ? 'Question ' + id.slice(1) : 'Change ' + label}" data-to="${id}">
    <circle cx="${x}" cy="${y}" r="22"${ask ? ' class="q"' : ''}/>${text(x, y + 8, label, 23)}</g>`;
};
const cardPicture = c => {
  const pass = c.flow === 'pass', colour = c.good ? GREEN : RED;
  return `<svg viewBox="0 0 300 126" role="img" aria-label="${escapeText(c.who + ': ' + c.label)}"><rect width="300" height="126" class="tint"/>
    ${person(58, 96, .72, c.color || BLUE)}${text(66, 117, c.who, 15)}
    <path d="M94 58H${pass ? 196 : 134}" stroke="${colour}" stroke-width="7" stroke-linecap="round"/>
    ${pass ? `<path d="M184 46l14 12l-14 12" fill="none" stroke="${colour}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>`
      : `<path d="M150 28v66" stroke="${colour}" stroke-width="10" stroke-linecap="round"/>`}
    ${text(150, 16, c.label, 15)}${icon(c.icon, 248, 58)}</svg>`;
};
