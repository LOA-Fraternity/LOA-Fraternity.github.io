/* Page scripts. One block per page, picked by <body data-page="...">. */
(function(){
  const {esc, json} = LOA, page = document.body.dataset.page;
  const MONTHS = ['JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC'];
  const MN = ['January','February','March','April','May','June','July','August','September','October','November','December'];
  const KEEP = new Set(['LOA','UT','SEC','NCAA','TCU','LSU','UTSA','UTRGV','A&M','TBA','II','III','FL','LMU']);
  const SMALL = new Set(['of','at','vs','and','the','for','in','on','to','or']);
  const photo = f => 'assets/photos/' + f, thumb = f => 'assets/thumbs/' + f;
  const ARCH = 'From the archives';
  const cap = p => p.label || p.album || '';
  const img = (p, lazy = true, big = false) => `<img src="${thumb(p.file)}" alt="${esc(cap(p))}" width="${p.w}" height="${p.h}"${lazy ? ' loading="lazy"' : ''} decoding="async">`;

  /* ---------- date helpers (Texas time, so everyone sees the same day) ---------- */
  function todayParts(){
    const p = Object.fromEntries(new Intl.DateTimeFormat('en-US', {timeZone:'America/Chicago', year:'numeric', month:'2-digit', day:'2-digit'}).formatToParts(new Date()).map(x => [x.type, x.value]));
    return {y:+p.year, m:+p.month, d:+p.day};
  }
  const iso = (y, m, d) => `${y}-${String(m).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
  function mondayOnOrBefore(t){
    const dt = new Date(Date.UTC(t.y, t.m - 1, t.d)); dt.setUTCDate(dt.getUTCDate() - ((dt.getUTCDay() + 6) % 7));
    return iso(dt.getUTCFullYear(), dt.getUTCMonth() + 1, dt.getUTCDate());
  }

  /* ---------- scripture of the day: any element with data-scripture ---------- */
  function scripture(){
    const boxes = document.querySelectorAll('[data-scripture]'); if (!boxes.length) return;
    json('data/scripture.json').then(list => {
      const t = todayParts();
      /* day of year counted in a leap year, so Feb 29 has its own verse and every date keeps the same verse every year */
      const idx = Math.round((Date.UTC(2024, t.m - 1, t.d) - Date.UTC(2024, 0, 1)) / 864e5) % list.length;
      const v = list[idx];
      boxes.forEach(b => {
        b.innerHTML = `<div class="verse"><p class="eyebrow">Scripture of the day</p><blockquote class="verse-text">${esc(v.text)}</blockquote><p class="verse-ref">${esc(v.ref)}</p></div>`;
        requestAnimationFrame(() => requestAnimationFrame(() => b.querySelector('.verse').classList.add('show')));
      });
    }).catch(() => boxes.forEach(b => b.hidden = true));
  }

  /* ---------- member of the week ---------- */
  function spotlight(){
    const box = document.getElementById('spotlight'); if (!box) return;
    json('data/spotlight.json').then(list => {
      if (!list.length) { box.closest('section').hidden = true; return; }
      list = list.slice().sort((a, b) => (a.week_start < b.week_start ? 1 : -1));
      const mon = mondayOnOrBefore(todayParts());
      let m = list.find(x => x.week_start === mon), label = 'Member of the week';
      if (!m) { m = list.find(x => x.week_start <= mon) || list[0]; label = 'Member spotlight'; }
      const pic = m.photo ? `<img class="photo" src="${esc(m.photo)}" alt="${esc(m.name)}" loading="lazy">` : `<img class="crest" src="assets/crest.png" alt="" width="160" height="160">`;
      const chips = [m.class && 'Class: ' + m.class, m.role].filter(Boolean).map(c => `<span class="tagchip">${esc(c)}</span>`).join('');
      const facts = [m.year_major, m.hometown].filter(Boolean).map(esc).join(' &middot; ');
      box.innerHTML = `<article class="spot" data-reveal><div class="spot-ph">${pic}</div><div class="spot-body"><p class="eyebrow">${label}</p><h3>${esc(m.name)}</h3><div class="chip-row">${chips}</div>${facts ? `<p class="spot-facts">${facts}</p>` : ''}<p class="spot-blurb">${esc(m.blurb || '')}</p>${m.linkedin ? `<a class="btn btn-brand" href="${esc(m.linkedin)}" target="_blank" rel="noopener">See on LinkedIn ${LOA.arrow}</a>` : ''}</div></article>`;
      LOA.observe(box);
    }).catch(() => box.closest('section').hidden = true);
  }

  /* ---------- lightbox ---------- */
  function lightbox(list){
    const lb = document.createElement('div'); lb.className = 'lb'; lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true'); lb.setAttribute('aria-label', 'Photo viewer');
    lb.innerHTML = '<button class="x" aria-label="Close" type="button">&times;</button><button class="p" aria-label="Previous photo" type="button">&#8249;</button><figure><img alt=""><figcaption></figcaption></figure><button class="n" aria-label="Next photo" type="button">&#8250;</button>';
    document.body.appendChild(lb);
    const im = lb.querySelector('img'), capEl = lb.querySelector('figcaption'); let i = 0, last = null;
    function show(n, first){
      i = (n + list.length) % list.length; const p = list[i];
      const set = () => { im.src = photo(p.file); im.alt = cap(p); capEl.textContent = `${cap(p) ? cap(p) + '   ' : ''}${i + 1} of ${list.length}`; im.classList.remove('swap'); };
      if (first) set(); else { im.classList.add('swap'); setTimeout(set, 160); }
      [i + 1, i - 1].forEach(k => { const q = list[(k + list.length) % list.length]; new Image().src = photo(q.file); });
    }
    const open = n => { last = document.activeElement; lb.classList.add('open'); document.body.style.overflow = 'hidden'; show(n, true); lb.querySelector('.x').focus(); };
    const close = () => { lb.classList.remove('open'); document.body.style.overflow = ''; if (last) last.focus(); };
    lb.querySelector('.x').onclick = close; lb.querySelector('.p').onclick = () => show(i - 1); lb.querySelector('.n').onclick = () => show(i + 1);
    lb.addEventListener('click', e => { if (e.target === lb) close(); });
    addEventListener('keydown', e => { if (!lb.classList.contains('open')) return; if (e.key === 'Escape') close(); if (e.key === 'ArrowLeft') show(i - 1); if (e.key === 'ArrowRight') show(i + 1); });
    let x0 = null; lb.addEventListener('touchstart', e => { x0 = e.touches[0].clientX; }, {passive:true});
    lb.addEventListener('touchend', e => { if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 40) show(i + (dx < 0 ? 1 : -1)); x0 = null; });
    return open;
  }

  /* ---------- home ---------- */
  function home(cfg){
    const s = cfg.stats;
    const items = [
      [s.founded, '', 'Founded in 1990', true],
      [s.chapters, '', 'Chapters: UT Austin and Texas State University in San Marcos'],
      [s.actives, '', 'Actives in the directory'],
      [s.alumni, '+', 'Alumni on the roster']
    ];
    document.getElementById('stats').innerHTML = items.map(([n, suf, label, plain]) =>
      `<div class="stat" data-reveal><b data-count="${n}" data-suffix="${suf}"${plain ? ' data-plain' : ''}>0</b><span>${esc(label)}</span></div>`).join('');
    LOA.observe(document.getElementById('stats'));
    spotlight(); 
    json('data/photos.json').then(ph => {
      const pick = ph.filter((_, i) => i % 2 === 0).slice(0, 30);
      const row = pick.map(p => `<a class="ph-in" href="photos.html" tabindex="-1" aria-hidden="true">${img(p)}</a>`).join('');
      document.getElementById('track').innerHTML = row + row;
    });
  }

  /* ---------- events ---------- */
  function niceTitle(t){
    t = t.replace(/\s*\(\s*\d{1,2}(:\d{2})?\s?(AM|PM)(\s?(-|OR|TO)\s?\d{1,2}(:\d{2})?\s?(AM|PM))?[^)]*\)/gi, '').replace(/\s*\(TIME TBA\)/i, '').replace(/\s{2,}/g, ' ').trim();
    if (t !== t.toUpperCase()) return t;
    return t.toLowerCase().split(' ').map((w, i) => { const u = w.toUpperCase();
      if (KEEP.has(u)) return u; if (i && SMALL.has(w)) return w;
      return w.replace(/(^|[(\-'])([a-z])/g, (m, a, b) => a + b.toUpperCase()); }).join(' ').replace(/'S\b/g, "'s");
  }
  function cat(t){
    if (/^(TEXAS |SEC |SUPER BOWL|MEN'S MARCH|WOMEN'S MARCH)/.test(t)) return 'Sports';
    if (/(LENT|EASTER|ASH WED|HOLY|PALM|PENTECOST|DIVINE MERCY|GOOD FRIDAY)/.test(t)) return 'Faith';
    if (/^(UT |FINALS|FIRST DAY|LAST DAY|STUDY DAYS|MLK|MOTHER)/.test(t)) return 'Campus';
    return 'Chapter';
  }
  function timeText(e){
    if (e.allday) return 'All day';
    const f = d => new Date(d).toLocaleTimeString('en-US', {hour:'numeric', minute:'2-digit', timeZone:'America/Chicago'}).replace(':00', '');
    return e.end && e.end !== e.start && cat(e.title) !== 'Sports' ? `${f(e.start)} to ${f(e.end)}` : f(e.start);
  }
  function events(){
    const box = document.getElementById('events'), chips = document.getElementById('chips'), more = document.getElementById('more');
    json('data/events.json').then(d => {
      const all = d.events.map(e => { const dt = new Date(e.allday ? e.start + 'T12:00:00' : e.start); return {...e, dt, c: e.category || (/alumni/i.test(e.title + ' ' + (e.description || '')) ? 'Alumni' : cat(e.title)), nt: niceTitle(e.title)}; });
      const tzDay = x => x.start.slice(0, 10);
      let cur = 'Chapter and faith', n = 14;
      const draw = () => {
        const list = all.filter(e => cur === 'All' || (cur === 'Chapter and faith' ? (e.c === 'Chapter' || e.c === 'Faith') : e.c === cur));
        box.innerHTML = list.slice(0, n).map(e => {
          const [y, m, dd] = tzDay(e).split('-').map(Number);
          const long = e.allday && e.end > e.start ? ` to ${MN[+e.end.slice(5, 7) - 1]} ${+e.end.slice(8, 10)}` : '';
          return `<article class="event" data-reveal><div class="badge"><small>${MONTHS[m - 1]}</small><b>${dd}</b></div><div><span class="tag">${e.c}</span><h3>${esc(e.nt)}</h3><p>${esc(timeText(e))}${long}${e.location ? ' at ' + esc(e.location) : ''}</p></div></article>`; }).join('') || (cur === 'Alumni' ? '<div class="empty"><strong>No alumni events on the calendar yet.</strong><br>Tailgates, reunions and dinners will show up here as soon as they are added.</div>' : '<div class="empty">Nothing listed for this filter right now.</div>');
        more.hidden = list.length <= n; LOA.observe(box);
      };
      chips.innerHTML = ['All', 'Chapter and faith', 'Alumni', 'Sports', 'Campus'].map(c => `<button class="chip" type="button" aria-pressed="${c === 'Chapter and faith'}">${c}</button>`).join('');
      chips.onclick = e => { const b = e.target.closest('.chip'); if (!b) return; cur = b.textContent; n = 14; chips.querySelectorAll('.chip').forEach(x => x.setAttribute('aria-pressed', x === b)); draw(); };
      more.onclick = () => { n += 14; draw(); };
      document.getElementById('updated').textContent = new Date(d.generated).toLocaleDateString('en-US', {month:'long', day:'numeric', year:'numeric'});
      draw();
    }).catch(() => { box.innerHTML = '<div class="empty">Events could not load. Use the calendar below.</div>'; });
    const fr = document.getElementById('calframe'), base = 'https://calendar.google.com/calendar/embed?src=loa%40utcatholic.org&ctz=America%2FChicago&mode=';
    document.querySelectorAll('[data-mode]').forEach(b => b.onclick = () => { fr.src = base + b.dataset.mode;
      document.querySelectorAll('[data-mode]').forEach(x => x.setAttribute('aria-pressed', x === b)); });
  }

  /* ---------- photos ---------- */
  function photos(){
    json('data/photos.json').then(list => {
      list.sort((a, b) => (a.date < b.date ? 1 : a.date > b.date ? -1 : a.file < b.file ? -1 : 1));
      list.forEach(p => { if (!p.album) p.album = MN[+p.date.slice(5, 7) - 1] + ' ' + p.date.slice(0, 4); });
      /* albums: months newest first, "From the archives" always last */
      const names = [...new Set(list.map(p => p.album))].sort((x, y) => (x === ARCH) - (y === ARCH));
      const flat = [], groups = new Map(names.map(n => [n, []]));
      names.forEach(n => list.filter(p => p.album === n).forEach(p => { groups.get(n).push([p, flat.length]); flat.push(p); }));
      const open = lightbox(flat);
      document.getElementById('gallery').innerHTML = [...groups].map(([m, arr]) =>
        `<section class="month"><h2 data-reveal="slide">${esc(m)} <small>${arr.length} PHOTO${arr.length > 1 ? 'S' : ''}</small></h2>${m === ARCH ? '<p class="lead album-sub">Undated prints from the 1990s and early 2000s</p>' : ''}<div class="masonry">${arr.map(([p, i]) =>
          `<figure class="ph" data-reveal="photo"><a class="ph-in" href="${photo(p.file)}" data-i="${i}" aria-label="Open photo${cap(p) ? ' from ' + esc(cap(p)) : ''}">${img(p)}</a>${p.label ? `<figcaption class="plabel">${esc(p.label)}</figcaption>` : ''}</figure>`).join('')}</div></section>`).join('');
      document.getElementById('gallery').onclick = e => { const a = e.target.closest('[data-i]'); if (!a) return; e.preventDefault(); open(+a.dataset.i); };
      LOA.observe(document.getElementById('gallery'));
    });
  }

  /* ---------- alumni ---------- */
  function alumni(cfg){
    const box = document.getElementById('people'), q = document.getElementById('q'), sel = document.getElementById('cls'), more = document.getElementById('more'), cnt = document.getElementById('cnt');
    json('data/alumni.json').then(all => {
      const classes = [...new Set(all.map(a => a.class).filter(Boolean))];
      sel.innerHTML = '<option value="">All classes</option>' + classes.map(c => `<option>${esc(c)}</option>`).join('') + '<option value="__none">Class not listed</option>';
      let n = 60;
      const draw = () => {
        const t = q.value.trim().toLowerCase(), c = sel.value;
        const list = all.filter(a => (!c || (c === '__none' ? !a.class : a.class === c)) && (!t || `${a.first} ${a.last} ${a.city} ${a.state} ${a.class}`.toLowerCase().includes(t)));
        cnt.textContent = `${list.length} of ${all.length} alumni`;
        box.innerHTML = list.slice(0, n).map(a => {
          const place = [a.city, a.state].filter(Boolean).join(', ');
          const sub = encodeURIComponent('Update my info: ' + a.first + ' ' + a.last);
          return `<article class="person" data-reveal><span class="cls">${esc(a.class || 'Class not listed')}</span><h3>${esc(a.first)} ${esc(a.last)}</h3><p>${esc(place || 'Location not listed')}</p><a href="mailto:${esc(cfg.email)}?subject=${sub}">Update my info</a></article>`; }).join('') || '<div class="empty">No one matches. Try a shorter name.</div>';
        more.hidden = list.length <= n; LOA.observe(box);
      };
      q.oninput = sel.onchange = () => { n = 60; draw(); };
      more.onclick = () => { n += 60; draw(); };
      draw();
    });
  }

  /* ---------- give ---------- */
  function give(cfg){
    const g = cfg.give;
    document.querySelectorAll('[data-pay]').forEach(el => { const v = g[el.dataset.pay];
      el.innerHTML = v ? `<strong>${esc(v)}</strong>` : '<span class="soon">Coming soon</span>'; });
    document.getElementById('givenote').textContent = g.note;
    document.querySelectorAll('[data-mail]').forEach(a => a.href = 'mailto:' + cfg.email);
  }

  /* ---------- sound button on video ---------- */
  function video(){
    const v = document.querySelector('video[data-autoplay]'), b = document.getElementById('sound'); if (!v || !b) return;
    b.onclick = () => { v.muted = !v.muted; if (!v.muted) v.play().catch(()=>{}); b.querySelector('span').textContent = v.muted ? 'Tap for sound' : 'Sound on'; };
  }

  document.addEventListener('loa:ready', e => {
    const cfg = e.detail; video(); scripture();
    ({home, events, photos, alumni, give}[page] || (() => {}))(cfg);
    document.querySelectorAll('[data-email]').forEach(a => { a.textContent = cfg.email; a.href = 'mailto:' + cfg.email; });
  });
})();
