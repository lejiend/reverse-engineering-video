// light parallax, drifting particles, and the typed request on the home page
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const hero = document.querySelector('.hero');
if (!calm && matchMedia('(hover:hover)').matches) {
  let tx = 0, ty = 0, x = 0, y = 0, run = false;
  const step = () => {
    x += (tx - x) * .07; y += (ty - y) * .07;
    hero.style.setProperty('--mx', x.toFixed(3)); hero.style.setProperty('--my', y.toFixed(3));
    run = Math.abs(tx - x) + Math.abs(ty - y) > .002; if (run) requestAnimationFrame(step);
  };
  hero.addEventListener('pointermove', e => { tx = e.clientX / innerWidth * 2 - 1; ty = e.clientY / innerHeight * 2 - 1; if (!run) { run = true; step(); } });
}
const cv = document.querySelector('canvas');
if (cv && !calm) {
  const g = cv.getContext('2d'), kind = cv.dataset.kind, N = kind === 'petal' ? 26 : 90, sheet = [];
  let W, H, on = true; const fit = () => { const d = Math.min(devicePixelRatio, 2); W = cv.clientWidth; H = cv.clientHeight; cv.width = W * d; cv.height = H * d; g.setTransform(d, 0, 0, d, 0, 0); };
  fit(); addEventListener('resize', fit);
  if (kind === 'petal') for (let i = 1; i <= 8; i++) { const m = new Image(); m.src = `/p/petal-${i}.webp`; sheet.push(m); }
  const P = Array.from({ length: N }, (_, i) => ({ x: Math.random(), y: Math.random(), z: .3 + Math.random() ** 2 * 1.2, r: Math.random() * 6.3, s: Math.random() - .5, i }));
  const col = { dust: ['255,236,200', '255,214,150'], snow: ['235,255,250', '255,178,214'], spark: ['255,190,110', '150,220,255', '255,140,200', '190,255,180'] }[kind];
  new IntersectionObserver(e => { on = e[0].isIntersecting; if (on) requestAnimationFrame(draw); }).observe(cv);
  let last = 0;
  function draw(t) {
    if (!on) return; const dt = Math.min(.05, (t - last) / 1000); last = t; g.clearRect(0, 0, W, H);
    for (const p of P) {
      p.y += dt * .035 * p.z * (kind === 'dust' || kind === 'spark' ? -.5 : 1); p.x += dt * .02 * p.s; p.r += dt * p.s;
      if (p.y > 1.06) p.y = -.06; if (p.y < -.06) p.y = 1.06;
      if (kind === 'petal') { const m = sheet[p.i % 8]; if (!m.naturalWidth) continue; const w = 34 * p.z; g.save(); g.translate(p.x * W, p.y * H); g.rotate(p.r); g.scale(1, .55 + .45 * Math.sin(p.r * 2)); g.globalAlpha = .92; g.drawImage(m, -w / 2, -w / 2, w, w * m.naturalHeight / m.naturalWidth); g.restore(); }
      else { g.fillStyle = `rgba(${col[p.i % col.length]},${.25 + .5 * Math.abs(Math.sin(p.r))})`; g.beginPath(); g.arc(p.x * W, p.y * H, 1.5 * p.z, 0, 7); g.fill(); }
    }
    requestAnimationFrame(draw);
  }
}
const say = document.querySelector('[data-type]');
if (say && !calm) {
  const a = 'Teach me to ', words = [['create', '/ai/'], ['read data', '/data/'], ['use the cloud', '/cloud/']], send = document.querySelector('.send'), live = say.querySelector('span'), hot = say.querySelector('i');
  const wait = ms => new Promise(r => setTimeout(r, ms));
  (async () => {
    live.textContent = hot.textContent = ''; for (const c of a) { live.textContent += c; await wait(55); }
    for (let k = 0; ; k = (k + 1) % 3) {
      send.href = words[k][1]; send.setAttribute('aria-label', 'Open: teach me to ' + words[k][0]);
      for (const c of words[k][0]) { hot.textContent += c; await wait(75); } await wait(2600);
      while (hot.textContent) { hot.textContent = hot.textContent.slice(0, -1); await wait(32); }
    }
  })();
}
