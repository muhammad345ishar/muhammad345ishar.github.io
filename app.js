'use strict';

const $ = (selector, parent = document) => parent.querySelector(selector);
const $$ = (selector, parent = document) => [...parent.querySelectorAll(selector)];
const root = document.documentElement;
const motion = matchMedia('(prefers-reduced-motion: reduce)');
const tau = Math.PI * 2;
const email = 'm_ishar@icloud.com';

function initTheme() {
  const themeButton = $('.theme');
  const portrait = $('#portrait');
  const color = $('meta[name="theme-color"]');
  const paletteButton = document.createElement('button');
  paletteButton.type = 'button';
  paletteButton.className = 'icon-button palette';
  paletteButton.innerHTML = `<svg viewBox="0 0 36 32" aria-hidden="true">
    <path fill="#d84224" d="M2 26Q7 11 12 5L18 3Q11 14 7 25L1 29Z"/>
    <path class="blue-ink" d="M11 28Q13 19 23 3L29 2Q20 14 17 26L9 30Z"/>
    <path fill="#d99a2c" d="M21 28Q26 14 30 9L35 8Q29 18 27 27L20 30Z"/>
  </svg>`;
  themeButton.before(paletteButton);

  // Remap the two inks of the existing prints. The day plate uses a gold
  // wash over navy. On the night plate, the brighter pigment becomes blue.
  $('.symbols').insertAdjacentHTML('beforeend', `
    <filter id="lapis-sun" color-interpolation-filters="sRGB">
      <feColorMatrix values=".99 -.05 .04 0 .02
                             .61 .12 .21 0 .06
                            -.1  .62 .34 0 .14
                             0   0   0   1 0"/>
    </filter>
    <filter id="lapis-moon" color-interpolation-filters="sRGB">
      <feColorMatrix values=".05 .84 .105 0 -.03
                             .32 .48 .22  0 -.025
                            1.06 -.12 .2  0 -.012
                             0   0   0    1 0"/>
    </filter>`);

  const chess = $('#aether img');
  const tickets = $('#oweek img');
  const originalSky = chess.alt;
  const originalTickets = tickets.alt;
  const choice = new URLSearchParams(location.search).get('palette');
  let saved;
  try { saved = localStorage.getItem('ishar:palette'); } catch {}
  const palette = [choice, saved, root.dataset.palette].find(p => p === 'vermilion' || p === 'lapis');

  let previousNight;
  function apply(night, lapis) {
    root.dataset.theme = night ? 'night' : 'day';
    root.dataset.palette = lapis ? 'lapis' : 'vermilion';
    if (night !== previousNight) {
      const path = 'assets/ink/' + (night ? 'night' : 'ishar');
      portrait.srcset = path + '-small.webp 680w, ' + path + '.webp 1254w';
      portrait.src = path + '.webp';
      previousNight = night;
    }
    color.content = getComputedStyle(root).getPropertyValue('--paper').trim();
    chess.alt = lapis ? 'An ink illustration of a chess knight against a ' + (night ? 'blue' : 'gold') + ' sky' : originalSky;
    tickets.alt = lapis ? 'A ticket machine printing tokens on campus' : originalTickets;
    const label = 'Switch to ' + (night ? 'light' : 'dark') + ' theme';
    themeButton.setAttribute('aria-label', label);
    themeButton.title = label;
    const ink = lapis ? 'Vermilion' : 'Lapis';
    paletteButton.setAttribute('aria-label', 'Switch to ' + ink + ' palette');
    paletteButton.dataset.tip = 'Use ' + ink;
  }

  let pending = false;
  function switchColor(changePalette) {
    if (pending) return;
    const night = changePalette ? root.dataset.theme === 'night' : root.dataset.theme !== 'night';
    const lapis = changePalette ? root.dataset.palette !== 'lapis' : root.dataset.palette === 'lapis';
    const change = () => {
      apply(night, lapis);
      try {
        if (changePalette) localStorage.setItem('ishar:palette', root.dataset.palette);
        else localStorage.setItem('ishar:theme', root.dataset.theme);
      } catch {}
      if (changePalette && choice && location.protocol.startsWith('http')) {
        const url = new URL(location.href);
        url.searchParams.set('palette', root.dataset.palette);
        history.replaceState(history.state, '', url);
      }
    };
    if (motion.matches || !document.startViewTransition) return change();
    pending = true;
    const transition = document.startViewTransition(async () => {
      change();
      if (!changePalette) {
        await Promise.race([portrait.decode().catch(() => {}), new Promise(done => setTimeout(done, 350))]);
      }
    });
    transition.finished.finally(() => { pending = false; });
  }
  themeButton.addEventListener('click', () => switchColor(false));
  paletteButton.addEventListener('click', () => switchColor(true));
  apply(root.dataset.theme === 'night', palette === 'lapis');
}

function initNav() {
  const toggle = $('.menu');
  const nav = $('#navigation');
  const links = $$('a', nav);
  const sections = [...links.map(link => $(link.hash)), $('#contact')];
  const strokes = $$('#mi .initial');
  function open(value) {
    toggle.setAttribute('aria-expanded', value);
    toggle.setAttribute('aria-label', value ? 'Close navigation' : 'Open navigation');
    nav.classList.toggle('expanded', value);
  }
  toggle.addEventListener('click', () => open(!nav.classList.contains('expanded')));
  document.addEventListener('click', event => {
    if (!toggle.contains(event.target)) open(false);
  });
  document.addEventListener('focusin', event => {
    if (!event.target.closest('.masthead')) open(false);
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && nav.classList.contains('expanded')) {
      open(false);
      toggle.focus();
    }
  });
  matchMedia('(max-width: 740px)').addEventListener('change', () => open(false));
  let queued = false;
  function highlight() {
    queued = false;
    const ref = Math.max(120, innerHeight * .36);
    let index = 0;
    sections.forEach((section, i) => {
      if (section.getBoundingClientRect().top < ref) index = i;
    });
    if (innerHeight + scrollY >= root.scrollHeight - 3) index = links.length;
    strokes.forEach((stroke, i) => {
      stroke.classList.toggle('tracking', index > 0);
      stroke.classList.toggle('selected', i + 1 === index);
    });
    links.forEach((link, i) => {
      if (i === index) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
  }
  function queueHighlight() {
    if (!queued) requestAnimationFrame(highlight);
    queued = true;
  }
  addEventListener('scroll', queueHighlight, {passive: true});
  addEventListener('resize', queueHighlight);
  highlight();
}

function initClock() {
  const clock = $('#pkt');
  const format = new Intl.DateTimeFormat('en-GB', {
    timeZone: 'Asia/Karachi', hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23'
  });
  const tick = () => {
    const now = new Date();
    clock.dateTime = now.toISOString();
    clock.textContent = format.format(now);
  };
  tick();
  setInterval(tick, 1000);
  $('#year').textContent = new Date().getFullYear();
}

// Keep the fine ruling attached to the end of the name at different type
// sizes. Project the word's last stroke into the portrait's SVG coordinates.
function initPen() {
  const frame = $('.pen-frame');
  const name = $('.signature');
  const leads = $$('.inlines path', frame);
  const original = leads.map(p => p.getAttribute('d'));
  const caption = $('.arc-caption');
  const links = $$('.arc-link', frame);
  const small = matchMedia('(max-width: 740px)');

  function connect() {
    const area = frame.getBoundingClientRect();
    if (!area.width || small.matches) {
      leads.forEach((p, i) => p.setAttribute('d', original[i]));
      return;
    }
    const word = name.getBoundingClientRect();
    const em = parseFloat(getComputedStyle(name).fontSize);
    const factor = 630 / area.width;
    const x = (word.right - .116 * em - area.left) * factor;
    const y = (word.top + .577 * em - area.top) * factor;
    const limit = ($('.dek').getBoundingClientRect().top - area.top) * factor - 12;
    const offsets = [0, 7, 27, 52, 109];
    const ends = [[173,279], [165,303], [166,323], [167,344], [144,359]];
    const heights = [0, 17, 29, 41, 51];
    leads.forEach((path, i) => {
      const [ex, ey] = ends[i];
      const sx = x + offsets[i];
      const sy = Math.min(y + heights[i], limit);
      const dist = ex - sx;
      const lift = [39, 39, 31, 24, 16][i];
      const c1 = sx + dist * .255;
      const c2 = sx + dist * .628;
      const cy = sy - lift;
      const cy2 = ey - 19;
      const width = i ? 3 : 4;
      path.setAttribute('d', 'M' + sx + ' ' + sy + 'C' + c1 + ' ' + cy + ' ' + c2 + ' ' + cy2 + ' ' + ex + ' ' + ey +
        'C' + c2 + ' ' + (cy2 + width) + ' ' + c1 + ' ' + (cy + width * .68) + ' ' + sx + ' ' + sy + 'Z');
    });
  }
  connect();
  document.fonts?.ready.then(connect);
  if ('ResizeObserver' in window) {
    const observer = new ResizeObserver(connect);
    [name, frame, $('.intro')].forEach(el => observer.observe(el));
  } else addEventListener('resize', connect);
  small.addEventListener('change', connect);

  for (const link of links) {
    const target = $('.topbar a[href="#' + link.dataset.page + '"]');
    function show() {
      target?.classList.add('pointed');
      caption.textContent = link.getAttribute('aria-label');
      caption.classList.add('shown');
    }
    function hide() {
      target?.classList.remove('pointed');
      caption.classList.remove('shown');
    }
    link.addEventListener('pointerenter', show);
    link.addEventListener('pointerleave', hide);
    link.addEventListener('focus', show);
    link.addEventListener('blur', hide);
    link.addEventListener('click', hide);
  }

  // Reveal the next downstroke when a chapter first enters the page.
  if ('IntersectionObserver' in window && !motion.matches) {
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        entry.target.classList.add('written');
        observer.unobserve(entry.target);
      }
    }, {threshold: .35});
    $$('.heading').forEach(heading => observer.observe(heading));
  }
}

// A short oscilloscope trace leads into the interactive filter model.
function initTrace() {
  const key = $('.lab-key');
  const paths = $$('.trace path');
  let visible = false, frame, last = 0, hover = false;
  function draw(ms) {
    paths.forEach((path, i) => {
      const points = [];
      for (let x = 0; x <= 166; x += 2) {
        const t = x / 166;
        const envelope = Math.sin(Math.PI * t) ** 2;
        const phase = (hover ? 4 : 1.2) * tau * t - ms / (hover ? 760 : 1750) + i * .31;
        const y = 20 + (i - 2) * (hover ? 2.8 : 4.6) + envelope * (hover ? 12 : 7) * Math.sin(phase);
        points.push(x + ',' + y.toFixed(2));
      }
      path.setAttribute('d', 'M' + points.join('L'));
    });
  }
  function animate(ms) {
    if (ms - last >= 40) { draw(ms); last = ms; }
    frame = requestAnimationFrame(animate);
  }
  function refresh() {
    cancelAnimationFrame(frame);
    draw(0);
    if (visible && !document.hidden && !motion.matches) frame = requestAnimationFrame(animate);
  }
  key.addEventListener('pointerenter', () => { hover = true; });
  key.addEventListener('pointerleave', () => { hover = false; });
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    refresh();
  }).observe(key);
  motion.addEventListener('change', refresh);
  document.addEventListener('visibilitychange', refresh);
  refresh();
}

function initProjects() {
  const cards = $$('.project');
  const sheet = $('#project-sheet');
  let selected = 0;
  const controls = $$('[data-mode]');
  controls.forEach(button => button.addEventListener('click', () => {
    controls.forEach(item => item.setAttribute('aria-pressed', item === button));
    $('#work').classList.toggle('list', button.dataset.mode === 'list');
  }));
  function loadProject(index) {
    selected = index;
    const card = cards[index];
    $('#project-title').textContent = $('h3', card).textContent;
    $('#project-category').replaceChildren(...$('.meta', card).cloneNode(true).childNodes);
    $('#description').replaceChildren(...$('.notes', card).cloneNode(true).childNodes);
    $('#experiment').replaceChildren($('#' + card.id + '-demo').content.cloneNode(true));
    if (card.id === 'aether') {
      countMoves();
      initStudy();
    }
    if (card.id === 'oweek') queueDemo();
    if (!sheet.open) sheet.showModal();
    $('.dismiss', sheet).focus({preventScroll: true});
    sheet.scrollTop = 0;
  }
  cards.forEach((card, i) => card.addEventListener('click', event => {
    if (event.target.closest('a') || (document.getSelection()?.toString() && !event.target.closest('button'))) return;
    $('.open-project', card).focus({preventScroll: true});
    loadProject(i);
  }));
  $('#next-project').addEventListener('click', () => loadProject((selected + 1) % cards.length));
  for (const el of $$('dialog')) {
    $('.dismiss', el).addEventListener('click', () => el.close());
    el.addEventListener('click', event => { if (event.target === el) el.close(); });
  }
  root.classList.add('enhanced');
}

// Display only legal moves enumerated by Aether. A study ends after the tactic.
function initStudy() {
  const board = $('.study-board');
  const tabs = $$('.study-tabs button');
  const status = $('#study-status');
  const hint = $('#study-hint');
  const reset = $('#study-reset');
  const names = {p: 'pawn', r: 'rook', k: 'king', n: 'knight', q: 'queen'};
  const titles = ['Escape check', 'Win the queen', 'Mate in one'];
  const tips = [
    'Can the rook take the piece giving check?',
    'Find a knight check that attacks the queen too.',
    'Your king guards g7. Put the queen there.'
  ];
  const wins = ['Check escaped, queen won.', 'A queen for a knight. Good trade.', 'Checkmate on the hundredth half-move.'];
  const files = 'abcdefgh';
  const squares = new Map();
  let index, pieces, moves, goal, selected, last, pending, ended, solved;

  function activate(key, focus = false) {
    for (const [pos, button] of squares) button.tabIndex = pos === key ? 0 : -1;
    if (focus) squares.get(key).focus({preventScroll: true});
  }
  for (let rank = 8; rank >= 1; rank--) {
    for (const file of files) {
      const key = file + rank;
      const button = document.createElement('button');
      button.type = 'button';
      button.dataset.square = key;
      if ((files.indexOf(file) + rank) % 2) button.classList.add('dark');
      if (rank === 1) button.dataset.file = file;
      if (file === 'a') button.dataset.rank = rank;
      button.addEventListener('click', () => choose(key));
      button.addEventListener('keydown', event => {
        const d = {ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowDown: [0, -1], ArrowUp: [0, 1]}[event.key];
        if (!d) return;
        event.preventDefault();
        const next = files[files.indexOf(file) + d[0]] + (rank + d[1]);
        if (squares.has(next)) activate(next, true);
      });
      board.append(button);
      squares.set(key, button);
    }
  }

  function draw() {
    for (const [key, square] of squares) {
      const piece = pieces[key];
      const white = piece && piece === piece.toUpperCase();
      const legal = Boolean(selected && moves[selected + key]);
      const name = piece ? (white ? 'White ' : 'Black ') + names[piece.toLowerCase()] : 'empty';
      square.classList.toggle('last', last.includes(key));
      square.classList.toggle('target', legal);
      square.setAttribute('aria-pressed', selected === key);
      square.setAttribute('aria-label', key + ', ' + name + (legal ? ', legal destination' : ''));
      if (square.dataset.piece === (piece || '')) continue;
      square.dataset.piece = piece || '';
      square.innerHTML = piece
        ? '<svg aria-hidden="true" class="' + (white ? 'white' : 'black') + '"><use href="#piece-' + piece.toLowerCase() + '"/></svg>' : '';
    }
  }
  function start(number) {
    clearTimeout(pending);
    index = number;
    const study = aetherStudies[index];
    pieces = {};
    let offset = 0;
    for (const ch of study.fen.split(' ')[0]) {
      if (ch === '/') continue;
      if (Number(ch)) offset += Number(ch);
      else {
        pieces[files[offset % 8] + (8 - Math.floor(offset / 8))] = ch;
        offset++;
      }
    }
    moves = study.moves;
    goal = study.solution;
    selected = null;
    pending = null;
    ended = solved = false;
    last = '';
    tabs.forEach((tab, i) => tab.setAttribute('aria-pressed', index === i));
    $('#study-prompt').textContent = titles[index];
    status.textContent = ['White to move. Your king is in check.', 'White to move. You have two moves.', 'White to move. One more quiet move allows a draw.'][index];
    hint.textContent = 'Hint';
    hint.disabled = false;
    reset.textContent = 'Restart';
    activate(Object.keys(moves)[0].slice(0, 2));
    draw();
  }
  function play(uci) {
    const from = uci.slice(0, 2), to = uci.slice(2, 4);
    pieces[to] = pieces[from];
    delete pieces[from];
    last = uci;
    selected = null;
    draw();
    const piece = $('svg', squares.get(to));
    if (motion.matches || !piece?.animate) return;
    const dx = (files.indexOf(from[0]) - files.indexOf(to[0])) * 100;
    const dy = (Number(to[1]) - Number(from[1])) * 100;
    piece.animate([{transform: 'translate(' + dx + '%, ' + dy + '%)'}, {transform: 'none'}], {duration: 200, easing: 'ease-out'});
  }
  function choose(key) {
    activate(key);
    if (pending || ended) return;
    const uci = selected ? selected + key : null;
    if (!selected || !moves[uci]) {
      if (selected === key) selected = null;
      else if (Object.keys(moves).some(move => move.startsWith(key))) selected = key;
      else status.textContent = 'Select a white piece, then a highlighted square.';
      draw();
      return;
    }
    const [san, reply, response, follow] = moves[uci];
    play(uci);
    hint.disabled = true;
    const finish = () => {
      pending = null;
      if (!board.isConnected || !$('#project-sheet').open) return;
      if (response) play(reply);
      const line = san + (response ? ' ' + response : '') + ' — ';
      if (follow) {
        goal = 'f6h7';
        moves = follow;
        status.textContent = line + 'Black moved out of check. Finish the fork.';
        hint.disabled = false;
        return;
      }
      ended = true;
      solved = uci === goal;
      const retry = ['The queen survives. Can you take it?', 'Try to attack both pieces.', 'Draw. Can you find mate?'];
      status.textContent = line + (solved ? wins[index] : retry[index]);
      if (solved) {
        hint.disabled = false;
        hint.textContent = index === 2 ? 'First puzzle' : 'Next puzzle';
      } else reset.textContent = 'Try again';
    };
    if (response && !motion.matches) {
      status.textContent = san + ' — Aether replies…';
      pending = setTimeout(finish, 450);
    } else finish();
  }
  tabs.forEach((tab, i) => tab.addEventListener('click', () => start(i)));
  reset.addEventListener('click', () => start(index));
  hint.addEventListener('click', () => {
    if (solved) return start((index + 1) % tabs.length);
    selected = goal.slice(0, 2);
    status.textContent = goal === 'f6h7' ? 'The knight can take the queen on h7.' : tips[index];
    draw();
    activate(selected, true);
  });
  start(0);
}

function countMoves() {
  const sequences = [1, 20, 400, 8902, 197281, 4865609, 119060324];
  const slider = $('#depth');
  function change() {
    $('#leaves').textContent = sequences[slider.value].toLocaleString('en-US');
    $('#depth-label').textContent = slider.value + (slider.value === '1' ? ' ply' : ' plies');
  }
  slider.addEventListener('input', change);
  change();
}

function queueDemo() {
  const queue = ['01', '02'];
  let issued = 2;
  const issue = $('#issue'), call = $('#call');
  const update = () => {
    issue.disabled = queue.length >= 5;
    issue.textContent = issue.disabled ? 'Queue full' : 'Issue token';
    call.disabled = !queue.length;
    $('#waiting').textContent = queue.join(', ') || 'Empty';
  };
  issue.addEventListener('click', () => {
    queue.push(String(++issued).padStart(2, '0'));
    update();
  });
  call.addEventListener('click', () => {
    $('#serving').textContent = queue.shift();
    update();
  });
}

// Exact periodic steady-state solution for an ideal RC low-pass circuit.
function filterResponse(f, r, c, square, high = false) {
  const rc = r * c;
  const k = tau * f * rc;
  const capPeak = Math.tanh(1 / (4 * f * rc));
  const peak = square ? (high ? 1 + capPeak : capPeak) : (high ? k : 1) / Math.hypot(1, k);
  const phase = high ? Math.atan2(1, k) : -Math.atan(k);
  const sample = cycle => {
    if (!square) return [Math.sin(cycle * tau), peak * Math.sin(cycle * tau + phase)];
    const half = Math.floor(cycle * 2);
    const sign = half % 2 ? -1 : 1;
    const elapsed = (cycle - half / 2) / f;
    const resistor = (1 + capPeak) * Math.exp(-elapsed / rc);
    return [sign, sign * (high ? resistor : 1 - resistor)];
  };
  return {fc: 1 / (tau * rc), peak, sample};
}

function withUnit(value, unit) {
  const units = [[1e6, 'M'], [1e3, 'k'], [1, ''], [1e-3, 'm'], [1e-6, 'µ'], [1e-9, 'n']];
  const [factor, prefix] = units.find(([n]) => value >= n * .999999) || units.at(-1);
  return Number((value / factor).toPrecision(3)) + ' ' + prefix + unit;
}

// M1 M0 select the pattern. S2 S1 S0 address a row in its truth table.
// Run advances the three virtual switches, not a counter in the circuit.
function initMotor() {
  const panel = $('#bench');
  const switches = $$('[data-bit]', panel);
  const leds = $$('.coil', panel);
  const rotor = $('#rotor');
  const run = $('#step-run');
  const once = $('#step-once');
  const modes = ['One coil', 'Two coils', 'Half step', 'Off'];
  const patterns = [
    ['A', 'B', 'C', 'D'],
    ['AB', 'BC', 'CD', 'DA'],
    ['A', 'AB', 'B', 'BC', 'C', 'CD', 'D', 'DA'],
    ['']
  ];
  let inputs = 0b10001;
  let bearing = 45;
  let interval = null;
  function paint() {
    const mode = inputs >> 3;
    const step = inputs & 7;
    const row = patterns[mode];
    const active = row[step % row.length];
    if (active) {
      const target = 45 * patterns[2].indexOf(active);
      // Preserve the short rotation through the wrap from DA to A.
      bearing += (((target - bearing) % 360 + 900) % 360) - 180;
      rotor.style.transform = 'rotate(' + bearing + 'deg)';
    }
    rotor.style.opacity = active ? '1' : '.25';
    leds.forEach(led => led.classList.toggle('on', active.includes(led.dataset.coil)));
    switches.forEach(button => {
      const bit = (inputs >> Number(button.dataset.bit)) & 1;
      button.setAttribute('aria-pressed', Boolean(bit));
      button.textContent = bit;
    });
    $('#active-coils').textContent = active.split('').join(' + ') || 'None';
    $('#drive-mode').textContent = modes[mode];
    $('#step-index').textContent = '0' + step;
    run.disabled = once.disabled = !active;
    if (!interval) $('#motor-status').textContent = active
      ? modes[mode] + ', step ' + step + ', active ' + active.split('').join(' and ')
      : 'Outputs off. Flip a mode switch to start.';
  }
  function stop() {
    clearInterval(interval);
    interval = null;
    run.textContent = 'Run';
  }
  function advance() {
    inputs = (inputs & 24) | ((inputs + 1) & 7);
    paint();
  }
  switches.forEach(button => button.addEventListener('click', () => {
    stop();
    inputs ^= 1 << Number(button.dataset.bit);
    paint();
  }));
  once.addEventListener('click', () => { stop(); advance(); });
  run.addEventListener('click', () => {
    if (interval) { stop(); paint(); return; }
    run.textContent = 'Pause';
    interval = setInterval(advance, 700);
    advance();
  });
  document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); });
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(entries => {
      if (!entries[0].isIntersecting) stop();
    }).observe(panel);
  }
  paint();
}

function initLab() {
  const lab = $('#lab');
  const sliders = $$('input', lab);
  const buttons = $$('[data-wave]', lab);
  const filters = $$('[data-filter]', lab);
  let high = false;
  let square = true;
  function trace() {
    const [f, r, c] = sliders.map(slider => 10 ** Number(slider.value));
    const {fc, peak, sample} = filterResponse(f, r, c, square, high);
    const signals = ['', ''];
    const scale = square && high ? 44 : 88;
    for (let x = 0; x <= 600; x++) {
      const voltages = sample(x / 200);
      // A square-wave edge is vertical. The high-pass output jumps by
      // the same voltage, while the voltage across C stays continuous.
      if (square && x && x % 100 === 0) {
        const before = sample(x / 200 - 1e-12);
        signals[0] += 'L' + x + ',' + (110 - before[0] * scale).toFixed(3);
        if (high) signals[1] += 'L' + x + ',' + (110 - before[1] * scale).toFixed(3);
      }
      voltages.forEach((voltage, index) => {
        const y = (110 - voltage * scale).toFixed(3);
        signals[index] += (x ? 'L' : 'M') + x + ',' + y;
      });
    }
    $('#input-trace').setAttribute('d', signals[0]);
    $('#output-trace').setAttribute('d', signals[1]);
    $('#scale').textContent = (scale === 44 ? '1.25' : '0.625') + ' V/div · ' + withUnit(1 / (4 * f), 's') + '/div';
    const labels = [withUnit(f, 'Hz'), withUnit(r, 'Ω'), withUnit(c, 'F')];
    ['#freq', '#res', '#cap'].forEach((selector, i) => {
      $(selector).value = labels[i];
      sliders[i].setAttribute('aria-valuetext', labels[i]);
    });
    $('#lab-title').textContent = high ? 'RC high-pass filter' : 'RC low-pass filter';
    $('#series').setAttribute('href', high ? '#c-part' : '#r-part');
    $('#shunt').setAttribute('href', high ? '#r-part' : '#c-part');
    const serial = high ? labels[2] : labels[1];
    const shunt = high ? labels[1] : labels[2];
    $('#series-value').textContent = serial;
    $('#shunt-value').textContent = shunt;
    $('.circuit').setAttribute('aria-label', serial + ' in series, ' + shunt + ' from output to ground');
    filters.forEach(btn => btn.setAttribute('aria-pressed', (btn.dataset.filter === 'high') === high));
    $('#cutoff').textContent = withUnit(fc, 'Hz');
    $('#vpp').textContent = withUnit(2 * peak, 'V');
    buttons.forEach(btn => btn.setAttribute('aria-pressed', (btn.dataset.wave === 'square') === square));
  }
  sliders.forEach(slider => slider.addEventListener('input', trace));
  buttons.forEach(btn => btn.addEventListener('click', () => {
    square = btn.dataset.wave === 'square';
    trace();
  }));
  filters.forEach(btn => btn.addEventListener('click', () => {
    high = btn.dataset.filter === 'high';
    trace();
  }));
  $('#reset').addEventListener('click', () => {
    high = false;
    sliders.forEach(slider => { slider.value = slider.defaultValue; });
    square = true;
    trace();
  });
  document.addEventListener('click', event => {
    if (event.target.closest('[data-lab]')) {
      trace();
      lab.showModal();
      lab.scrollTop = 0;
    }
  });
}

// 8N1, least significant bit first. Timing counts all bytes, the display shows the last five.
function frameLevels(bytes) {
  const bits = [];
  for (const byte of bytes) {
    bits.push(0);
    for (let n = 0; n < 8; n++) bits.push((byte >> n) & 1);
    bits.push(1);
  }
  return bits;
}

function initMessage() {
  const msg = $('#msg');
  function encode() {
    const example = !msg.value;
    const bytes = new TextEncoder().encode(msg.value || 'ISHAR');
    const shown = Array.from(bytes.slice(-5));
    const bits = frameLevels(shown);
    let path = 'M0 8H30';
    bits.forEach((bit, i) => {
      path += 'V' + (bit ? 8 : 46) + 'H' + (30 + (i + 1) * 10);
    });
    $('.uart path').setAttribute('d', path + 'V8H560');
    $('#hex').textContent = (bytes.length > 5 ? '… ' : '') + shown.map(byte => byte.toString(16).toUpperCase().padStart(2, '0')).join(' ');
    $('#timing').textContent = example ? 'ISHAR / example' : bytes.length + ' B / ' + (1000 * 10 * bytes.length / 9600).toFixed(2) + ' ms';
    msg.setCustomValidity('');
  }
  encode();
  msg.addEventListener('input', encode);
  $('#sender').addEventListener('submit', event => {
    event.preventDefault();
    if (!msg.value.trim()) {
      msg.setCustomValidity('Write a message first.');
      msg.reportValidity();
      return;
    }
    location.href = 'mailto:' + email + '?subject=Hello%20Ishar&body=' + encodeURIComponent(msg.value);
  });
  let restore;
  $('#copy-btn').addEventListener('click', async event => {
    const icon = $('use', event.currentTarget);
    clearTimeout(restore);
    try {
      await navigator.clipboard.writeText(email);
      icon.setAttribute('href', '#check');
      $('#copied').textContent = 'Email copied';
    } catch {
      const range = document.createRange();
      range.selectNodeContents($('.address a'));
      const selection = getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      $('#copied').textContent = 'Email selected, copy manually';
    }
    restore = setTimeout(() => {
      $('#copied').textContent = '';
      icon.setAttribute('href', '#copy');
    }, 2700);
  });
}

// This experiment is an enhancement. Keep the bio and CV usable without JS.
function initTypeTester() {
  const cv = $('.bio-text .source');
  const actions = document.createElement('div');
  actions.className = 'bio-actions';
  cv.before(actions);
  actions.innerHTML = `<button id="try-ink" class="source js-only" type="button" aria-haspopup="dialog" aria-controls="type-sheet">Try Ishar Ink Studio <svg class="ico" aria-hidden="true"><use href="#up-right"/></svg></button>`;
  actions.append(cv);
  document.body.insertAdjacentHTML('beforeend', `
  <dialog id="type-sheet" aria-labelledby="type-heading">
    <div class="sheet">
      <div class="sheet-head">
        <div class="meta">Typeface specimen</div>
        <button type="button" class="icon-button dismiss" aria-label="Close type tester"><svg class="ico"><use href="#close"/></svg></button>
      </div>
      <h2 id="type-heading">Ishar Ink Studio</h2>
      <p>The letters on this site follow the pressure of my marker. Type your name and move the sliders to see how the strokes change.</p>
      <label class="meta" for="ink-text">Sample text</label>
      <input id="ink-text" type="text" autocomplete="off" maxlength="64" value="Muhammad Ishar" placeholder="Type your name" dir="auto">
      <div id="ink-proof" aria-hidden="true" dir="auto">Muhammad Ishar</div>
      <div class="ink-sliders">
        <label for="ink-weight">Pressure <output id="ink-weight-value" for="ink-weight">400</output>
          <input type="range" min="400" max="700" value="400" id="ink-weight">
        </label>
        <label for="ink-cut">Optical size <output id="ink-cut-value" for="ink-cut">84 pt</output>
          <input type="range" min="14" max="84" value="84" id="ink-cut">
        </label>
      </div>
      <div class="ink-choices">
        <label><input type="checkbox" id="ink-ligature"> Join “Ishar”</label>
        <button id="ink-reset" type="button" class="source">Reset</button>
      </div>
    </div>
  </dialog>`);
  const dialog = $('#type-sheet');
  const sample = $('#ink-text');
  const proof = $('#ink-proof');
  const weight = $('#ink-weight');
  const cut = $('#ink-cut');
  const ligature = $('#ink-ligature');
  function preview() {
    proof.textContent = sample.value.trim() || sample.placeholder;
    proof.style.fontWeight = weight.value;
    proof.style.fontVariationSettings = '"opsz" ' + cut.value;
    proof.style.fontVariantLigatures = ligature.checked ? 'discretionary-ligatures' : 'normal';
    $('#ink-weight-value').value = weight.value;
    $('#ink-cut-value').value = cut.value + ' pt';
  }
  $('#try-ink').addEventListener('click', () => {
    preview();
    dialog.showModal();
    dialog.scrollTop = 0;
  });
  dialog.addEventListener('input', preview);
  $('#ink-reset').addEventListener('click', () => {
    for (const control of [sample, weight, cut]) control.value = control.defaultValue;
    ligature.checked = false;
    preview();
  });
}

initTheme();
initNav();
initTypeTester();
initClock();
initProjects();
initLab();
initMotor();
initMessage();
root.classList.add('ready');
initPen();
initTrace();
