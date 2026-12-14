// The two responsive cover prints share one drawing plane. Separate the inks
// once when a print loads, then animate the surfaces with CSS transforms.
(() => {
  'use strict';
  const art = document.querySelector('.art');
  const image = art.querySelector('#portrait');
  const scene = art.querySelector('.ink-scene');
  const replay = art.querySelector('.replay-sky');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const size = 1254;
  const clamp = x => Math.min(1, Math.max(0, x));
  const layer = name => scene.querySelector('.scene-' + name);
  const sun = layer('sun'), hills = layer('landscape');
  const clouds = layer('clouds'), portrait = layer('portrait');

  // Both drawings follow these contours. The loose outline above the ears
  // leaves room for the fine, detached pen marks in the hair.
  const silhouette = new Path2D(`
    M342 277L376 238L357 192L381 197L357 150L387 168L386 123
    L411 132L411 114L443 121L458 54L507 27L543 29L512 0H581L599 43
    L622 34L641 3H697L691 47L711 24L750 32L752 55L833 82
    L802 107L842 145L865 160L866 194L893 194L875 219L889 226
    L899 316L884 332L865 389L841 420L839 425
    C863 414 873 439 863 476C859 495 842 502 833 526
    L824 537Q827 568 802 569Q787 617 764 651L762 660
    Q825 681 860 755L915 783Q940 802 949 830
    Q1043 798 1107 886Q1175 915 1217 980L1254 993V1254H0V930
    L36 935L66 905Q73 891 99 875Q118 825 208 804
    Q221 771 249 743L275 693Q285 675 328 669
    L346 634Q361 604 436 607L424 557L421 526
    Q386 526 390 490L381 461
    C348 409 358 356 397 370L386 347L358 314L377 282Z`);
  const ridge = new Path2D(`
    M0 637L105 637L126 645L155 636L187 629L222 638L246 634
    L272 644L295 644L304 643L324 652L357 650L405 636
    L708 683L788 678L815 696L832 690L843 687L859 680L875 682
    L889 682L902 677L922 684L939 678L963 679L976 675L992 667
    L1009 663L1028 652L1041 649L1042 623H1045L1046 649
    L1062 650L1090 658L1125 663L1240 620H1254V940H0Z`);

  function draw(night) {
    const scale = image.currentSrc.includes('-small.') ? 680 / size : 1;
    function surface(canvas, width = size, height = size, top = 0) {
      canvas.width = Math.round(width * scale);
      canvas.height = Math.round(height * scale);
      const ctx = canvas.getContext('2d');
      ctx.setTransform(scale, 0, 0, scale, 0, -top * scale);
      return ctx;
    }

    // Use a clear patch of the original pigment for the entire disc,
    // including the area that is normally hidden by the sitter.
    const sky = surface(sun, 834, 834);
    const swatch = document.createElement('canvas');
    // Reflect on integer pixel boundaries even for the smaller srcset.
    const w = Math.round(104 * scale), h = Math.round(184 * scale);
    swatch.width = 2 * w;
    swatch.height = 2 * h;
    const tile = swatch.getContext('2d');
    for (const dx of [1, -1]) for (const dy of [1, -1]) {
      tile.save();
      tile.translate(dx < 0 ? 2 * w : 0, dy < 0 ? 2 * h : 0);
      tile.scale(dx * w / 104, dy * h / 184);
      tile.beginPath();
      tile.rect(0, 0, 104, 184);
      tile.clip();
      tile.drawImage(image, -250, -290, size, size);
      tile.restore();
    }
    sky.arc(417, 417, 416, 0, 2 * Math.PI);
    sky.clip();
    sky.resetTransform();
    sky.fillStyle = sky.createPattern(swatch, 'repeat');
    sky.fillRect(0, 0, sun.width, sun.height);
    const wash = sky.createLinearGradient(0, 0, 0, sun.height);
    wash.addColorStop(0, night ? '#ff2200ae' : '#ff471200');
    wash.addColorStop(.49, night ? '#d20e0066' : '#f9390900');
    wash.addColorStop(.61, night ? '#aa000071' : '#fff7ee13');
    wash.addColorStop(.76, night ? '#68000080' : '#fff7eea8');
    wash.addColorStop(.91, night ? '#480000ab' : '#ffffffeb');
    sky.fillStyle = wash;
    sky.fillRect(0, 0, sun.width, sun.height);

    const body = surface(portrait);
    body.drawImage(image, 0, 0, size, size);
    body.globalCompositeOperation = 'destination-in';
    body.fill(silhouette);
    const figure = body.getImageData(0, 0, portrait.width, portrait.height);
    const pixels = figure.data;
    // Within the hair, key out the vermilion between individual strokes.
    // Outside the disc the same strokes are printed directly on paper.
    for (let row = 0; row < 655 * scale; ++row) {
      const y = row / scale;
      for (let col = Math.floor(320 * scale); col < 925 * scale; ++col) {
        const i = (row * portrait.width + col) * 4;
        if (!pixels[i + 3]) continue;
        const x = col / scale;
        const r = pixels[i], g = pixels[i + 1], b = pixels[i + 2];
        if (!night) pixels[i] = pixels[i + 1] = pixels[i + 2] = g;
        if ((y > 350 && x < 750) || y > 419) continue;
        const radius2 = (x - 604) ** 2 + (y - 468) ** 2;
        if (night && x > 443 && x < 795 && y < 122) {
          // The tips switch from warm rim light to dark ink at the disc.
          if (radius2 > 418 ** 2) pixels[i + 3] *= clamp(r / 102);
          else if (r > g + 22) pixels[i + 3] *= clamp((170 - r + g) / 95 + g / 110);
        } else if (radius2 > 405 ** 2) {
          const light = radius2 > 422 ** 2 ? r : g - 26;
          pixels[i + 3] *= night ? clamp(light / 100) : clamp((235 - r) / 158);
        } else if (r > g + 22) {
          pixels[i + 3] *= night ? clamp((114 - r + g) / 84 + g / 114) : clamp(1 - (r - b - 32) / 135);
          if (!night) pixels[i] = pixels[i + 1] = b;
        }
      }
    }
    body.resetTransform();
    body.putImageData(figure, 0, 0);

    // Carry a short strip of each slope underneath the shoulder. Mirroring
    // only the hidden margin prevents gaps as the viewing angle changes.
    const land = surface(hills, size, 320, 612);
    land.clip(ridge);
    land.drawImage(image, 0, 0, size, size);
    land.resetTransform();
    const slopes = land.getImageData(0, 0, hills.width, hills.height);
    const width = slopes.width;
    const data = slopes.data;
    for (let row = 0; row < slopes.height; ++row) {
      const y = Math.round(612 * scale) + row;
      for (const direction of [1, -1]) {
        let x = direction > 0 ? 0 : width - 1;
        const middle = Math.floor(width / 2);
        while (x !== middle && pixels[(y * width + x) * 4 + 3] < 32) x += direction;
        const edge = x - Math.round(5 * scale) * direction;
        for (x = edge; (middle - x) * direction >= 0; x += direction) {
          const distance = Math.abs(edge - x);
          const column = edge - direction * Math.min(distance, Math.round(30 * scale));
          const from = (row * width + column) * 4;
          const to = (row * width + x) * 4;
          // Fade into paper before reflecting the minarets or the utility pole.
          const fade = clamp(distance / (31 * scale)) * clamp((y / scale - 693) / 65);
          for (let c = 0; c < 3; ++c) data[to + c] = data[from + c] * (1 - fade) + (night ? 0 : 255 * fade);
        }
      }
    }
    land.putImageData(slopes, 0, 0);

    // Keep the stippling of the clouds as a translucent wash. The light
    // ink inside the sun and the coloured flecks outside it trade places.
    const mist = surface(clouds, size, 218, 470);
    mist.drawImage(image, 0, 0, size, size);
    mist.resetTransform();
    const cloud = mist.getImageData(0, 0, clouds.width, clouds.height);
    const rgba = cloud.data;
    for (let i = 0; i < rgba.length; i += 4) {
      const x = (i / 4 % width) / scale;
      const y = 470 + Math.floor(i / 4 / width) / scale;
      const side = x < 620 ? clamp((367 - x) / 65) : clamp((x - 860) / 55);
      const bottom = x < 620 || x > 985 ? 619 : 661;
      const top = x < 620 ? 481 : x > 1008 ? 524 : 509;
      const edge = clamp((y - top) / 23) * clamp((bottom - y) / 26);
      const distance = Math.sqrt((x - 604) ** 2 + (y - 468) ** 2);
      const inside = distance < 416;
      let opacity = (rgba[i + 1] - (night ? 37 : 70)) / (night ? 167 : 175);
      if (!night) {
        if (!inside) opacity = (rgba[i] - rgba[i + 2]) / 125;
        opacity *= clamp((Math.abs(distance - 416) - 3) / 12);
      }
      rgba[i] = 255;
      rgba[i + 1] = night ? 207 : inside ? 255 : 128;
      rgba[i + 2] = night ? 161 : inside ? 249 : 88;
      rgba[i + 3] = Math.round(255 * side * edge * clamp(opacity));
    }
    mist.putImageData(cloud, 0, 0);
  }

  let current = '', inView = true, frame = 0, px = 0, py = 0;
  function position() {
    frame = 0;
    const box = image.getBoundingClientRect();
    const width = box.width;
    if (!width) return;
    const progress = clamp((100 - box.top) / width);
    function move(canvas, x, y) {
      canvas.style.translate = (x * width).toFixed(2) + 'px ' + (y * width).toFixed(2) + 'px';
    }
    move(sun, -.049 * px, -.035 * py + .17 * progress);
    move(clouds, -.026 * px, -.018 * py + .081 * progress);
    move(hills, -.011 * px, -.009 * py + .032 * progress);
    move(portrait, .014 * px, .01 * py - .011 * progress);
  }
  function requestPosition() {
    if (!frame && !scene.hidden && inView) frame = requestAnimationFrame(position);
  }
  function visibility() {
    scene.classList.toggle('paused', !inView || document.hidden);
    requestPosition();
  }
  function prepare() {
    const source = image.currentSrc;
    const night = document.documentElement.dataset.theme === 'night';
    if (source !== current || reduced.matches) {
      image.parentElement.classList.remove('animated');
      scene.hidden = replay.hidden = true;
    }
    if (reduced.matches || !image.complete || !image.naturalWidth ||
        !source || /\/night(-small)?\.webp$/.test(source) !== night) return;
    if (current !== source) {
      try { draw(night); }
      catch { current = ''; return; } // Retain the original in restricted canvas contexts.
      current = source;
    }
    scene.hidden = replay.hidden = false;
    image.parentElement.classList.add('animated');
    visibility();
  }

  const hero = art.closest('.hero');
  hero.addEventListener('pointermove', event => {
    if (scene.hidden || event.pointerType === 'touch') return;
    const box = image.getBoundingClientRect();
    px = 2 * clamp((event.clientX - box.left) / box.width) - 1;
    py = 2 * clamp((event.clientY - box.top) / box.height) - 1;
    requestPosition();
  });
  hero.addEventListener('pointerleave', () => { px = py = 0; requestPosition(); });
  replay.addEventListener('click', () => {
    for (const element of [sun, hills, portrait, scene.querySelector('.flight')]) {
      for (const animation of element.getAnimations()) {
        if (animation.animationName) animation.currentTime = 0;
      }
    }
  });
  addEventListener('scroll', requestPosition, { passive: true });
  addEventListener('resize', requestPosition);
  document.addEventListener('visibilitychange', visibility);
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => {
      inView = entry.isIntersecting;
      visibility();
    }).observe(art);
  }
  image.addEventListener('load', prepare);
  reduced.addEventListener('change', prepare);
  prepare();
})();
