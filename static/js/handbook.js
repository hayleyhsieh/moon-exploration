/* /unstuck-handbook/: passphrase, fill-in answers and summary. Answers stay in this browser (localStorage). */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var KEY = 'unstuck-handbook', OPEN = 'unstuck-handbook-open';
  var T = JSON.parse($('hb-txt').textContent), PW = JSON.parse($('hb-pw').textContent);
  var get = function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } };
  var set = function (k, v) { try { if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) {} };
  var data = {};
  try { data = JSON.parse(get(KEY)) || {}; } catch (e) {}
  var fields = [].slice.call(document.querySelectorAll('#hb [data-k]'));

  function norm(s) { return s.normalize('NFKC').toLowerCase().replace(/[\s\p{P}\p{S}]+/gu, ''); }
  function open(focus) {
    $('hb').hidden = false; $('hb-gate').hidden = true;
    if (focus) { $('hb').focus({ preventScroll: true }); $('hb').scrollIntoView(); }
  }
  $('hb-gate').addEventListener('submit', function (ev) {
    ev.preventDefault();
    if (PW.indexOf(norm($('hb-pass').value)) > -1) { set(OPEN, '1'); open(true); }
    else { $('hb-no').textContent = ''; setTimeout(function () { $('hb-no').textContent = $('hb-no').dataset.msg; }, 30); $('hb-pass').focus(); }
  });
  if (get(OPEN) === '1') open(false);

  var val = function (k) { return (data[k] || '').trim(); };
  function rows() {
    var r = [], add = function (label, v) { if (v) r.push([label, v]); };
    var a = val('score1'), b = val('score2');
    add(T.sumScore, a && b ? a + ' → ' + b : a || b);
    add(T.s1Q, val('stuck')); add(T.s2Q, val('want'));
    add(T.sumVoice, [val('name'), val('says')].filter(Boolean).join(' / ')); add(T.sumVoiceAct, val('act'));
    add(T.s3Q, val('step')); add(T.whenQ, val('when')); add(T.whoQ, val('who'));
    return r;
  }
  function draw() {
    [].forEach.call(document.querySelectorAll('[data-name]'), function (n) { n.textContent = val('name') || T.voiceName; });
    ['score1', 'score2'].forEach(function (k) { $('hb-' + k + '-out').textContent = val(k); });
    var list = $('hb-list'), r = rows(); list.textContent = '';
    r.forEach(function (x) {
      var dt = document.createElement('dt'), dd = document.createElement('dd');
      dt.textContent = x[0]; dd.textContent = x[1]; list.appendChild(dt); list.appendChild(dd);
    });
    $('hb-empty').hidden = r.length > 0; $('hb-copy').disabled = !r.length;
  }
  fields.forEach(function (f) {
    if (data[f.dataset.k]) f.value = data[f.dataset.k];
    ['input', 'change'].forEach(function (t) {
      f.addEventListener(t, function () { data[f.dataset.k] = f.value; set(KEY, JSON.stringify(data)); draw(); });
    });
    if (f.type === 'range') f.addEventListener('click', function () { data[f.dataset.k] = f.value; set(KEY, JSON.stringify(data)); draw(); });
  });

  var flash = function (b, on, off) { b.textContent = on; setTimeout(function () { b.textContent = off; }, 1800); };
  $('hb-copy').addEventListener('click', function () {
    var b = this, text = T.sumH + '\n\n' + rows().map(function (x) { return x[0] + '\n' + x[1]; }).join('\n\n') + '\n\nHayley Hsieh, Moon Exploration\nhayleyhsieh.com';
    var old = function () {
      var t = document.createElement('textarea'); t.value = text; t.setAttribute('readonly', ''); t.style.cssText = 'position:fixed;top:0;opacity:0';
      document.body.appendChild(t); t.select(); var ok = document.execCommand('copy'); t.remove(); if (ok) flash(b, T.copied, T.copy);
    };
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(function () { flash(b, T.copied, T.copy); }, old); else old();
  });
  var armed = 0;
  $('hb-clear').addEventListener('click', function () {
    var b = this;
    if (!armed) { armed = 1; b.textContent = T.clearAsk; setTimeout(function () { armed = 0; b.textContent = T.clear; }, 4000); return; }
    armed = 0; b.textContent = T.clear; data = {}; set(KEY, null);
    fields.forEach(function (f) { f.value = f.type === 'range' ? 5 : ''; }); draw(); $('hb').scrollIntoView();
  });
  // site.js swaps the photo for the YouTube player on click. Give each player its own full-screen button,
  // because the Shorts player often hides YouTube's. iPhones can't do this for a player, so no button there.
  [].forEach.call(document.querySelectorAll('.hb-vids .vidfig'), function (fig) {
    new MutationObserver(function (m, ob) {
      var f = fig.querySelector('iframe'); if (!f) return;
      ob.disconnect(); f.allow += '; fullscreen';
      if (!document.fullscreenEnabled || !f.requestFullscreen) return;
      var b = document.createElement('button'); b.type = 'button'; b.className = 'hb-full'; b.textContent = T.full;
      b.addEventListener('click', function () { f.requestFullscreen().catch(function () { b.remove(); }); });
      fig.appendChild(b);
    }).observe(fig, { childList: true });
  });
  draw();
})();
