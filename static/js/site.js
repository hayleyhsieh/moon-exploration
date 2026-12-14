(function () {
  'use strict';
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---- starfield ---- */
  var cv = document.getElementById('stars');
  if (cv && cv.getContext) {
    var zone = document.querySelector('.hero,.page-hero'); if (zone) zone.insertBefore(cv, zone.firstChild);
    var ctx = cv.getContext('2d'), stars = [], W, H, t0 = 0;
    var size = function () {
      var d = Math.min(window.devicePixelRatio || 1, 2);
      var z = cv.parentNode; W = cv.width = (z.clientWidth || innerWidth) * d; H = cv.height = (z.clientHeight || innerHeight) * d;
      stars = [];
      var n = Math.round((W / d) * (H / d) / 7000);
      for (var i = 0; i < n; i++) stars.push({ x: Math.random() * W, y: Math.random() * H, r: (Math.random() * 1.3 + .3) * d, p: Math.random() * 6.28, s: Math.random() * .8 + .3 });
    };
    var draw = function (t) {
      ctx.clearRect(0, 0, W, H);
      for (var i = 0; i < stars.length; i++) {
        var s = stars[i], a = reduce ? .6 : .35 + .5 * Math.abs(Math.sin(t / 1400 * s.s + s.p));
        ctx.globalAlpha = a; ctx.fillStyle = '#fff6e0';
        ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, 6.28); ctx.fill();
      }
      if (!reduce) requestAnimationFrame(draw);
    };
    size(); addEventListener('resize', size); requestAnimationFrame(draw);
  }


  /* ---- header "Book a call" appears only once the visitor starts scrolling (the first screen stays about the moon) ---- */
  (function () {
    var heroEl = document.querySelector('.hero');
    var upd = function () {
      var on = window.scrollY > 220 && (!heroEl || heroEl.classList.contains('landed'));
      document.body.classList.toggle('show-hdr-book', on);
    };
    window.addEventListener('scroll', upd, { passive: true }); upd();
  })();
  /* ---- mobile language globe ---- */
  var lb = document.querySelector('.lang-btn'), lp = document.querySelector('.lang-pop');
  if (lb && lp) {
    var closeL = function () { lp.hidden = true; lb.setAttribute('aria-expanded', 'false'); };
    lb.addEventListener('click', function (ev) { ev.stopPropagation(); var nt = document.querySelector('.nav-toggle'); if (nt && nt.getAttribute('aria-expanded') === 'true') nt.click(); var o = lp.hidden; lp.hidden = !o; lb.setAttribute('aria-expanded', o); });
    document.addEventListener('click', function (ev) { if (!lp.contains(ev.target)) closeL(); });
    document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') closeL(); });
  }
  /* ---- mobile nav + dropdown ---- */
  var tg = document.querySelector('.nav-toggle'), nav = document.getElementById('nav');
  if (tg && nav) {
    var scrim = document.querySelector('.nav-scrim'), ncl = nav.querySelector('.nav-close');
    var setNav = function (o, back) {
      nav.classList.toggle('open', o); tg.setAttribute('aria-expanded', o); document.body.classList.toggle('nav-open', o);
      if (o && ncl) setTimeout(function () { ncl.focus({ preventScroll: true }); }, 60);
      if (!o && back) tg.focus({ preventScroll: true });
    };
    tg.addEventListener('click', function () { setNav(!nav.classList.contains('open')); });
    if (scrim) scrim.addEventListener('click', function () { setNav(false); });
    if (ncl) ncl.addEventListener('click', function () { setNav(false, true); });
    document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && nav.classList.contains('open')) setNav(false, true); });
    nav.addEventListener('click', function (ev) { var a = ev.target.closest('a[href], .search-btn'); if (a) setNav(false); });
    window.addEventListener('resize', function () { if (window.innerWidth > 1160 && nav.classList.contains('open')) setNav(false); });
    /* swipe the drawer to the right to close it */
    var tx = 0, ty = 0;
    nav.addEventListener('touchstart', function (ev) { tx = ev.touches[0].clientX; ty = ev.touches[0].clientY; }, { passive: true });
    nav.addEventListener('touchend', function (ev) { var t = ev.changedTouches[0]; if (t.clientX - tx > 70 && Math.abs(t.clientY - ty) < 60) setNav(false, true); }, { passive: true });
  }
  var dds = document.querySelectorAll('.dropdown');
  dds.forEach(function (dd) {
    var ddb = dd.querySelector('.dd-btn');
    ddb.addEventListener('click', function () {
      var o = !dd.classList.contains('open');
      dds.forEach(function (x) { x.classList.remove('open'); x.querySelector('.dd-btn').setAttribute('aria-expanded', 'false'); });
      if (o) { dd.classList.add('open'); ddb.setAttribute('aria-expanded', 'true'); }
    });
  });
  document.addEventListener('click', function (e) {
    dds.forEach(function (dd) { if (!dd.contains(e.target)) { dd.classList.remove('open'); dd.querySelector('.dd-btn').setAttribute('aria-expanded', 'false'); } });
  });

  /* ---- hero: quote -> "Start exploring" -> footsteps walk by themselves -> landed ---- */
  var hero = document.querySelector('.hero');
  if (hero) {
    var prints = hero.querySelectorAll('.print'), N = prints.length;
    var count = hero.querySelector('.count'), startBtn = hero.querySelector('.start');
    var land = function () {
      hero.classList.add('fading');
      setTimeout(function () { hero.classList.add('landed'); document.body.classList.add('hero-landed'); hero.classList.remove('fading', 'walking'); }, 520);
    };
    var showAll = function () { prints.forEach(function (p) { p.classList.add('on'); }); hero.classList.add('landed'); document.body.classList.add('hero-landed'); };
    /* the first step: a soft thud, a dust ring and a few moon-dust sparks, so it feels like a big moment (skipped for reduced motion / calm mode) */
    var impact = function (print) {
      var art = print.parentNode, calmOn = document.documentElement.classList.contains('calm');
      if (reduce || calmOn || !art) return;
      var ar = art.getBoundingClientRect(), pr = print.getBoundingClientRect();
      var fx = document.createElement('span'); fx.className = 'impact'; fx.setAttribute('aria-hidden', 'true');
      fx.style.left = (pr.left - ar.left + pr.width / 2) + 'px'; fx.style.top = (pr.top - ar.top + pr.height / 2) + 'px';
      var ring = document.createElement('i'); ring.className = 'ring'; fx.appendChild(ring);
      for (var k = 0; k < 9; k++) {
        var d = document.createElement('i'); d.className = 'dust';
        var ang = (k / 9) * Math.PI * 2 + Math.random() * .5, dist = 38 + Math.random() * 34;
        d.style.setProperty('--dx', Math.round(Math.cos(ang) * dist) + 'px'); d.style.setProperty('--dy', Math.round(Math.sin(ang) * dist * .6 - 8) + 'px');
        fx.appendChild(d);
      }
      art.appendChild(fx); art.classList.add('thud'); hero.classList.add('flash');
      setTimeout(function () { art.classList.remove('thud'); hero.classList.remove('flash'); if (fx.parentNode) fx.parentNode.removeChild(fx); }, 1800);
    };
    var hint = hero.querySelector('.hero-hint'), msg = hint.querySelector('.msg'), stepsEl = hint.querySelector('.steps'), contBtn = hint.querySelector('.cont');
    var go = function () {
      if (hero.classList.contains('walking')) return;
      hero.classList.add('walking');
      /* step one happens at once, then we pause to celebrate; the visitor decides when to go on */
      prints[0].classList.add('on');
      impact(prints[0]);
      stepsEl.textContent = '';
      /* a short beat: let the first footprint land before the celebration appears */
      /* everything is laid out at once (so nothing jumps), then revealed in order: cheer -> second line -> Continue last */
      var win = hint.getAttribute('data-win'), m = win.match(/^([\s\S]*?)\n\s*\n([\s\S]+)$/) || win.match(/^([\s\S]*?[!\uFF01])\s*([\s\S]+)$/);
      var showBtn = function () { contBtn.classList.remove('wait'); contBtn.focus({ preventScroll: true }); };
      contBtn.hidden = false; contBtn.classList.add('wait');
      var a, b; msg.textContent = '';
      var calmNow = document.documentElement.classList.contains('calm'); try { calmNow = calmNow || window.localStorage.me_calm === '1'; } catch (er) {}
      /* type a line into its slot: the untyped rest is invisible but keeps its space, so nothing moves or re-wraps */
      var skipped = false, skipNow = function () { skipped = true; };
      var pause = function (n) { return skipped ? 120 : n; };
      var typeInto = function (el, text, total, done) {
        var chars = Array.from(text), pos = 0;
        var on = document.createElement('span'), caret = document.createElement('span'), off = document.createElement('span');
        caret.className = 'tw-c2'; off.className = 'tw-off';
        el.textContent = ''; el.appendChild(on); el.appendChild(caret); el.appendChild(off);
        var per = /[\u3040-\u30ff\u3400-\u9fff]/.test(text) ? 110 : 55;
        (function tick() {
          pos = skipped ? chars.length : pos + 1;
          on.textContent = chars.slice(0, pos).join(''); off.textContent = chars.slice(pos).join('');
          if (pos < chars.length) setTimeout(tick, chars[pos - 1] === '\n' ? 400 : per);
          else done(caret);
        })();
      };
      if (m) {
        a = document.createElement('span'); a.className = 'win-a wait'; a.textContent = m[1]; a.setAttribute('aria-hidden', 'true');
        b = document.createElement('span'); b.className = 'win-b wait'; b.textContent = m[2]; b.setAttribute('aria-hidden', 'true');
        var sr = document.createElement('span'); sr.className = 'sr-only'; sr.textContent = win.replace(/\s*\n\s*/g, ' ');
        msg.appendChild(a); msg.appendChild(b); msg.appendChild(sr);
      }
      /* a short beat: let the first footprint land, then type the cheer, then the second line, and only then show Continue */
      setTimeout(function () {
        if (!m) { msg.textContent = win; setTimeout(showBtn, 2200); return; }
        if (calmNow) { a.classList.remove('wait'); b.classList.remove('wait'); setTimeout(showBtn, 900); return; }
        a.classList.remove('wait');
        document.addEventListener('pointerdown', skipNow); document.addEventListener('keydown', skipNow);
        typeInto(a, m[1], 0, function (c1) {
          setTimeout(function () {
            c1.parentNode && c1.parentNode.removeChild(c1); b.classList.remove('wait');
            typeInto(b, m[2], 0, function (c2) { setTimeout(function () { c2.parentNode && c2.parentNode.removeChild(c2); document.removeEventListener('pointerdown', skipNow); document.removeEventListener('keydown', skipNow); showBtn(); }, pause(700)); });
          }, pause(1000));
        });
      }, 800);
      var going = false;
      contBtn.addEventListener('click', function () {
        if (going) return; going = true;
        contBtn.hidden = true; contBtn.classList.add('wait'); msg.textContent = '';
        var i = 1;
        (function step() {
          if (i < N) {
            i++; prints[i - 1].classList.add('on');
            stepsEl.textContent = hint.getAttribute('data-step').replace('{n}', i);
            setTimeout(step, 1000);
          } else { stepsEl.textContent = ''; msg.textContent = hint.getAttribute('data-more'); setTimeout(land, 1800); }
        })();
      });
    };
    if (reduce || location.hash) showAll();
    else if (startBtn) startBtn.addEventListener('click', go);
    /* typewriter quote */
    (function () {
      var q = hero.querySelector('.hero-quote');
      var calm = false; try { calm = window.localStorage.me_calm === '1'; } catch (er) {}
      if (!q || location.hash || calm || document.documentElement.classList.contains('calm')) return;
      var by = q.querySelector('.by'); if (by) q.removeChild(by);
      var full = ''; for (var n = 0; n < q.childNodes.length; n++) { var nd = q.childNodes[n]; full += (nd.nodeType === 3 ? nd.textContent : '\n'); }
      var caret = document.createElement('span'); caret.className = 'tw-caret';
      q.setAttribute('aria-label', full.replace(/\n/g, ' '));
      q.textContent = ''; q.appendChild(caret); hero.classList.add('typing');
      var pos = 0;
      /* same total typing time in every language: Chinese/Japanese characters carry more meaning each, so they type slower per character */
      var perChar = Math.max(32, Math.round(2200 / full.replace(/\n/g, '').length));
      function tick() {
        if (hero.classList.contains('landed')) return;
        pos++;
        var lines = full.slice(0, pos).split('\n');
        q.textContent = '';
        for (var li = 0; li < lines.length; li++) { q.appendChild(document.createTextNode(lines[li])); if (li < lines.length - 1) q.appendChild(document.createElement('br')); }
        q.appendChild(caret);
        if (pos < full.length) setTimeout(tick, full.charAt(pos - 1) === '\n' ? 450 : perChar);
        else {
          hero.classList.remove('typing');
          /* a beat after "a giant leap", the signature fades in, then the button follows */
          hero.classList.add('start-wait');
          if (by) setTimeout(function () { by.classList.add('by-in'); q.appendChild(by); }, 350);
          setTimeout(function () { hero.classList.remove('start-wait'); hero.classList.add('start-pop'); }, 900);
        }
      }
      setTimeout(tick, 300);
    })();
    var skip = hero.querySelector('.skip-intro');
    if (skip) skip.addEventListener('click', function () { showAll(); });
    document.documentElement.classList.contains('js') && hero.setAttribute('data-ready', '1');
  }

  /* ---- reveal on scroll ---- */
  var rev = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('seen'); io.unobserve(e.target); } });
    }, { threshold: .12, rootMargin: '0px 0px -6% 0px' });
    rev.forEach(function (el) { io.observe(el); });
  } else rev.forEach(function (el) { el.classList.add('seen'); });

  /* ---- carousel ---- */
  document.querySelectorAll('[data-carousel]').forEach(function (c) {
    var tr = c.querySelector('.track'), step = function () { return (tr.firstElementChild ? tr.firstElementChild.offsetWidth : 400) + 20; };
    c.querySelector('[data-prev]').addEventListener('click', function () { tr.scrollBy({ left: -step(), behavior: 'smooth' }); });
    c.querySelector('[data-next]').addEventListener('click', function () { tr.scrollBy({ left: step(), behavior: 'smooth' }); });
  });

  /* ---- hide events that are already over (the build also does this) ---- */
  var today = new Date().toISOString().slice(0, 10);
  document.querySelectorAll('.events:not(.past) .event[data-date]').forEach(function (el) {
    if (el.getAttribute('data-date') < today) el.style.display = 'none';
  });

  /* ---- moonrise page transition ---- */
  var mr = document.querySelector('.moonrise');
  if (mr && !reduce) {
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[href]');
      if (!a || a.target === '_blank' || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
      var u = new URL(a.href, location.href);
      if (u.origin !== location.origin || (u.pathname === location.pathname && u.hash)) return;
      e.preventDefault(); mr.classList.add('in');
      setTimeout(function () { location.href = a.href; }, 380);
    });
    addEventListener('pageshow', function () { mr.classList.remove('in'); });
  }

  /* ---- text size: standard / large / extra large, remembered across pages ---- */
  var tsStore = {}; try { tsStore = window.localStorage || {}; } catch (e) {}
  var tsRoot = document.documentElement, tsLevel = 0;
  var tsNames = []; document.querySelectorAll('.ts-ctl button').forEach(function (b) { tsNames[+b.getAttribute('data-size')] = (b.getAttribute('aria-label') || '').split(': ').pop(); });
  var tsFoot = document.querySelector('[data-toggle="bigtext"]');
  var setSize = function (n) {
    tsLevel = n; tsRoot.classList.remove('ts-1', 'ts-2', 'bigtext'); if (n) tsRoot.classList.add('ts-' + n);
    document.querySelectorAll('[data-size]').forEach(function (b) { b.setAttribute('aria-pressed', +b.getAttribute('data-size') === n ? 'true' : 'false'); });
    var cy = document.querySelector('[data-size-cycle]'); if (cy) cy.setAttribute('data-level', n);
    if (tsFoot) { tsFoot.setAttribute('aria-pressed', n ? 'true' : 'false'); tsFoot.textContent = n ? tsFoot.dataset.on : tsFoot.dataset.off; }
    try { tsStore.me_size = String(n); } catch (e) {}
  };
  var tsSaved = parseInt(tsStore.me_size, 10); if (isNaN(tsSaved)) tsSaved = tsStore.me_bigtext === '1' ? 1 : 0;
  setSize(tsSaved);
  document.querySelectorAll('[data-size]').forEach(function (b) { b.addEventListener('click', function () { setSize(+b.getAttribute('data-size')); }); });
  var tsCycle = document.querySelector('[data-size-cycle]'); if (tsCycle) tsCycle.addEventListener('click', function () { setSize((tsLevel + 1) % 3); });
  if (tsFoot) tsFoot.addEventListener('click', function () { setSize(tsLevel ? 0 : 1); });
  /* ---- accessibility toggles (calm mode, larger text) ---- */
  var root = document.documentElement, store = {};
  try { store = window.localStorage || {}; } catch (e) {}
  [['calm', 'calm']].forEach(function (pair) {
    var key = pair[0], btn = document.querySelector('[data-toggle="' + key + '"]');
    var set = function (on) {
      root.classList.toggle(pair[1], on);
      if (btn) { btn.setAttribute('aria-pressed', on ? 'true' : 'false'); btn.textContent = on ? btn.dataset.on : btn.dataset.off; }
      try { store['me_' + key] = on ? '1' : '0'; } catch (e) {}
    };
    if (store['me_' + key] === '1') set(true);
    if (btn) btn.addEventListener('click', function () { set(!root.classList.contains(pair[1])); });
  });

  /* ---- site search ---- */
  var dlg = document.getElementById('sitesearch');
  if (dlg && window.fetch) {
    var data = null, q = document.getElementById('ss-q'), out = document.getElementById('ss-r'), none = document.getElementById('ss-none');
    var load = function () { return data ? Promise.resolve(data) : fetch(window.SEARCH_URL).then(function (r) { return r.json(); }).then(function (d) { data = d; return d; }); };
    var toks = function (s) {
      var t = [], parts = s.toLowerCase().split(/\s+/).filter(Boolean);
      parts.forEach(function (w) {
        if (/[\u3000-\u9fff\u3040-\u30ff]/.test(w)) { if (w.length === 1) t.push(w); for (var i = 0; i < w.length - 1; i++) t.push(w.substr(i, 2)); }
        else if (w.length > 1) t.push(w);
      });
      return t;
    };
    var run = function () {
      var v = q.value.trim(); out.innerHTML = ''; none.hidden = true;
      if (!v) return;
      load().then(function (d) {
        var tk = toks(v), res = [];
        d.forEach(function (it) {
          var ti = it.t.toLowerCase(), tx = it.x.toLowerCase(), sc = 0;
          tk.forEach(function (w) { if (ti.indexOf(w) > -1) sc += 3; if (tx.indexOf(w) > -1) sc += 1; });
          if (sc) res.push([sc, it]);
        });
        res.sort(function (a, b) { return b[0] - a[0]; });
        res.slice(0, 8).forEach(function (r) {
          var li = document.createElement('li'), a = document.createElement('a');
          a.href = r[1].u; var b = document.createElement('b'); b.textContent = r[1].t; var sp = document.createElement('span'); sp.textContent = r[1].x.length > 110 ? r[1].x.slice(0, 107) + '…' : r[1].x;
          a.appendChild(b); a.appendChild(sp); li.appendChild(a); out.appendChild(li);
        });
        none.hidden = res.length > 0;
      });
    };
    document.querySelectorAll('[data-search]').forEach(function (b) { b.addEventListener('click', function () { dlg.showModal(); q.focus(); }); });
    q.addEventListener('input', run);
    dlg.querySelectorAll('[data-q]').forEach(function (b) { b.addEventListener('click', function () { q.value = b.dataset.q; run(); q.focus(); }); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
    document.addEventListener('keydown', function (e) { if ((e.key === '/' && !/INPUT|TEXTAREA/.test((document.activeElement || {}).tagName)) ) { e.preventDefault(); dlg.showModal(); q.focus(); } });
  }
})();

/* copy buttons (e.g. WeChat ID) */
document.addEventListener('click', function (ev) {
  var b = ev.target.closest && ev.target.closest('[data-copy]'); if (!b) return;
  var txt = b.getAttribute('data-copy'), old = b.textContent;
  var ok = function () { b.textContent = b.getAttribute('data-done'); setTimeout(function () { b.textContent = old; }, 2000); };
  if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(txt).then(ok, function () {}); }
  else { var ta = document.createElement('textarea'); ta.value = txt; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); ok(); } catch (er) {} document.body.removeChild(ta); }
});

/* video facade: load YouTube only when asked */
document.addEventListener('click',function(ev){var a=ev.target.closest&&ev.target.closest('a.vid[data-yt],a.vid[data-yt-list]');if(!a)return;ev.preventDefault();var f=document.createElement('iframe');var lst=a.getAttribute('data-yt-list');f.src=lst?'https://www.youtube-nocookie.com/embed/videoseries?list='+lst+'&autoplay=1&rel=0&playsinline=1':'https://www.youtube-nocookie.com/embed/'+a.getAttribute('data-yt')+'?autoplay=1&rel=0&playsinline=1';if(lst)f.className='wide';f.title=a.getAttribute('aria-label')||'Video';f.allow='autoplay; encrypted-media; picture-in-picture';f.setAttribute('allowfullscreen','');a.replaceWith(f);f.focus();});
