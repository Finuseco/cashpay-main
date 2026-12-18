/* Carte d'un continent : pays disponibles colorés, nom sur la carte, bulle avec le titre de l'article, clic = article.
   Données : js/worldmap-data.js (tracés) et js/maps-data.js (généré par tools/build-pays.py). */
(function () {
    'use strict';
    var D = window.WORLD_MAP_DATA, M = window.CASHPAY_MAPS, host = document.getElementById('africamap');
    if (!D || !M || !host) return;
    var key = host.getAttribute('data-continent'), CM = M[key]; if (!CM) return;
    var A = CM.countries, vb = CM.vb.split(' ').map(Number), vx = vb[0], vy = vb[1], vw = vb[2], vh = vb[3];
    var NS = 'http://www.w3.org/2000/svg', COLOR = '#7A22D4';
    function el(t, a, p) { var e = document.createElementNS(NS, t); for (var k in a) e.setAttribute(k, a[k]); if (p) p.appendChild(e); return e; }
    var svg = el('svg', { viewBox: CM.vb, class: 'wm-svg cm-svg', role: 'img', 'aria-label': 'Carte des pays où CashPay est disponible' }, host);
    svg.style.setProperty('--u', vw / 240);
    var g = el('g', {}, svg), lines = el('g', { class: 'afr-lines' }, svg), labels = el('g', { class: 'afr-labels' }, svg);
    var tip = document.createElement('div'); tip.className = 'wm-tip afr-tip'; tip.hidden = true; host.appendChild(tip);
    // seuls les tracés visibles dans le cadre sont dessinés (carte plus légère)
    Object.keys(D.paths).forEach(function (c) {
        if (A[c]) {
            var a = el('a', { href: A[c].href, 'aria-label': A[c].name + ' : ' + A[c].title }, g);
            el('path', { d: D.paths[c], 'data-c': c, class: 'wm-c wm-a', style: 'fill:' + COLOR }, a);
        } else el('path', { d: D.paths[c], class: 'wm-c' }, g);
    });
    var probe = el('path', { d: '' }, svg);
    function mainBox(d) {
        var best = null, ar = -1;
        d.split(/(?=M)/).forEach(function (sp) { probe.setAttribute('d', sp); var b = probe.getBBox(), s = b.width * b.height; if (s > ar) { ar = s; best = b; } });
        return best;
    }
    var small = [], fs = vw * 0.0138;
    Object.keys(A).forEach(function (c) {
        var b = mainBox(D.paths[c]); if (!b) return;
        var anc = CM.anchors && CM.anchors[c];
        var cx = anc ? anc[0] : b.x + b.width / 2, cy = anc ? anc[1] : b.y + b.height / 2, nm = A[c].name;
        var t = el('text', { x: cx, y: cy + fs * 0.3, 'text-anchor': 'middle' }, labels); t.textContent = nm;
        var w = t.getComputedTextLength ? t.getComputedTextLength() : 0, bw = anc ? 1e9 : b.width, bh = anc ? 1e9 : b.height;
        if ((CM.out && CM.out.indexOf(c) >= 0) || bw < Math.max(vw * 0.046, w * 0.9) || bh < fs * 1.5) small.push({ c: c, cx: cx, cy: cy, t: t });
    });
    svg.removeChild(probe);
    [true, false].forEach(function (left) {
        var list = small.filter(function (s) { return (s.cx < vx + vw / 2) === left; }).sort(function (a, b) { return a.cy - b.cy; }), last = -1e9;
        list.forEach(function (s) {
            var y = Math.min(Math.max(s.cy, last + fs * 1.6, vy + fs), vy + vh - fs); last = y;
            var x = left ? vx + vw * 0.012 : vx + vw * 0.988;
            s.t.setAttribute('x', x); s.t.setAttribute('y', y + fs * 0.3); s.t.setAttribute('text-anchor', left ? 'start' : 'end'); s.t.setAttribute('class', 'afr-out');
            var w = s.t.getComputedTextLength ? s.t.getComputedTextLength() : fs * 6;
            el('line', { x1: s.cx, y1: s.cy, x2: left ? x + w + fs * 0.3 : x - w - fs * 0.3, y2: y, class: 'afr-ln' }, lines);
            el('circle', { cx: s.cx, cy: s.cy, r: fs * 0.28, class: 'afr-dot' }, lines);
        });
    });
    function show(c, ev) {
        var d = A[c]; if (!d) return;
        tip.innerHTML = '<b>' + d.name + '</b><span>' + d.title + '</span><span>Devises : ' + d.cur + '</span><em>Lire l’article →</em>';
        tip.hidden = false;
        var r = host.getBoundingClientRect();
        tip.style.left = Math.min(Math.max(ev.clientX - r.left, 130), r.width - 130) + 'px'; tip.style.top = (ev.clientY - r.top) + 'px';
    }
    g.addEventListener('pointermove', function (e) { var c = e.target.getAttribute && e.target.getAttribute('data-c'); if (c) show(c, e); else tip.hidden = true; });
    g.addEventListener('pointerdown', function (e) { var c = e.target.getAttribute && e.target.getAttribute('data-c'); if (c && e.pointerType !== 'mouse') show(c, e); });
    g.addEventListener('pointerleave', function () { tip.hidden = true; });
    g.addEventListener('focusin', function (e) {
        var p = e.target.querySelector && e.target.querySelector('path'); if (!p) return;
        var b = p.getBoundingClientRect(); show(p.getAttribute('data-c'), { clientX: b.left + b.width / 2, clientY: b.top });
    });
    g.addEventListener('focusout', function () { tip.hidden = true; });
})();
