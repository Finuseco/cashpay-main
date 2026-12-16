/* Carte du monde du réseau CashPay.
   >>> Pour changer les pays disponibles, modifiez uniquement la liste ACTIVE ci-dessous (codes ISO à 2 lettres). <<< */
(function () {
    'use strict';
    var ACTIVE = {
        af: 'CD CG CM CI MG SN ML BF BJ TG NE GA GQ TD CF BI RW UG KE TZ ZM ZW AO MZ ZA NA BW MW ET GH NG GN MA DZ TN EG LR SL',
        eu: 'FR BE DE GB IT ES PT NL CH LU IE AT SE NO DK FI PL GR RO CZ HU RU UA CY',
        am: 'US CA BR MX AR CL CO PE HT DO JM CU EC UY',
        as: 'CN IN JP KR AE SA QA KW TH VN MY ID PH PK TR',
        oc: 'AU NZ FJ PG'
    };
    var CONT = {
        af: { fr: 'Afrique', en: 'Africa', color: '#7A22D4', x: 352, y: 292 },
        eu: { fr: 'Europe', en: 'Europe', color: '#B26BF0', x: 392, y: 104 },
        am: { fr: 'Amériques', en: 'Americas', color: '#5A25B5', x: 66, y: 236 },
        as: { fr: 'Asie', en: 'Asia', color: '#9B4DEB', x: 812, y: 176 },
        oc: { fr: 'Océanie', en: 'Oceania', color: '#D3A6FF', x: 745, y: 414 }
    };
    var D = window.WORLD_MAP_DATA, host = document.getElementById('worldmap');
    if (!D || !host) return;
    var NS = 'http://www.w3.org/2000/svg';
    var en = function () { return window.I18N && window.I18N.lang === 'en'; };
    var set = {}, total = 0, byCont = {};
    Object.keys(ACTIVE).forEach(function (k) {
        byCont[k] = ACTIVE[k].split(' ');
        byCont[k].forEach(function (c) { set[c] = k; total++; });
    });
    function name(c) { return en() ? (D.en[c] || D.fr[c] || c) : (D.fr[c] || D.en[c] || c); }
    function el(tag, attrs, parent) {
        var e = document.createElementNS(NS, tag);
        for (var k in attrs) e.setAttribute(k, attrs[k]);
        if (parent) parent.appendChild(e);
        return e;
    }
    var svg = el('svg', { viewBox: '0 0 900 440.7', role: 'img', 'aria-label': 'Carte du monde des pays où CashPay est disponible', class: 'wm-svg' }, host);
    var g = el('g', {}, svg), labels = el('g', { class: 'wm-labels' }, svg), conts = el('g', { class: 'wm-conts' }, svg);
    var tip = document.createElement('div'); tip.className = 'wm-tip'; tip.hidden = true; host.appendChild(tip);

    Object.keys(D.paths).forEach(function (c) {
        var k = set[c];
        var p = el('path', { d: D.paths[c], 'data-c': c, class: 'wm-c' + (k ? ' wm-a' : ''), tabindex: k ? '0' : '-1' }, g);
        if (k) p.style.fill = CONT[k].color;
    });
    Object.keys(CONT).forEach(function (k) {
        var t = el('text', { x: CONT[k].x, y: CONT[k].y, 'text-anchor': 'middle', 'data-k': k }, conts);
        t.textContent = CONT[k].fr.toUpperCase();
    });
    // noms sur les grands pays disponibles (position = plus grande partie du pays)
    var lab = {}, probe = el('path', { d: '', fill: 'none' }, svg);
    function mainBox(d) {
        var best = null, area = -1;
        d.split(/(?=M)/).forEach(function (sp) {
            probe.setAttribute('d', sp);
            var b = probe.getBBox(), a = b.width * b.height;
            if (a > area) { area = a; best = b; }
        });
        return best;
    }
    Object.keys(set).forEach(function (c) {
        var b = mainBox(D.paths[c]); if (!b || b.width < 30 || b.height < 15) return;
        var t = el('text', { x: b.x + b.width / 2, y: b.y + b.height / 2 + 2, 'text-anchor': 'middle' }, labels);
        t.textContent = name(c); lab[c] = { t: t, w: b.width };
    });
    svg.removeChild(probe);
    function fit() {
        Object.keys(lab).forEach(function (c) {
            lab[c].t.textContent = name(c);
            lab[c].t.style.display = lab[c].t.getComputedTextLength() > lab[c].w * 1.3 ? 'none' : '';
        });
    }

    function show(c, ev) {
        var k = set[c], cur = D.cur[c], cs = [];
        if (k) { if (cur) cs.push(cur); ['USD', 'EUR'].forEach(function (x) { if (cs.indexOf(x) < 0) cs.push(x); }); }
        tip.innerHTML = '<b>' + name(c) + '</b>' + (k
            ? '<span>' + CONT[k][en() ? 'en' : 'fr'] + '</span><span>' + (en() ? 'Currencies' : 'Devises') + ' : ' + cs.join(' · ') + '</span>'
            : '');
        tip.hidden = false;
        var r = host.getBoundingClientRect();
        var x = Math.min(Math.max(ev.clientX - r.left, 70), r.width - 70), y = ev.clientY - r.top;
        tip.style.left = x + 'px'; tip.style.top = y + 'px';
    }
    g.addEventListener('pointermove', function (e) { var c = e.target.getAttribute && e.target.getAttribute('data-c'); if (c) show(c, e); else tip.hidden = true; });
    g.addEventListener('pointerdown', function (e) { var c = e.target.getAttribute && e.target.getAttribute('data-c'); if (c) show(c, e); });
    g.addEventListener('pointerleave', function () { tip.hidden = true; });
    g.addEventListener('focusin', function (e) {
        var c = e.target.getAttribute('data-c'); if (!c) return;
        var b = e.target.getBoundingClientRect(); show(c, { clientX: b.left + b.width / 2, clientY: b.top });
    });
    g.addEventListener('focusout', function () { tip.hidden = true; });

    // liste des pays par continent
    var list = document.getElementById('worldmap-list');
    function renderList() {
        if (!list) return;
        list.innerHTML = Object.keys(CONT).map(function (k) {
            var cs = byCont[k].map(function (c) { return { c: c, n: name(c) }; }).sort(function (a, b) { return a.n.localeCompare(b.n, en() ? 'en' : 'fr'); });
            return '<div class="wm-col"><h3><i style="background:' + CONT[k].color + '"></i>' + CONT[k][en() ? 'en' : 'fr'] +
                ' <em>' + cs.length + '</em></h3><ul>' + cs.map(function (x) { return '<li>' + x.n + '</li>'; }).join('') + '</ul></div>';
        }).join('');
    }
    function refresh() {
        fit();
        conts.querySelectorAll('text').forEach(function (t) { t.textContent = CONT[t.getAttribute('data-k')][en() ? 'en' : 'fr'].toUpperCase(); });
        svg.setAttribute('aria-label', en() ? 'World map of the countries where CashPay is available' : 'Carte du monde des pays où CashPay est disponible');
        renderList();
    }
    document.querySelectorAll('[data-wm-total]').forEach(function (e) { e.textContent = total; });
    document.addEventListener('langchange', refresh);
    refresh();
    window.addEventListener('load', fit);
})();
