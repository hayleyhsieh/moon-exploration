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

  /* ---- mobile sticky book bar ---- */
  var bb = document.querySelector('.book-bar');
  if (bb) {
    var bbl = bb.querySelector('a'), hide = 0;
    var lastY = window.scrollY, up = false;
    var upd = function () {
      var y = window.scrollY;
      if (y < lastY - 4) up = true; else if (y > lastY + 4) up = false;
      lastY = y;
      var on = y > 600 && !hide && up;
      bb.classList.toggle('on', on); bb.setAttribute('aria-hidden', on ? 'false' : 'true'); bbl.tabIndex = on ? 0 : -1;
    };
    if ('IntersectionObserver' in window) {
      var seen = new Set();
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (e) { if (e.isIntersecting) seen.add(e.target); else seen.delete(e.target); });
        hide = seen.size; upd();
      });
      document.querySelectorAll('.cta-band, .site-footer').forEach(function (el) { io.observe(el); });
    }
    window.addEventListener('scroll', upd, { passive: true }); upd();
  }
  /* ---- mobile language globe ---- */
  var lb = document.querySelector('.lang-btn'), lp = document.querySelector('.lang-pop');
  if (lb && lp) {
    var closeL = function () { lp.hidden = true; lb.setAttribute('aria-expanded', 'false'); };
    lb.addEventListener('click', function (ev) { ev.stopPropagation(); var o = lp.hidden; lp.hidden = !o; lb.setAttribute('aria-expanded', o); });
    document.addEventListener('click', function (ev) { if (!lp.contains(ev.target)) closeL(); });
    document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') closeL(); });
  }
  /* ---- mobile nav + dropdown ---- */
  var tg = document.querySelector('.nav-toggle'), nav = document.getElementById('nav');
  if (tg && nav) tg.addEventListener('click', function () {
    var o = nav.classList.toggle('open'); tg.setAttribute('aria-expanded', o);
  });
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
      setTimeout(function () { hero.classList.add('landed'); hero.classList.remove('fading', 'walking'); }, 520);
    };
    var showAll = function () { prints.forEach(function (p) { p.classList.add('on'); }); hero.classList.add('landed'); };
    var hint = hero.querySelector('.hero-hint'), msg = hint.querySelector('.msg'), stepsEl = hint.querySelector('.steps'), contBtn = hint.querySelector('.cont');
    var go = function () {
      if (hero.classList.contains('walking')) return;
      hero.classList.add('walking');
      /* step one happens at once, then we pause to celebrate; the visitor decides when to go on */
      prints[0].classList.add('on');
      stepsEl.textContent = '';
      /* a short beat: let the first footprint land before the celebration appears */
      setTimeout(function () {
        msg.textContent = hint.getAttribute('data-win');
        contBtn.hidden = false; contBtn.focus({ preventScroll: true });
      }, 1300);
      contBtn.addEventListener('click', function () {
        contBtn.hidden = true; msg.textContent = '';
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
      function tick() {
        if (hero.classList.contains('landed')) return;
        pos++;
        var lines = full.slice(0, pos).split('\n');
        q.textContent = '';
        for (var li = 0; li < lines.length; li++) { q.appendChild(document.createTextNode(lines[li])); if (li < lines.length - 1) q.appendChild(document.createElement('br')); }
        q.appendChild(caret);
        if (pos < full.length) setTimeout(tick, full.charAt(pos - 1) === '\n' ? 450 : 45);
        else {
          hero.classList.remove('typing');
          /* a beat after "a giant leap", the signature fades in, then the button follows */
          hero.classList.add('start-wait');
          if (by) setTimeout(function () { by.classList.add('by-in'); q.appendChild(by); }, 800);
          setTimeout(function () { hero.classList.remove('start-wait'); hero.classList.add('start-pop'); }, 1200);
        }
      }
      setTimeout(tick, 600);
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

  /* ---- accessibility toggles (calm mode, larger text) ---- */
  var root = document.documentElement, store = {};
  try { store = window.localStorage || {}; } catch (e) {}
  [['calm', 'calm'], ['bigtext', 'bigtext']].forEach(function (pair) {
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
