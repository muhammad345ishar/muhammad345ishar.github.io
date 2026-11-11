// Everything on the page is readable without this file. It adds the theme
// switch, the mobile menu, scroll behaviour, the copy buttons, and the UART
// transmitter in the contact section.

const EMAIL = 'm_ishar@icloud.com';
const root = document.documentElement;
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

// ---------- Theme: "sheet" (light) or "board" (dark) ----------
// The inline script in <head> already chose a theme before first paint.
const themeSwitch = document.querySelector('.theme-switch');
const themeColor = document.querySelector('meta[name="theme-color"]');
const systemDark = window.matchMedia('(prefers-color-scheme: dark)');

function savedTheme() {
  try {
    const theme = localStorage.getItem('theme');
    return theme === 'sheet' || theme === 'board' ? theme : null;
  } catch {
    return null;
  }
}

function applyTheme(theme) {
  root.dataset.theme = theme;
  themeSwitch.setAttribute('aria-checked', String(theme === 'board'));
  themeColor.content = theme === 'board' ? '#0b100e' : '#f1f2ee';
}

applyTheme(root.dataset.theme === 'board' ? 'board' : 'sheet');
themeSwitch.addEventListener('click', () => {
  const theme = root.dataset.theme === 'board' ? 'sheet' : 'board';
  applyTheme(theme);
  try { localStorage.setItem('theme', theme); } catch { /* the choice lasts for this visit */ }
});
// Follow the system until the visitor makes a choice of their own.
systemDark.addEventListener('change', event => {
  if (!savedTheme()) applyTheme(event.matches ? 'board' : 'sheet');
});

// ---------- Mobile navigation ----------
const menuToggle = document.querySelector('.menu-toggle');
const mobileNav = document.querySelector('#mobile-nav');

function closeMenu() {
  mobileNav.hidden = true;
  menuToggle.setAttribute('aria-expanded', 'false');
  menuToggle.setAttribute('aria-label', 'Open navigation');
}
closeMenu();
menuToggle.addEventListener('click', () => {
  const isOpen = menuToggle.getAttribute('aria-expanded') === 'true';
  mobileNav.hidden = isOpen;
  menuToggle.setAttribute('aria-expanded', String(!isOpen));
  menuToggle.setAttribute('aria-label', isOpen ? 'Open navigation' : 'Close navigation');
});
mobileNav.querySelectorAll('a').forEach(link => link.addEventListener('click', closeMenu));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && !mobileNav.hidden) {
    closeMenu();
    menuToggle.focus();
  }
});
window.matchMedia('(min-width: 901px)').addEventListener('change', event => {
  if (event.matches) closeMenu();
});

// ---------- Mark the section being read in the navigation ----------
const navLinks = [...document.querySelectorAll('.nav a, .mobile-nav a')];
function markCurrent(id) {
  navLinks.forEach(link => {
    if (link.getAttribute('href') === `#${id}`) link.setAttribute('aria-current', 'true');
    else link.removeAttribute('aria-current');
  });
}

if ('IntersectionObserver' in window) {
  // A section is "current" while it crosses a thin band just above mid-screen.
  const spy = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) markCurrent(entry.target.id);
    });
  }, { rootMargin: '-40% 0px -55% 0px' });
  document.querySelectorAll('main > section[id]').forEach(section => spy.observe(section));

  // ---------- Reveal sections as they arrive ----------
  // The class is added here, so content stays visible if this script never runs.
  root.classList.add('reveal-ready');
  const reveal = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add('in');
      reveal.unobserve(entry.target);
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
  document.querySelectorAll('.reveal').forEach(element => reveal.observe(element));
}

// ---------- Copy the email address ----------
let toastTimer;
function notify(message) {
  const toast = document.querySelector('#toast');
  clearTimeout(toastTimer);
  toast.textContent = message;
  toast.classList.add('visible');
  toastTimer = setTimeout(() => toast.classList.remove('visible'), 3400);
}
document.querySelectorAll('[data-copy-email]').forEach(button => {
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(EMAIL);
      notify('Email copied. A hello is a good place to start.');
    } catch {
      notify(`You can copy this address: ${EMAIL}`);
    }
  });
});

document.querySelector('#year').textContent = new Date().getFullYear();

// ---------- UART transmitter ----------
// A typed message is drawn the way a serial line would carry it: for each
// byte, one start bit (low), eight data bits (least significant first), and
// one stop bit (high). The line rests high between frames.
const IDLE_BITS = 2;
const BITS_PER_BYTE = 10;
const BAUD = 9600;

function frameLevels(bytes) {
  const levels = [];
  for (const byte of bytes) {
    levels.push(0);
    for (let bit = 0; bit < 8; bit++) levels.push((byte >> bit) & 1);
    levels.push(1);
  }
  return levels;
}

// Levels become one SVG path in a viewBox that is `levels.length` wide and 10 tall.
function tracePath(levels) {
  const y = level => (level ? 1.5 : 8.5);
  let current = levels[0];
  let d = `M0 ${y(current)}`;
  levels.forEach((level, index) => {
    if (level === current) return;
    d += `H${index}V${y(level)}`;
    current = level;
  });
  return `${d}H${levels.length}`;
}

function byteLabel(byte) {
  if (byte === 0x20) return '␣';
  if (byte > 0x20 && byte < 0x7f) return String.fromCharCode(byte);
  return '';
}

const form = document.querySelector('#tx');
const input = document.querySelector('#tx-input');
const trace = form.querySelector('.tx-trace');
const traceSvg = trace.querySelector('svg');
const decode = form.querySelector('.tx-decode');
const stats = document.querySelector('#tx-stats');
const state = document.querySelector('#tx-state');
const encoder = new TextEncoder();

function decodeCell(width, byte) {
  const cell = document.createElement('li');
  cell.style.setProperty('--w', width);
  if (byte === undefined) {
    cell.className = 'idle';
    return cell;
  }
  const hex = document.createElement('span');
  hex.textContent = `0x${byte.toString(16).toUpperCase().padStart(2, '0')}`;
  cell.append(hex);
  const label = byteLabel(byte);
  if (label) {
    const character = document.createElement('b');
    character.textContent = label;
    cell.append(character);
  }
  return cell;
}

function renderFrame() {
  const bytes = [...encoder.encode(input.value)];
  // The bit width stays readable: show as many of the latest bytes as fit.
  const capacity = Math.max(3, Math.min(12, Math.floor(trace.clientWidth / 92)));
  const visible = bytes.slice(-capacity);
  const units = capacity * BITS_PER_BYTE + IDLE_BITS * 2;
  const tail = units - IDLE_BITS - visible.length * BITS_PER_BYTE;
  const levels = [
    ...Array(IDLE_BITS).fill(1),
    ...frameLevels(visible),
    ...Array(tail).fill(1)
  ];

  trace.style.setProperty('--bits', units);
  traceSvg.setAttribute('viewBox', `0 0 ${units} 10`);
  traceSvg.querySelector('path').setAttribute('d', tracePath(levels));
  decode.replaceChildren(
    decodeCell(IDLE_BITS),
    ...visible.map(byte => decodeCell(BITS_PER_BYTE, byte)),
    decodeCell(tail)
  );

  const bits = bytes.length * BITS_PER_BYTE;
  const milliseconds = (bits / BAUD * 1000).toFixed(1);
  const hidden = bytes.length - visible.length;
  stats.textContent = bytes.length
    ? `${bytes.length} ${bytes.length === 1 ? 'byte' : 'bytes'} · ${bits} bits · ${milliseconds} ms at ${BAUD} baud${hidden ? ` · showing the last ${visible.length}` : ''}`
    : '0 bytes on the wire.';
  state.textContent = bytes.length ? 'Frame ready' : 'Line idle';
}

input.addEventListener('input', renderFrame);
if ('ResizeObserver' in window) new ResizeObserver(renderFrame).observe(trace);
renderFrame();

form.addEventListener('submit', event => {
  event.preventDefault();
  const message = input.value.trim();
  const mailto = `mailto:${EMAIL}?subject=${encodeURIComponent('Hello from your portfolio')}${message ? `&body=${encodeURIComponent(message)}` : ''}`;
  state.textContent = 'Transmitting';
  form.classList.add('sending');
  // Let the sweep cross the trace before the email app takes focus.
  setTimeout(() => {
    form.classList.remove('sending');
    state.textContent = 'Handed to your email app';
    window.location.href = mailto;
  }, reducedMotion.matches ? 0 : 640);
});
