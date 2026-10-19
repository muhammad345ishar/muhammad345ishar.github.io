// Project facts come from the supplied CV. User-supplied repository URLs live
// on the HTML project cards and are reused by each detail dialog.
const projects = {
  aether: {
    title: 'Aether Chess', category: 'Systems engineering · C++17', image: 'aether', color: '#e7e3f3',
    description: 'A UCI-compliant chess engine built in C++17, with a handcrafted evaluator and a negamax / Principal Variation Search (PVS) search.',
    details: ['Implements the Universal Chess Interface (UCI) protocol for communicating with compatible chess interfaces.', 'Validated using CTest, AddressSanitizer, and UndefinedBehaviorSanitizer.', 'Move generation checked through differential perft against python-chess.', 'Continuous integration on GitHub Actions for both Linux and macOS.'],
    tags: ['C++17', 'UCI', 'Negamax / PVS', 'CTest', 'ASan / UBSan', 'GitHub Actions']
  },
  oweek: {
    title: 'O-Week Token Board', category: 'Web application · Campus deployment', image: 'queue', color: '#e1e9c8',
    description: 'A LAN-based application for live registration queue management, deployed campus-wide during PIEAS O-Week 2026.',
    details: ['Built with a Node.js / Express backend and a React interface.', 'Designed to operate over the local area network for registration queue management.', 'Used during campus-wide orientation in 2026.'],
    tags: ['Node.js', 'Express', 'React', 'LAN', 'O-Week 2026']
  },
  ltspice: {
    title: 'LTspice Automation', category: 'Developer tool · Circuit automation', image: 'spice', color: '#f0e5d4',
    description: 'A Python tool and agent skill for reading, editing, and simulating LTspice circuit files.',
    details: ['Uses the Python standard library only.', 'Brings circuit file reading, editing, and simulation into a programmable workflow.', 'Open-sourced with an extensive validation corpus.'],
    tags: ['Python', 'Standard library', 'LTspice', 'Agent skill', 'Open source']
  },
  arena: {
    title: 'Chess Engine Arena', category: 'Web interface · Chess tooling', image: 'arena', color: '#d3e5e2',
    description: 'A companion Node.js graphical interface for running UCI chess engines against each other.',
    details: ['Runs UCI-compatible chess engines head to head.', 'Provides live evaluation while games are in progress.', 'Complements the Aether Chess engine project.'],
    tags: ['Node.js', 'UCI', 'Chess', 'Live evaluation']
  },
  whatsapp: {
    title: 'WhatsApp Auto-Reply', category: 'Automation · Python', image: 'bot', color: '#e4e9f9',
    description: 'A Python automation project using the Groq API for contextual WhatsApp auto-replies and urgent-message alerts.',
    details: ['Uses message context to generate automated replies with the Groq API.', 'Includes alerts for urgent messages.', 'Explores practical communication automation with Python.'],
    tags: ['Python', 'Groq API', 'WhatsApp', 'Automation']
  },
  rpg: {
    title: 'An RPG, now on macOS', category: 'Cross-platform development · C++', image: 'rpg', color: '#f0dcd2',
    description: 'A port of a Windows-only C++ role-playing game to macOS.',
    details: ['Replaced Windows-specific platform dependencies with POSIX equivalents.', 'Adapted the existing C++ game for the macOS environment.'],
    tags: ['C++', 'macOS', 'POSIX', 'Porting']
  }
};

const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
const menuToggle = document.querySelector('.menu-toggle');
const mobileNav = document.querySelector('#mobile-nav');

function closeMenu() {
  mobileNav.hidden = true;
  menuToggle.setAttribute('aria-expanded', 'false');
  menuToggle.setAttribute('aria-label', 'Open navigation');
}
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
window.matchMedia('(min-width: 701px)').addEventListener('change', event => {
  if (event.matches) closeMenu();
});

// Keep filters as real buttons, with a screen-reader announcement of results.
const cards = [...document.querySelectorAll('.project-card')];
document.querySelectorAll('.filter').forEach(filter => {
  filter.addEventListener('click', () => {
    document.querySelectorAll('.filter').forEach(button => {
      const active = button === filter;
      button.classList.toggle('active', active);
      button.setAttribute('aria-pressed', String(active));
    });
    let count = 0;
    cards.forEach(card => {
      const visible = filter.dataset.filter === 'all' || card.dataset.category === filter.dataset.filter;
      card.hidden = !visible;
      card.classList.remove('filter-enter');
      if (visible) {
        count += 1;
        if (!reducedMotion.matches) {
          requestAnimationFrame(() => card.classList.add('filter-enter'));
        }
      }
    });
    document.querySelector('#filter-status').textContent = `Showing ${count} projects.`;
  });
});

// Native <dialog> isolates the modal and handles Escape. Explicit Tab wrapping
// also keeps keyboard focus inside the panel instead of jumping to browser UI.
// textContent keeps project facts separate from markup.
const dialog = document.querySelector('#project-dialog');
let dialogTrigger;
dialog.addEventListener('keydown', event => {
  if (event.key !== 'Tab') return;
  const controls = [...dialog.querySelectorAll('button:not([disabled]), a[href]')];
  const first = controls[0];
  const last = controls[controls.length - 1];
  if (event.shiftKey && document.activeElement === first) {
    event.preventDefault();
    last.focus();
  } else if (!event.shiftKey && document.activeElement === last) {
    event.preventDefault();
    first.focus();
  }
});
document.querySelectorAll('[data-project]').forEach(button => {
  button.addEventListener('click', () => {
    const project = projects[button.dataset.project];
    if (!project) return;
    dialogTrigger = button;
    document.querySelector('#dialog-title').textContent = project.title;
    document.querySelector('#dialog-category').textContent = project.category;
    document.querySelector('#dialog-description').textContent = project.description;
    document.querySelector('#dialog-image').src = `assets/project-${project.image}.svg`;
    document.querySelector('.dialog-art').style.background = project.color;
    const details = project.details.map(detail => {
      const li = document.createElement('li');
      li.textContent = detail;
      return li;
    });
    document.querySelector('#dialog-details').replaceChildren(...details);
    document.querySelector('#dialog-tags').replaceChildren(...project.tags.map(tag => {
      const span = document.createElement('span');
      span.textContent = tag;
      return span;
    }));
    document.querySelector('.dialog-cta').href = `mailto:m_ishar@icloud.com?subject=${encodeURIComponent(`Let's talk about ${project.title}`)}`;
    // Keep each repository URL in one place; the card link also works without JS.
    const repository = document.querySelector(`[data-repository="${button.dataset.project}"]`);
    const dialogRepository = document.querySelector('#dialog-repository');
    dialogRepository.hidden = !repository;
    if (repository) {
      dialogRepository.href = repository.href;
      dialogRepository.setAttribute('aria-label', repository.getAttribute('aria-label'));
    } else {
      // Clear the previous project so an unlinked project never inherits its URL.
      dialogRepository.removeAttribute('href');
      dialogRepository.removeAttribute('aria-label');
    }
    dialog.showModal();
    dialog.scrollTop = 0;
  });
});
document.querySelector('.dialog-close').addEventListener('click', () => dialog.close());
let pointerStartedOutside = false;
dialog.addEventListener('pointerdown', event => { pointerStartedOutside = event.target === dialog && outsideDialog(event); });
dialog.addEventListener('click', event => {
  if (pointerStartedOutside && event.target === dialog && outsideDialog(event)) dialog.close();
  pointerStartedOutside = false;
});
function outsideDialog(event) {
  const rect = dialog.getBoundingClientRect();
  return event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom;
}
dialog.addEventListener('close', () => dialogTrigger?.focus({ preventScroll: true }));

let toastTimer;
function notify(message) {
  const toast = document.querySelector('#toast');
  clearTimeout(toastTimer);
  toast.textContent = message;
  toast.classList.add('visible');
  toastTimer = setTimeout(() => toast.classList.remove('visible'), 3400);
}
document.querySelector('.copy-email').addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText('m_ishar@icloud.com');
    notify('Email copied. A hello is a good place to start.');
  } catch {
    notify('You can copy this address: m_ishar@icloud.com');
  }
});

// A small, optional delight. Nothing loops, and reduced-motion users get the
// same message without any particles. Debouncing bounds repeated-click work.
let lastSpark = 0;
document.querySelector('.spark-button').addEventListener('click', event => {
  if (Date.now() - lastSpark < 1000) return;
  lastSpark = Date.now();
  notify('A little spark goes a long way.');
  if (reducedMotion.matches) return;
  const rect = event.currentTarget.getBoundingClientRect();
  const colors = ['#d8ed83', '#f8f7f0', '#e7b5f3', '#ffc599'];
  for (let i = 0; i < 22; i++) {
    const particle = document.createElement('span');
    particle.className = 'confetti';
    particle.style.background = colors[i % colors.length];
    particle.style.left = `${rect.left + rect.width / 2}px`;
    particle.style.top = `${rect.top + rect.height / 2}px`;
    document.body.append(particle);
    const angle = Math.random() * Math.PI * 2;
    const distance = 55 + Math.random() * 145;
    const animation = particle.animate([
      { transform: 'translate(0, 0) rotate(0deg)', opacity: 1 },
      { transform: `translate(${Math.cos(angle) * distance}px, ${Math.sin(angle) * distance + 45}px) rotate(${Math.random() * 500}deg)`, opacity: 0 }
    ], { duration: 650 + Math.random() * 450, easing: 'cubic-bezier(.15,.65,.4,1)' });
    animation.onfinish = () => particle.remove();
  }
});
document.querySelector('#year').textContent = new Date().getFullYear();

// CSS supplies the actual cursor; one decorative canvas paints its brief wake.
// Start/stop with device preferences so touch and reduced-motion users do no work.
const lightningMedia = window.matchMedia('(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference) and (forced-colors: none)');
let stopLightning;
function syncLightningCursor() {
  stopLightning?.();
  stopLightning = lightningMedia.matches ? createLightningTrail() : undefined;
}
lightningMedia.addEventListener('change', syncLightningCursor);
syncLightningCursor();

function createLightningTrail() {
  const canvas = document.createElement('canvas');
  const context = canvas.getContext('2d');
  if (!context) return;
  canvas.className = 'lightning-cursor-trail';
  canvas.setAttribute('aria-hidden', 'true');
  const controller = new AbortController();
  const options = { passive: true, signal: controller.signal };
  const palette = getComputedStyle(document.documentElement);
  const blue = palette.getPropertyValue('--blue').trim();
  const paper = palette.getPropertyValue('--paper').trim();
  const lime = palette.getPropertyValue('--lime').trim();
  let arcs = [];
  let previous = null;
  let pointer = null;
  let frame = 0;
  let lastBurst = -Infinity;

  function clear() {
    cancelAnimationFrame(frame);
    frame = 0;
    arcs = [];
    previous = pointer = null;
    context.clearRect(0, 0, innerWidth, innerHeight);
  }

  function resize() {
    // Limit the drawing buffer on Retina displays without blurring the trail.
    const ratio = Math.min(devicePixelRatio || 1, 2);
    canvas.width = Math.round(innerWidth * ratio);
    canvas.height = Math.round(innerHeight * ratio);
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    clear();
  }

  function placeCanvas() {
    clear();
    // A modal lives above ordinary z-index layers. Its fixed canvas must live
    // inside the dialog too, while pointer-events:none preserves every control.
    (dialog.open ? dialog : document.body).append(canvas);
  }

  function addArc(from, to, time, burst = false) {
    const dx = to.x - from.x;
    const dy = to.y - from.y;
    const length = Math.hypot(dx, dy) || 1;
    const jaggedness = Math.min(length * 0.22, 9);
    const points = [from];
    for (let step = 1; step < 6; step++) {
      const offset = (Math.random() - 0.5) * jaggedness * 2;
      points.push({
        x: from.x + dx * step / 6 - dy / length * offset,
        y: from.y + dy * step / 6 + dx / length * offset
      });
    }
    points.push(to);
    arcs.push({ points, born: time, life: burst ? 290 : 180, burst });
    // Bound work even when the mouse generates hundreds of events per second.
    if (arcs.length > 28) arcs.shift();
  }

  function draw(time) {
    frame = 0;
    context.clearRect(0, 0, innerWidth, innerHeight);
    if (pointer && previous) {
      const dx = pointer.x - previous.x;
      const dy = pointer.y - previous.y;
      const distance = Math.hypot(dx, dy);
      if (distance > 3) {
        // Fast jumps leave a short wake instead of a line across the whole page.
        const reach = Math.min(distance, 64);
        const start = { x: pointer.x - dx / distance * reach, y: pointer.y - dy / distance * reach };
        addArc(start, { ...pointer }, time);
        if (distance > 14) {
          const side = Math.random() > 0.5 ? 1 : -1;
          addArc(start, {
            x: start.x - dx / distance * 9 - dy / distance * 12 * side,
            y: start.y - dy / distance * 9 + dx / distance * 12 * side
          }, time);
        }
        previous = { ...pointer };
      }
    }
    arcs = arcs.filter(arc => time - arc.born < arc.life);
    context.lineCap = 'round';
    context.lineJoin = 'round';
    for (const arc of arcs) {
      const fade = 1 - (time - arc.born) / arc.life;
      context.beginPath();
      arc.points.forEach((point, index) => {
        if (index === 0) context.moveTo(point.x, point.y);
        else context.lineTo(point.x, point.y);
      });
      context.globalAlpha = fade * fade * 0.8;
      context.strokeStyle = blue;
      context.lineWidth = 3;
      context.shadowColor = blue;
      context.shadowBlur = 6;
      context.stroke();
      context.globalAlpha = fade * fade;
      context.strokeStyle = arc.burst ? lime : paper;
      context.lineWidth = 1;
      context.shadowBlur = 0;
      context.stroke();
    }
    context.globalAlpha = 1;
    // No idle animation loop: the next pointer event wakes the canvas again.
    if (arcs.length) frame = requestAnimationFrame(draw);
  }

  function wake() {
    if (!frame) frame = requestAnimationFrame(draw);
  }

  document.addEventListener('pointermove', event => {
    if (event.pointerType !== 'mouse') return;
    pointer = { x: event.clientX, y: event.clientY };
    if (!previous) previous = { ...pointer };
    wake();
  }, options);
  document.addEventListener('pointerdown', event => {
    if (event.pointerType !== 'mouse' || event.button !== 0) return;
    const time = performance.now();
    if (time - lastBurst < 180) return;
    lastBurst = time;
    const origin = { x: event.clientX, y: event.clientY };
    for (let i = 0; i < 7; i++) {
      const angle = Math.PI * 2 * i / 7 + Math.random() * 0.4;
      const radius = 18 + Math.random() * 20;
      addArc(origin, { x: origin.x + Math.cos(angle) * radius, y: origin.y + Math.sin(angle) * radius }, time, true);
    }
    wake();
  }, options);
  document.addEventListener('pointerout', event => { if (!event.relatedTarget) clear(); }, options);
  document.addEventListener('visibilitychange', () => { if (document.hidden) clear(); }, options);
  document.addEventListener('scroll', clear, { ...options, capture: true });
  window.addEventListener('blur', clear, options);
  window.addEventListener('resize', resize, options);
  const modalObserver = new MutationObserver(placeCanvas);
  modalObserver.observe(dialog, { attributes: true, attributeFilter: ['open'] });
  placeCanvas();
  resize();

  return () => {
    clear();
    controller.abort();
    modalObserver.disconnect();
    canvas.remove();
  };
}
