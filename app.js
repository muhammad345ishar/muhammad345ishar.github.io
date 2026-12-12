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
  function apply(night) {
    root.dataset.theme = night ? 'night' : 'day';
    const path = 'assets/ink/' + (night ? 'night' : 'ishar');
    portrait.srcset = path + '-small.webp 680w, ' + path + '.webp 1254w';
    portrait.src = path + '.webp';
    color.content = night ? '#141413' : '#f8f6ef';
    const label = 'Switch to ' + (night ? 'light' : 'dark') + ' theme';
    themeButton.setAttribute('aria-label', label);
    themeButton.title = label;
  }
  let pending = false;
  themeButton.addEventListener('click', () => {
    if (pending) return;
    const night = root.dataset.theme !== 'night';
    const change = () => {
      apply(night);
      try { localStorage.setItem('ishar:theme', root.dataset.theme); } catch {}
    };
    if (motion.matches || !document.startViewTransition) return change();
    pending = true;
    const bounds = themeButton.getBoundingClientRect();
    root.style.setProperty('--origin', (bounds.x + bounds.width / 2) + 'px ' + (bounds.y + bounds.height / 2) + 'px');
    const transition = document.startViewTransition(async () => {
      change();
      await Promise.race([portrait.decode().catch(() => {}), new Promise(done => setTimeout(done, 350))]);
    });
    transition.finished.finally(() => { pending = false; });
  });
  apply(root.dataset.theme === 'night');
}

function initNav() {
  const toggle = $('.menu');
  const nav = $('#navigation');
  const links = $$('a', nav);
  const sections = [...links.map(link => $(link.hash)), $('#contact')];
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
        const envelope = Math.sin(Math.PI * t) ** 3;
        const phase = (hover ? 6 : 4) * tau * t - ms / 820 + i * .83;
        const y = 20 + envelope * (10 + 3 * i) * Math.sin(phase);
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
    if (card.id === 'aether') countMoves();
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
function filterResponse(f, r, c, square) {
  const rc = r * c;
  const omegaRC = tau * f * rc;
  const peak = square ? Math.tanh(1 / (4 * f * rc)) : 1 / Math.hypot(1, omegaRC);
  const phase = Math.atan(omegaRC);
  const sample = cycle => {
    if (!square) return [Math.sin(cycle * tau), peak * Math.sin(cycle * tau - phase)];
    const half = Math.floor(cycle * 2);
    const sign = half % 2 ? -1 : 1;
    const elapsed = (cycle - half / 2) / f;
    return [sign, sign * (1 - (1 + peak) * Math.exp(-elapsed / rc))];
  };
  return {fc: 1 / (tau * rc), peak, sample};
}

function withUnit(value, unit) {
  const units = [[1e6, 'M'], [1e3, 'k'], [1, ''], [1e-3, 'm'], [1e-6, 'µ'], [1e-9, 'n']];
  const [factor, prefix] = units.find(([n]) => value >= n * .999999) || units.at(-1);
  return Number((value / factor).toPrecision(3)) + ' ' + prefix + unit;
}

function initLab() {
  const lab = $('#lab');
  const sliders = $$('input', lab);
  const buttons = $$('[data-wave]', lab);
  let square = true;
  function trace() {
    const [f, r, c] = sliders.map(slider => 10 ** Number(slider.value));
    const {fc, peak, sample} = filterResponse(f, r, c, square);
    const signals = ['', ''];
    let prev;
    for (let x = 0; x <= 600; x++) {
      const voltages = sample(x / 200);
      if (square && x && x % 100 === 0) signals[0] += 'L' + x + ',' + prev;
      voltages.forEach((voltage, index) => {
        const y = (110 - voltage * 88).toFixed(3);
        signals[index] += (x ? 'L' : 'M') + x + ',' + y;
        if (!index) prev = y;
      });
    }
    $('#input-trace').setAttribute('d', signals[0]);
    $('#output-trace').setAttribute('d', signals[1]);
    $('#scale').textContent = withUnit(1 / (4 * f), 's') + '/div';
    const labels = [withUnit(f, 'Hz'), withUnit(r, 'Ω'), withUnit(c, 'F')];
    ['#freq', '#res', '#cap'].forEach((selector, i) => {
      $(selector).value = labels[i];
      sliders[i].setAttribute('aria-valuetext', labels[i]);
    });
    $('#cutoff').textContent = withUnit(fc, 'Hz');
    $('#vpp').textContent = withUnit(2 * peak, 'V');
    buttons.forEach(btn => btn.setAttribute('aria-pressed', (btn.dataset.wave === 'square') === square));
  }
  sliders.forEach(slider => slider.addEventListener('input', trace));
  buttons.forEach(btn => btn.addEventListener('click', () => {
    square = btn.dataset.wave === 'square';
    trace();
  }));
  $('#reset').addEventListener('click', () => {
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
    $('#timing').textContent = example ? 'ISHAR · example' : bytes.length + ' B · ' + (1000 * 10 * bytes.length / 9600).toFixed(2) + ' ms';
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
      $('#copied').textContent = 'Email selected · copy manually';
    }
    restore = setTimeout(() => {
      $('#copied').textContent = '';
      icon.setAttribute('href', '#copy');
    }, 2700);
  });
}

initTheme();
initNav();
initClock();
initProjects();
initLab();
initMessage();
root.classList.add('ready');
initTrace();
