/* Shared header, footer, theme, scroll motion. Edit text in data/site.json. */
(function(){
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const page = document.body.dataset.page || '';
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  window.LOA = {esc, reduce, cfg:null, json: u => fetch(u).then(r => r.json())};
  const arrow = '<svg viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';
  LOA.arrow = arrow;

  function themeIcon(){ return document.documentElement.dataset.theme === 'dark'
    ? '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
    : '<svg viewBox="0 0 24 24"><path d="M21 12.8A9 9 0 1111.2 3a7 7 0 009.8 9.8z"/></svg>'; }

  function build(cfg){
    LOA.cfg = cfg;
    const links = cfg.nav.map(n => `<a href="${n.href}"${n.href.replace('.html','') === (page === 'home' ? 'index' : page) ? ' aria-current="page"' : ''}>${esc(n.label)}</a>`).join('');
    const mlinks = cfg.nav.map(n => `<a href="${n.href}">${esc(n.label)}</a>`).join('');
    const h = document.getElementById('site-header');
    if (h) h.outerHTML = `<div class="progress" aria-hidden="true"><i></i></div>
<header class="site-header" id="hdr"><div class="wrap hdr">
 <a class="brand" href="index.html"><img src="assets/favicon.png" alt="" width="44" height="44"><span>${esc(cfg.name)}<small>UT Austin</small></span></a>
 <nav class="nav" aria-label="Main">${links}</nav>
 <button class="icon-btn" id="theme" aria-label="Switch light or dark theme" type="button">${themeIcon()}</button>
 <button class="icon-btn burger" id="burger" aria-label="Open menu" aria-expanded="false" type="button"><svg viewBox="0 0 24 24"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
</div><nav class="mnav" id="mnav" aria-label="Mobile">${mlinks}</nav></header>`;
    const f = document.getElementById('site-footer');
    const soc = Object.entries(cfg.social).filter(([,v]) => v).map(([k,v]) => `<a href="${esc(v)}" target="_blank" rel="noopener">${k[0].toUpperCase()+k.slice(1)}</a>`).join('');
    if (f) f.outerHTML = `<footer class="site-footer"><div class="wrap"><div class="row">
 <div><div class="fbrand"><img src="assets/favicon.png" alt="" width="48" height="48">${esc(cfg.name)}</div>
 <p class="legal">${esc(cfg.footer)}</p><p class="legal">Based at the ${esc(cfg.base)}</p></div>
 <div><h4>Explore</h4>${cfg.nav.map(n => `<a href="${n.href}">${esc(n.label)}</a>`).join('')}</div>
 <div><h4>Contact</h4><a href="mailto:${esc(cfg.email)}">${esc(cfg.email)}</a>${soc}</div>
</div></div></footer>`;
    wire(); motion(); document.dispatchEvent(new CustomEvent('loa:ready', {detail:cfg}));
  }

  function wire(){
    const hdr = document.getElementById('hdr'), bar = document.querySelector('.progress i');
    const burger = document.getElementById('burger'), mnav = document.getElementById('mnav');
    document.getElementById('theme').onclick = e => {
      const d = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
      document.documentElement.dataset.theme = d;
      try { localStorage.setItem('loa-theme', d); } catch(_) {}
      e.currentTarget.innerHTML = themeIcon();
    };
    burger.onclick = () => { const o = mnav.classList.toggle('open'); document.body.classList.toggle('menu-open', o); burger.setAttribute('aria-expanded', o); };
    let tick = false;
    const onScroll = () => {
      if (tick) return; tick = true;
      requestAnimationFrame(() => {
        const y = scrollY, max = document.documentElement.scrollHeight - innerHeight;
        hdr.classList.toggle('scrolled', y > 24);
        bar.style.transform = `scaleX(${max > 0 ? Math.min(1, y / max) : 0})`;
        if (!reduce) document.querySelectorAll('[data-parallax]').forEach(el => {
          const r = el.parentElement.getBoundingClientRect();
          if (r.bottom < -200 || r.top > innerHeight + 200) return;
          el.style.transform = `translate3d(0,${((r.top + r.height / 2 - innerHeight / 2) * -parseFloat(el.dataset.parallax)).toFixed(1)}px,0)`;
        });
        tick = false;
      });
    };
    addEventListener('scroll', onScroll, {passive:true}); addEventListener('resize', onScroll); onScroll();
  }

  /* reveal in AND out for photos, once for text; count-up once */
  function observe(root){
    (root || document).querySelectorAll('[data-reveal]:not([data-seen])').forEach(el => { el.dataset.seen = 1; io.observe(el); });
    (root || document).querySelectorAll('[data-count]:not([data-seen])').forEach(el => { el.dataset.seen = 1; co.observe(el); });
  }
  let io, co;
  function motion(){
    io = new IntersectionObserver(es => {
      const ins = es.filter(e => e.isIntersecting);
      ins.forEach((e, i) => {
        const el = e.target, d = reduce ? 0 : Math.min(i, 7) * 70;
        el.style.transitionDelay = d + 'ms,' + d + 'ms,' + d + 'ms,0s,0s';
        el.classList.add('in');
        setTimeout(() => { el.style.transitionDelay = ''; }, d + 650);
        if (el.dataset.reveal !== 'photo') io.unobserve(el);
      });
      es.filter(e => !e.isIntersecting && e.target.dataset.reveal === 'photo').forEach(e => { e.target.style.transitionDelay = ''; e.target.classList.remove('in'); });
    }, {threshold:.12, rootMargin:'0px 0px -6% 0px'});
    co = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return; co.unobserve(e.target); count(e.target);
    }), {threshold:.4});
    LOA.observe = observe; observe();
    /* safety net: if the observer is slow, reveal what is already on screen */
    const sweep = () => document.querySelectorAll('[data-reveal]:not(.in)').forEach(el => { const r = el.getBoundingClientRect(); if (r.top < innerHeight * .94 && r.bottom > 0) el.classList.add('in'); });
    [500, 1400].forEach(t => setTimeout(sweep, t));
    document.querySelectorAll('video[data-autoplay]').forEach(v => new IntersectionObserver(es => es.forEach(e => e.isIntersecting ? v.play().catch(()=>{}) : v.pause()), {threshold:.25}).observe(v));
  }
  function count(el){
    const to = +el.dataset.count, suf = el.dataset.suffix || '', plain = el.dataset.plain != null;
    const fmt = n => (plain ? String(n) : n.toLocaleString('en-US')) + suf;
    if (reduce) { el.textContent = fmt(to); return; }
    const t0 = performance.now(), dur = 1800;
    (function step(t){ const p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 4);
      el.textContent = fmt(Math.round(to * e)); if (p < 1) requestAnimationFrame(step); })(t0);
  }

  fetch('data/site.json').then(r => r.json()).then(build).catch(err => console.error('site.json failed', err));
})();
