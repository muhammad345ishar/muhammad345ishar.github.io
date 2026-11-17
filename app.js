// Everything on the page is readable without this file. It adds the movement:
// the live circuit in the hero, pointer effects, scroll-driven effects, the
// mobile menu, the copy buttons, and the UART transmitter.

const EMAIL = 'm_ishar@icloud.com';
const root = document.documentElement;
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
const finePointer = window.matchMedia('(hover: hover) and (pointer: fine)');
const clamp = (value, low, high) => Math.min(Math.max(value, low), high);

// ---------- Toast ----------
let toastTimer;
function notify(message) {
  const toast = document.querySelector('#toast');
  clearTimeout(toastTimer);
  toast.textContent = message;
  toast.classList.add('visible');
  toastTimer = setTimeout(() => toast.classList.remove('visible'), 3400);
}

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

// ---------- Navigation: a pill slides to the section being read ----------
const nav = document.querySelector('.nav');
const navLinks = [...document.querySelectorAll('.nav a, .mobile-nav a')];
let currentSection = '';

function placePill() {
  const link = nav.querySelector(`a[href="#${currentSection}"]`);
  nav.style.setProperty('--pill-on', link ? 1 : 0);
  if (!link) return;
  nav.style.setProperty('--pill-x', `${link.offsetLeft}px`);
  nav.style.setProperty('--pill-w', `${link.offsetWidth}px`);
}
function markCurrent(id) {
  currentSection = id;
  navLinks.forEach(link => {
    if (link.getAttribute('href') === `#${id}`) link.setAttribute('aria-current', 'true');
    else link.removeAttribute('aria-current');
  });
  placePill();
}
window.addEventListener('resize', placePill);

if ('IntersectionObserver' in window) {
  // A section is "current" while it crosses a thin band just above mid-screen.
  const spy = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) markCurrent(entry.target.id);
    });
  }, { rootMargin: '-40% 0px -55% 0px' });
  document.querySelectorAll('main > section[id]').forEach(section => spy.observe(section));

  // Sections ease in once. The class is added here, so content stays visible
  // if this script never runs.
  root.classList.add('reveal-ready');
  const reveal = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add('in');
      reveal.unobserve(entry.target);
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
  document.querySelectorAll('.reveal').forEach(element => reveal.observe(element));

  // The pictures only float and glow while they are on screen.
  const stage = new IntersectionObserver(entries => {
    entries.forEach(entry => entry.target.classList.toggle('is-paused', !entry.isIntersecting));
  }, { rootMargin: '80px 0px' });
  document.querySelectorAll('.has-shot').forEach(element => {
    element.classList.add('is-paused');
    stage.observe(element);
  });
}

// ---------- Scroll-driven effects ----------
const progressBar = document.querySelector('.progress');
const stack = document.querySelector('.stack');
const cards = [...document.querySelectorAll('.card')];
const statement = document.querySelector('.statement');
const words = [...statement.querySelectorAll('.w')];
const timeline = document.querySelector('.timeline');
const timelineItems = [...timeline.querySelectorAll('.t-item')];
let litWords = -1;

statement.classList.add('words-ready');
timeline.classList.add('timeline-ready');

// Where each card rests once it has stuck (matches `top` in styles.css).
const restingTop = index => 80 + 12 * index;

// Cards only stack when every card fits on screen below its resting place.
function checkStack() {
  stack.classList.remove('no-stack');
  const tooTall = cards.some((card, index) => card.offsetHeight > window.innerHeight - restingTop(index) - 16);
  stack.classList.toggle('no-stack', tooTall);
}

// The picture's three movements, and the property each one moves.
const motions = { 'shot-float': ['float', 'translate'], 'shot-glow': ['glow', 'opacity'], 'shot-dust': ['dust', 'translate'] };

// Stops a card's picture where it is (styles.css keeps it there with the
// --hold-* values), and notes how far through each movement it was, so it
// carries on from the same spot (--resume-*) when the card is uncovered.
function holdStill(card, still) {
  if (card.classList.contains('is-covered') === still) return;
  if (still) {
    // Read everything first: writing a --resume-* value restyles the movements
    // that are still running, which would move them before they are read.
    const held = {};
    card.getAnimations({ subtree: true }).forEach(animation => {
      const motion = motions[animation.animationName];
      if (!motion) return;
      const [name, property] = motion;
      const { target, pseudoElement } = animation.effect;
      const progress = animation.effect.getComputedTiming().progress || 0;
      held[name] = [getComputedStyle(target, pseudoElement)[property], Math.round(progress * animation.effect.getTiming().duration)];
    });
    // A movement that is not running (the glow, while the pointer is on it)
    // rests at its start and starts from there again.
    Object.values(motions).forEach(([name]) => {
      const [value, elapsed = 0] = held[name] || [];
      if (value === undefined) card.style.removeProperty(`--hold-${name}`);
      else card.style.setProperty(`--hold-${name}`, value);
      card.style.setProperty(`--resume-${name}`, `${-elapsed}ms`);
    });
  }
  card.classList.toggle('is-covered', still);
}

function updateScroll() {
  const scrollable = root.scrollHeight - window.innerHeight;
  progressBar.style.setProperty('--progress', scrollable > 0 ? clamp(window.scrollY / scrollable, 0, 1) : 0);

  // Each card shrinks and dims by how many later cards have slid over it.
  if (getComputedStyle(cards[0]).position === 'sticky') {
    const cover = cards.map((card, index) => {
      return clamp(1 - (card.getBoundingClientRect().top - restingTop(index)) / card.offsetHeight, 0, 1);
    });
    cards.forEach((card, index) => {
      const depth = cover.slice(index + 1).reduce((sum, value) => sum + value, 0);
      card.style.setProperty('--p', depth.toFixed(3));
      // A card holds its picture still once the next card starts to slide over
      // it. When GPU memory runs short, browsers drop moving pictures that sit
      // under a sticky card, and the picture shows up blank.
      holdStill(card, (cover[index + 1] || 0) > 0);
    });
  } else {
    cards.forEach(card => {
      card.style.removeProperty('--p');
      holdStill(card, false);
    });
  }

  // The statement lights up word by word on its way up the screen.
  const box = statement.getBoundingClientRect();
  const start = window.innerHeight * 0.88;
  const end = window.innerHeight * 0.3;
  const lit = Math.round(clamp((start - box.top) / (start - end), 0, 1) * words.length);
  if (lit !== litWords) {
    litWords = lit;
    words.forEach((word, index) => word.classList.toggle('lit', index < lit));
  }

  // The timeline fills, and each stop switches on as the fill reaches it.
  const line = timeline.getBoundingClientRect();
  const fill = clamp((window.innerHeight * 0.72 - line.top) / line.height, 0, 1);
  timeline.style.setProperty('--fill', fill.toFixed(3));
  timelineItems.forEach(item => item.classList.toggle('on', item.offsetTop + 12 <= fill * line.height + 4));
}

let scrollQueued = false;
function queueScroll() {
  if (scrollQueued) return;
  scrollQueued = true;
  requestAnimationFrame(() => {
    scrollQueued = false;
    updateScroll();
  });
}
window.addEventListener('scroll', queueScroll, { passive: true });
window.addEventListener('resize', () => {
  checkStack();
  queueScroll();
});
checkStack();
updateScroll();
// Fonts change the card heights, so measure again once they have loaded.
document.fonts?.ready.then(() => {
  checkStack();
  updateScroll();
  placePill();
});

// ---------- The live circuit behind the hero ----------
// Traces are grown on a grid by random walkers that never cross. One canvas
// holds the dim board. A second is redrawn each frame with the pulses that run
// along the traces and the patch of board lit up under the pointer.
function createCircuit(hero) {
  const baseCanvas = hero.querySelector('.circuit-base');
  const liveCanvas = hero.querySelector('.circuit-live');
  const base = baseCanvas.getContext('2d');
  const live = liveCanvas.getContext('2d');
  if (!base || !live) return;

  const hot = document.createElement('canvas'); // every trace at full brightness
  const hotContext = hot.getContext('2d');
  const lamp = document.createElement('canvas'); // the lit patch under the pointer
  const lampContext = lamp.getContext('2d');
  const CELL = 30;
  const LAMP = 210;
  const palette = ['200,255,46', '91,124,255', '176,124,255', '255,92,57', '46,230,166'];
  const directions = [[1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1], [0, -1], [1, -1]];
  let width = 0;
  let height = 0;
  let ratio = 1;
  let traces = [];
  let pulses = [];
  let flashes = [];
  let pointer = null;
  let frame = 0;
  let last = 0;
  let running = false;
  let onScreen = true;
  let lastSpawn = 0;

  function makeTrace(points, color) {
    const lengths = [0];
    for (let index = 1; index < points.length; index++) {
      lengths.push(lengths[index - 1] + Math.hypot(points[index][0] - points[index - 1][0], points[index][1] - points[index - 1][1]));
    }
    return { points, lengths, total: lengths[lengths.length - 1], color };
  }

  function pointAt(trace, distance) {
    const { points, lengths } = trace;
    for (let index = 1; index < points.length; index++) {
      if (distance > lengths[index]) continue;
      const span = lengths[index] - lengths[index - 1] || 1;
      const t = (distance - lengths[index - 1]) / span;
      return [
        points[index - 1][0] + (points[index][0] - points[index - 1][0]) * t,
        points[index - 1][1] + (points[index][1] - points[index - 1][1]) * t
      ];
    }
    return points[points.length - 1];
  }

  function newPulse(trace = traces[Math.floor(Math.random() * traces.length)]) {
    return {
      trace,
      head: -Math.random() * 160,
      speed: 70 + Math.random() * 150,
      length: 36 + Math.random() * 90,
      once: false,
      flashed: false
    };
  }

  function build() {
    width = hero.clientWidth;
    height = hero.clientHeight;
    ratio = Math.min(window.devicePixelRatio || 1, 1.5);
    for (const canvas of [baseCanvas, liveCanvas, hot]) {
      canvas.width = Math.round(width * ratio);
      canvas.height = Math.round(height * ratio);
    }
    lamp.width = lamp.height = Math.round(LAMP * 2 * ratio);
    for (const context of [base, live, hotContext]) context.setTransform(ratio, 0, 0, ratio, 0, 0);

    const columns = Math.ceil(width / CELL) + 1;
    const rows = Math.ceil(height / CELL) + 1;
    const used = new Uint8Array(columns * rows);
    const wanted = Math.round(columns * rows / 26);
    traces = [];
    for (let attempt = 0; traces.length < wanted && attempt < wanted * 10; attempt++) {
      let x = Math.floor(Math.random() * columns);
      let y = Math.floor(Math.random() * rows);
      if (used[y * columns + x]) continue;
      used[y * columns + x] = 1;
      let heading = Math.floor(Math.random() * 4) * 2;
      const cells = [[x, y]];
      const steps = 5 + Math.floor(Math.random() * 18);
      for (let step = 0; step < steps; step++) {
        if (Math.random() < 0.24) heading = (heading + (Math.random() < 0.5 ? 1 : 7)) % 8;
        let moved = false;
        for (const turn of [0, 1, 7]) {
          const next = (heading + turn) % 8;
          const [dx, dy] = directions[next];
          const nx = x + dx;
          const ny = y + dy;
          if (nx < 0 || ny < 0 || nx >= columns || ny >= rows || used[ny * columns + nx]) continue;
          // A diagonal step must not slip between two used cells: that is how traces would cross.
          if (dx && dy && used[y * columns + nx] && used[ny * columns + x]) continue;
          heading = next;
          x = nx;
          y = ny;
          used[y * columns + x] = 1;
          cells.push([x, y]);
          moved = true;
          break;
        }
        if (!moved) break;
      }
      if (cells.length < 4) continue;
      traces.push(makeTrace(cells.map(([cx, cy]) => [cx * CELL, cy * CELL]), palette[traces.length % palette.length]));
    }

    // Paint the dim board, and the same board at full brightness for the lamp.
    base.clearRect(0, 0, width, height);
    hotContext.clearRect(0, 0, width, height);
    for (const [context, bright] of [[base, false], [hotContext, true]]) {
      context.lineCap = 'round';
      context.lineJoin = 'round';
      for (const trace of traces) {
        context.strokeStyle = bright ? `rgb(${trace.color})` : 'rgba(243,244,248,.13)';
        context.lineWidth = bright ? 1.6 : 1.2;
        context.beginPath();
        trace.points.forEach(([px, py], index) => (index ? context.lineTo(px, py) : context.moveTo(px, py)));
        context.stroke();
        for (const [px, py] of [trace.points[0], trace.points[trace.points.length - 1]]) {
          context.fillStyle = '#08090e';
          context.strokeStyle = bright ? `rgb(${trace.color})` : 'rgba(243,244,248,.26)';
          context.beginPath();
          context.arc(px, py, 3.4, 0, Math.PI * 2);
          context.fill();
          context.stroke();
        }
      }
    }

    const count = clamp(Math.round(traces.length * 0.5), 10, 60);
    pulses = traces.length ? Array.from({ length: count }, () => newPulse()) : [];
    flashes = [];
    if (reducedMotion.matches) drawStill();
  }

  function drawPulse(pulse) {
    const { trace } = pulse;
    const head = Math.min(pulse.head, trace.total);
    const tail = Math.max(pulse.head - pulse.length, 0);
    if (head <= 0 || head <= tail) return;
    const start = pointAt(trace, tail);
    const end = pointAt(trace, head);
    const gradient = live.createLinearGradient(start[0], start[1], end[0], end[1]);
    gradient.addColorStop(0, `rgba(${trace.color},0)`);
    gradient.addColorStop(1, `rgba(${trace.color},1)`);
    live.strokeStyle = gradient;
    live.lineWidth = 2.2;
    live.beginPath();
    live.moveTo(start[0], start[1]);
    trace.points.forEach((point, index) => {
      if (trace.lengths[index] > tail && trace.lengths[index] < head) live.lineTo(point[0], point[1]);
    });
    live.lineTo(end[0], end[1]);
    live.stroke();
    if (pulse.head <= trace.total) {
      live.fillStyle = `rgba(${trace.color},.22)`;
      live.beginPath();
      live.arc(end[0], end[1], 7, 0, Math.PI * 2);
      live.fill();
      live.fillStyle = `rgb(${trace.color})`;
      live.beginPath();
      live.arc(end[0], end[1], 2.6, 0, Math.PI * 2);
      live.fill();
    }
  }

  // Copy the bright board through a soft round mask centred on the pointer.
  function drawLamp() {
    const size = lamp.width;
    const sx = Math.round((pointer.x - LAMP) * ratio);
    const sy = Math.round((pointer.y - LAMP) * ratio);
    const left = Math.max(sx, 0);
    const top = Math.max(sy, 0);
    const right = Math.min(sx + size, hot.width);
    const bottom = Math.min(sy + size, hot.height);
    if (right <= left || bottom <= top) return;
    lampContext.globalCompositeOperation = 'source-over';
    lampContext.clearRect(0, 0, size, size);
    lampContext.drawImage(hot, left, top, right - left, bottom - top, left - sx, top - sy, right - left, bottom - top);
    lampContext.globalCompositeOperation = 'destination-in';
    const mask = lampContext.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
    mask.addColorStop(0, 'rgba(0,0,0,1)');
    mask.addColorStop(0.5, 'rgba(0,0,0,.6)');
    mask.addColorStop(1, 'rgba(0,0,0,0)');
    lampContext.fillStyle = mask;
    lampContext.fillRect(0, 0, size, size);
    live.drawImage(lamp, pointer.x - LAMP, pointer.y - LAMP, LAMP * 2, LAMP * 2);
  }

  function draw(time) {
    frame = 0;
    const delta = Math.min((time - last) / 1000, 0.05);
    last = time;
    live.clearRect(0, 0, width, height);
    if (pointer) drawLamp();
    live.lineCap = 'round';
    live.lineJoin = 'round';
    pulses = pulses.filter(pulse => {
      pulse.head += pulse.speed * delta;
      if (!pulse.flashed && pulse.head >= pulse.trace.total) {
        pulse.flashed = true;
        const [x, y] = pulse.trace.points[pulse.trace.points.length - 1];
        flashes.push({ x, y, color: pulse.trace.color, born: time });
      }
      if (pulse.head - pulse.length > pulse.trace.total) {
        if (pulse.once) return false;
        Object.assign(pulse, newPulse());
        return true;
      }
      drawPulse(pulse);
      return true;
    });
    // A pulse arriving at the end of its trace rings the via.
    flashes = flashes.filter(flash => {
      const age = (time - flash.born) / 460;
      if (age >= 1) return false;
      live.globalAlpha = 1 - age;
      live.strokeStyle = `rgb(${flash.color})`;
      live.lineWidth = 1.6;
      live.beginPath();
      live.arc(flash.x, flash.y, 3.4 + age * 14, 0, Math.PI * 2);
      live.stroke();
      live.globalAlpha = 1;
      return true;
    });
    if (running) frame = requestAnimationFrame(draw);
  }

  // Reduced motion: one still frame with a few traces lit.
  function drawStill() {
    live.clearRect(0, 0, width, height);
    live.lineCap = 'round';
    live.lineJoin = 'round';
    traces.filter((trace, index) => index % 4 === 0).forEach(trace => {
      drawPulse({ trace, head: trace.total * 0.8, length: trace.total * 0.6 });
    });
  }

  function start() {
    if (running || reducedMotion.matches || !onScreen || document.hidden) return;
    running = true;
    last = performance.now();
    frame = requestAnimationFrame(draw);
  }
  function stop() {
    running = false;
    cancelAnimationFrame(frame);
    frame = 0;
  }

  // Send fresh pulses down the traces that begin nearest a point.
  function spawnNear(point, count) {
    if (pulses.length > 90) return;
    traces
      .map(trace => ({ trace, distance: Math.hypot(trace.points[0][0] - point.x, trace.points[0][1] - point.y) }))
      .filter(entry => entry.distance < 260)
      .sort((a, b) => a.distance - b.distance)
      .slice(0, count)
      .forEach(({ trace }) => {
        pulses.push({ trace, head: 0, speed: 220 + Math.random() * 160, length: 60 + Math.random() * 70, once: true, flashed: false });
      });
  }
  function localPoint(event) {
    const box = hero.getBoundingClientRect();
    return { x: event.clientX - box.left, y: event.clientY - box.top };
  }

  hero.addEventListener('pointermove', event => {
    if (event.pointerType !== 'mouse' || reducedMotion.matches) return;
    pointer = localPoint(event);
    if (event.timeStamp - lastSpawn > 120) {
      lastSpawn = event.timeStamp;
      spawnNear(pointer, 1);
    }
  }, { passive: true });
  hero.addEventListener('pointerleave', () => { pointer = null; });
  hero.addEventListener('pointerdown', event => {
    if (!reducedMotion.matches) spawnNear(localPoint(event), 8);
  }, { passive: true });

  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => {
      onScreen = entry.isIntersecting;
      if (onScreen) start();
      else stop();
    }).observe(hero);
  }
  document.addEventListener('visibilitychange', () => (document.hidden ? stop() : start()));
  reducedMotion.addEventListener('change', () => {
    stop();
    build();
    start();
  });

  let resizeTimer;
  if ('ResizeObserver' in window) {
    new ResizeObserver(() => {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(() => {
        // Phone address bars change the height constantly; only rebuild for real changes.
        if (Math.abs(hero.clientWidth - width) > 2 || Math.abs(hero.clientHeight - height) > 90) build();
      }, 200);
    }).observe(hero);
  }

  build();
  start();
}
createCircuit(document.querySelector('.hero'));

// ---------- Sparks ----------
const sparkColors = ['#c8ff2e', '#ff5c39', '#5b7cff', '#b07cff', '#2ee6a6', '#ffd23f'];
function burst(x, y, count, reach) {
  for (let index = 0; index < count; index++) {
    const spark = document.createElement('span');
    spark.className = 'spark';
    spark.style.background = sparkColors[index % sparkColors.length];
    document.body.append(spark);
    const angle = Math.PI * 2 * index / count + Math.random() * 0.5;
    const distance = reach * (0.45 + Math.random() * 0.55);
    const place = `translate(${x}px, ${y}px) rotate(${angle}rad)`;
    spark.animate([
      { transform: `${place} translateX(6px) scaleX(1)`, opacity: 1 },
      { transform: `${place} translateX(${distance}px) scaleX(.2)`, opacity: 0 }
    ], { duration: 420 + Math.random() * 280, easing: 'cubic-bezier(.15,.7,.3,1)' }).onfinish = () => spark.remove();
  }
}

// The spinning sticker and the big star are spark buttons.
let lastBigSpark = 0;
document.querySelectorAll('[data-spark]').forEach(button => {
  button.addEventListener('click', () => {
    if (Date.now() - lastBigSpark < 700) return;
    lastBigSpark = Date.now();
    notify('A little spark goes a long way.');
    if (reducedMotion.matches) return;
    const box = button.getBoundingClientRect();
    burst(box.left + box.width / 2, box.top + box.height / 2, 30, 190);
  });
});

// ---------- Pointer effects (mouse and trackpad only) ----------
if (finePointer.matches && !reducedMotion.matches) {
  // A ring follows the pointer, and a soft light follows more slowly behind it.
  const ring = document.createElement('div');
  const spot = document.createElement('div');
  ring.className = 'cursor';
  spot.className = 'spot';
  ring.setAttribute('aria-hidden', 'true');
  spot.setAttribute('aria-hidden', 'true');
  document.body.append(spot, ring);
  let targetX = 0;
  let targetY = 0;
  let ringX = 0;
  let ringY = 0;
  let spotX = 0;
  let spotY = 0;
  let following = 0;
  let seen = false;

  function follow() {
    ringX += (targetX - ringX) * 0.24;
    ringY += (targetY - ringY) * 0.24;
    spotX += (targetX - spotX) * 0.09;
    spotY += (targetY - spotY) * 0.09;
    ring.style.transform = `translate3d(${ringX}px, ${ringY}px, 0)`;
    spot.style.transform = `translate3d(${spotX}px, ${spotY}px, 0)`;
    following = Math.abs(targetX - spotX) + Math.abs(targetY - spotY) > 0.4 ? requestAnimationFrame(follow) : 0;
  }
  document.addEventListener('pointermove', event => {
    if (event.pointerType !== 'mouse') return;
    targetX = event.clientX;
    targetY = event.clientY;
    if (!seen) {
      seen = true;
      ringX = spotX = targetX;
      ringY = spotY = targetY;
    }
    ring.classList.add('on');
    spot.classList.add('on');
    if (!following) following = requestAnimationFrame(follow);
  }, { passive: true });
  document.addEventListener('pointerover', event => {
    ring.classList.toggle('is-active', Boolean(event.target.closest?.('a, button, input, [data-tilt], .tools li')));
  });
  root.addEventListener('pointerleave', () => {
    ring.classList.remove('on');
    spot.classList.remove('on');
  });

  // A small burst wherever the mouse clicks.
  let lastSpark = 0;
  document.addEventListener('pointerdown', event => {
    if (event.pointerType !== 'mouse' || event.button !== 0 || event.timeStamp - lastSpark < 150) return;
    lastSpark = event.timeStamp;
    burst(event.clientX, event.clientY, 7, 48);
  }, { passive: true });

  // Magnetic buttons lean toward the pointer.
  document.querySelectorAll('.magnetic').forEach(element => {
    element.addEventListener('pointermove', event => {
      const box = element.getBoundingClientRect();
      element.style.setProperty('--tx', `${((event.clientX - box.left) / box.width - 0.5) * 18}px`);
      element.style.setProperty('--ty', `${((event.clientY - box.top) / box.height - 0.5) * 14}px`);
    });
    element.addEventListener('pointerleave', () => {
      element.style.removeProperty('--tx');
      element.style.removeProperty('--ty');
    });
  });

  // The portrait and the role cards tilt toward the pointer.
  document.querySelectorAll('[data-tilt]').forEach(element => {
    element.addEventListener('pointermove', event => {
      const box = element.getBoundingClientRect();
      const x = (event.clientX - box.left) / box.width - 0.5;
      const y = (event.clientY - box.top) / box.height - 0.5;
      element.style.setProperty('--ry', `${(x * 14).toFixed(2)}deg`);
      element.style.setProperty('--rx', `${(-y * 12).toFixed(2)}deg`);
    });
    element.addEventListener('pointerleave', () => {
      element.style.removeProperty('--rx');
      element.style.removeProperty('--ry');
    });
  });

  // Each picture leans away from the pointer, and its light follows it.
  document.querySelectorAll('.has-shot').forEach(screen => {
    screen.addEventListener('pointermove', event => {
      const box = screen.getBoundingClientRect();
      screen.style.setProperty('--mx', clamp((event.clientX - box.left) / box.width, 0, 1).toFixed(3));
      screen.style.setProperty('--my', clamp((event.clientY - box.top) / box.height, 0, 1).toFixed(3));
    });
    screen.addEventListener('pointerleave', () => {
      screen.style.removeProperty('--mx');
      screen.style.removeProperty('--my');
    });
  });

  // Toolbox pills step out of the pointer's way, except the one being pointed at.
  const tools = document.querySelector('.tools');
  const pills = [...tools.children].map(element => ({ element, x: 0, y: 0 }));
  tools.addEventListener('pointermove', event => {
    pills.forEach(pill => {
      const box = pill.element.getBoundingClientRect();
      const dx = box.left + box.width / 2 - pill.x - event.clientX;
      const dy = box.top + box.height / 2 - pill.y - event.clientY;
      const distance = Math.hypot(dx, dy);
      const push = pill.element.matches(':hover') || distance > 150 ? 0 : (1 - distance / 150) * 30;
      pill.x = distance ? dx / distance * push : 0;
      pill.y = distance ? dy / distance * push : 0;
      pill.element.style.setProperty('--px', `${pill.x.toFixed(1)}px`);
      pill.element.style.setProperty('--py', `${pill.y.toFixed(1)}px`);
    });
  });
  tools.addEventListener('pointerleave', () => {
    pills.forEach(pill => {
      pill.x = pill.y = 0;
      pill.element.style.removeProperty('--px');
      pill.element.style.removeProperty('--py');
    });
  });
}

// ---------- Copy the email address ----------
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
let shownBytes = 0;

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
  const capacity = clamp(Math.floor(trace.clientWidth / 96), 3, 12);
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
  const cells = visible.map(byte => decodeCell(BITS_PER_BYTE, byte));
  // Only the newest byte pops in; the rest just hold their place.
  cells.forEach((cell, index) => {
    if (bytes.length <= shownBytes || index < cells.length - 1) cell.style.animation = 'none';
  });
  shownBytes = bytes.length;
  decode.replaceChildren(decodeCell(IDLE_BITS), ...cells, decodeCell(tail));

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
