/* Interface publique des taux de change CashPay : lecture seule (GET), aucune donnée envoyée. */
(function () {
    'use strict';
    var CFG = window.CASHPAY_RATES || {};
    var ALL = (window.CASHPAY_COUNTRIES || []).map(function (r) { return { code: r[0], name: r[1], cur: r[2] }; });
    var root = document.getElementById('rates-app');
    if (!root || !ALL.length) return;

    var TXT = {
        fr: { search: 'Rechercher un pays…', list: 'Pays disponibles', checking: 'Vérification des pays disponibles…', none: 'Aucun pays trouvé.', pick: 'Choisissez un pays dans la liste pour voir ses taux en temps réel.', live: 'En direct', updated: 'Mis à jour', ago: 'il y a', s: 's', m: 'min', h: 'h', now: 'à l’instant', next: 'Prochaine mise à jour dans', refresh: 'Actualiser', rates: 'Taux de change', conv: 'Convertisseur', amount: 'Montant', from: 'De', to: 'Vers', result: 'Résultat', rate: 'Taux', unavailable: 'Les taux ne sont pas disponibles pour le moment. Réessayez dans un instant.', noconf: 'La source des taux n’est pas encore configurée sur cette page.', nopair: 'Cette conversion n’est pas disponible pour ce pays.', avail: 'pays disponibles', local: 'Devise nationale', per: 'pour 1', err: 'Impossible de charger les taux.' },
        en: { search: 'Search a country…', list: 'Available countries', checking: 'Checking available countries…', none: 'No country found.', pick: 'Pick a country from the list to see its live rates.', live: 'Live', updated: 'Updated', ago: '', s: 's ago', m: 'min ago', h: 'h ago', now: 'just now', next: 'Next update in', refresh: 'Refresh', rates: 'Exchange rates', conv: 'Converter', amount: 'Amount', from: 'From', to: 'To', result: 'Result', rate: 'Rate', unavailable: 'Rates are not available right now. Please try again shortly.', noconf: 'The rates source is not configured on this page yet.', nopair: 'This conversion is not available for this country.', avail: 'countries available', local: 'National currency', per: 'per 1', err: 'Could not load the rates.' }
    };
    function lang() { return (window.I18N && window.I18N.lang) === 'en' ? 'en' : 'fr'; }
    function t(k) { return TXT[lang()][k]; }
    function cname(c) {
        if (lang() === 'en') { try { var n = new Intl.DisplayNames(['en'], { type: 'region' }).of(c.code); if (n) return n; } catch (e) {} }
        return c.name;
    }
    function flag(code) { return String.fromCodePoint.apply(null, code.toUpperCase().split('').map(function (ch) { return 127397 + ch.charCodeAt(0); })); }
    function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }

    var state = { avail: {}, data: null, sel: null, timer: null, tick: null, nextAt: 0, probing: true, filter: '', done: 0 };
    var CKEY = 'cp_rates_avail_v1';
    function urlFor(code) { return CFG.endpoint + (CFG.endpoint.indexOf('?') < 0 ? '?' : '&') + (CFG.param || 'country') + '=' + encodeURIComponent(code); }
    // Accepte { rates: { USD_CDF: n } } (format B2B) ou { rates: [ {from_currency,to_currency,rate,updated_at} ] } (format wallet).
    function normalize(j, code) {
        if (!j || j.success === false || !j.rates) return null;
        var map = {}, last = j.last_updated || null, loc = j.local_currency || '';
        if (Array.isArray(j.rates)) {
            j.rates.forEach(function (r) {
                var v = +r.rate; if (!r.from_currency || !r.to_currency || !isFinite(v) || v <= 0) return;
                map[r.from_currency + '_' + r.to_currency] = v;
                if (r.updated_at && (!last || new Date(r.updated_at) > new Date(last))) last = r.updated_at;
            });
        } else if (typeof j.rates === 'object') {
            Object.keys(j.rates).forEach(function (k) { var v = +j.rates[k]; if (/^[A-Z]{3}_[A-Z]{3}$/.test(k) && isFinite(v) && v > 0) map[k] = v; });
        }
        if (!Object.keys(map).length) return null;
        if (!loc) { var c = ALL.filter(function (x) { return x.code === code; })[0]; loc = c ? c.cur : ''; }
        return { country: j.country || code, local_currency: loc, last_updated: last, rates: map };
    }
    function load(code) {
        return fetch(urlFor(code), { method: 'GET', headers: { Accept: 'application/json' }, cache: 'no-store' })
            .then(function (r) { if (!r.ok) throw new Error('http'); return r.json(); })
            .then(function (j) { return normalize(j, code); });
    }

    // ---------- structure ----------
    root.innerHTML = '';
    var side = el('aside', 'rt-side'), main = el('section', 'rt-main');
    var search = el('input', 'rt-search'); search.type = 'search'; search.autocomplete = 'off'; search.setAttribute('aria-label', 'search');
    var count = el('div', 'rt-count'), listEl = el('div', 'rt-list'); listEl.setAttribute('role', 'listbox');
    side.appendChild(search); side.appendChild(count); side.appendChild(listEl);
    root.appendChild(side); root.appendChild(main);

    function renderList() {
        var q = state.filter.trim().toLowerCase();
        var items = ALL.filter(function (c) { return state.avail[c.code]; });
        if (q) items = items.filter(function (c) { return (cname(c) + ' ' + c.name + ' ' + c.code + ' ' + c.cur).toLowerCase().indexOf(q) >= 0; });
        listEl.innerHTML = '';
        items.sort(function (a, b) { return cname(a).localeCompare(cname(b), lang()); });
        items.forEach(function (c) {
            var b = el('button', 'rt-item' + (state.sel === c.code ? ' on' : ''));
            b.type = 'button'; b.setAttribute('role', 'option');
            b.appendChild(el('span', 'rt-flag', flag(c.code)));
            b.appendChild(el('span', 'rt-nm', cname(c)));
            b.appendChild(el('span', 'rt-cu', c.cur));
            b.addEventListener('click', function () { select(c.code, true); });
            listEl.appendChild(b);
        });
        if (!items.length && !state.probing) listEl.appendChild(el('div', 'rt-empty', t('none')));
        var n = Object.keys(state.avail).length;
        count.textContent = state.probing ? t('checking') + ' ' + state.done + '/' + ALL.length : n + ' ' + t('avail');
        search.placeholder = t('search');
    }

    // ---------- détail ----------
    function ago(iso) {
        var d = iso ? (Date.now() - new Date(iso).getTime()) / 1000 : NaN;
        if (!isFinite(d)) return '';
        d = Math.max(0, d);
        var L = lang();
        if (d < 10) return t('now');
        var v = d < 60 ? Math.round(d) + (L === 'fr' ? ' s' : 's') : d < 3600 ? Math.round(d / 60) + (L === 'fr' ? ' min' : 'min') : Math.round(d / 3600) + (L === 'fr' ? ' h' : 'h');
        return L === 'fr' ? 'il y a ' + v : v + ' ago';
    }
    function fmt(n) {
        if (!isFinite(n)) return '—';
        var a = Math.abs(n), md = a >= 100 ? 2 : a >= 1 ? 4 : a >= 0.01 ? 6 : 8;
        return new Intl.NumberFormat(lang() === 'fr' ? 'fr-FR' : 'en-US', { maximumFractionDigits: md }).format(n);
    }
    function pairRate(rates, a, b) {
        if (a === b) return 1;
        if (rates[a + '_' + b] != null) return +rates[a + '_' + b];
        if (rates[b + '_' + a]) return 1 / +rates[b + '_' + a];
        if (rates[a + '_USD'] != null && rates['USD_' + b] != null) return rates[a + '_USD'] * rates['USD_' + b];
        return null;
    }
    function currencies(d) {
        var s = {};
        Object.keys(d.rates).forEach(function (k) { k.split('_').forEach(function (x) { s[x] = 1; }); });
        var arr = Object.keys(s);
        var loc = d.local_currency;
        arr.sort(function (a, b) { return (a === loc ? -1 : b === loc ? 1 : a.localeCompare(b)); });
        return arr;
    }

    var conv = { amount: '100', from: '', to: '' };
    function renderMain() {
        main.innerHTML = '';
        if (!CFG.endpoint) { main.appendChild(el('div', 'rt-note', t('noconf'))); return; }
        var d = state.data, c = ALL.filter(function (x) { return x.code === state.sel; })[0];
        if (!d || !c) { main.appendChild(el('div', 'rt-note', state.probing && !state.sel ? t('checking') : t('pick'))); return; }
        var loc = d.local_currency || c.cur;

        var head = el('div', 'rt-head');
        head.appendChild(el('span', 'rt-bigflag', flag(c.code)));
        var ht = el('div', 'rt-ht'); ht.appendChild(el('h2', '', cname(c)));
        ht.appendChild(el('p', '', t('local') + ' : ' + loc));
        head.appendChild(ht);
        var lv = el('div', 'rt-live'); lv.appendChild(el('i', 'rt-dot')); lv.appendChild(el('span', '', t('live')));
        head.appendChild(lv);
        main.appendChild(head);

        var meta = el('div', 'rt-meta');
        var up = el('span', 'rt-up'); up.id = 'rt-up'; meta.appendChild(up);
        var nx = el('span', 'rt-nx'); nx.id = 'rt-nx'; meta.appendChild(nx);
        var rb = el('button', 'rt-refresh', t('refresh')); rb.type = 'button';
        rb.addEventListener('click', function () { refresh(); }); meta.appendChild(rb);
        main.appendChild(meta);

        main.appendChild(el('h3', 'rt-h3', t('rates')));
        var grid = el('div', 'rt-grid');
        var cs = currencies(d).filter(function (x) { return x !== loc; });
        var pairs = [];
        cs.forEach(function (x) { pairs.push([x, loc]); pairs.push([loc, x]); });
        pairs.forEach(function (p) {
            var r = pairRate(d.rates, p[0], p[1]); if (r == null || !isFinite(r)) return;
            var card = el('div', 'rt-card');
            card.appendChild(el('div', 'rt-pair', p[0] + ' → ' + p[1]));
            card.appendChild(el('div', 'rt-val', fmt(r)));
            card.appendChild(el('div', 'rt-sub', '1 ' + p[0] + ' = ' + fmt(r) + ' ' + p[1]));
            grid.appendChild(card);
        });
        main.appendChild(grid);

        // convertisseur
        var all = currencies(d);
        if (all.indexOf(conv.from) < 0) conv.from = cs.indexOf('USD') >= 0 ? 'USD' : all[0];
        if (all.indexOf(conv.to) < 0 || conv.to === conv.from) conv.to = loc !== conv.from ? loc : all.filter(function (x) { return x !== conv.from; })[0];
        main.appendChild(el('h3', 'rt-h3', t('conv')));
        var cv = el('div', 'rt-conv');
        function field(label, node) { var w = el('label', 'rt-f'); w.appendChild(el('span', '', label)); w.appendChild(node); return w; }
        var amt = el('input'); amt.type = 'text'; amt.inputMode = 'decimal'; amt.value = conv.amount;
        function sel(val) { var s = el('select'); all.forEach(function (x) { var o = el('option', '', x); o.value = x; if (x === val) o.selected = true; s.appendChild(o); }); return s; }
        var sf = sel(conv.from), st = sel(conv.to);
        var out = el('div', 'rt-out');
        function calc() {
            conv.amount = amt.value; conv.from = sf.value; conv.to = st.value;
            var n = parseFloat(String(amt.value).replace(/\s/g, '').replace(',', '.'));
            var r = pairRate(d.rates, sf.value, st.value);
            out.innerHTML = '';
            if (r == null) { out.appendChild(el('span', 'rt-bad', t('nopair'))); return; }
            out.appendChild(el('b', '', isFinite(n) ? fmt(n * r) + ' ' + st.value : '—'));
            out.appendChild(el('small', '', t('rate') + ' : 1 ' + sf.value + ' = ' + fmt(r) + ' ' + st.value));
        }
        [amt, sf, st].forEach(function (x) { x.addEventListener('input', calc); x.addEventListener('change', calc); });
        var sw = el('button', 'rt-swap', '⇄'); sw.type = 'button'; sw.setAttribute('aria-label', 'swap');
        sw.addEventListener('click', function () { var a = sf.value; sf.value = st.value; st.value = a; calc(); });
        cv.appendChild(field(t('amount'), amt)); cv.appendChild(field(t('from'), sf)); cv.appendChild(sw); cv.appendChild(field(t('to'), st));
        main.appendChild(cv); main.appendChild(out); calc();
        tickUI();
    }
    function tickUI() {
        var up = document.getElementById('rt-up'), nx = document.getElementById('rt-nx');
        if (!up || !state.data) return;
        up.textContent = t('updated') + ' ' + (state.data.last_updated ? ago(state.data.last_updated) : ago(new Date(state.fetchedAt).toISOString()));
        var s = Math.max(0, Math.round((state.nextAt - Date.now()) / 1000));
        nx.textContent = t('next') + ' ' + s + ' s';
    }

    function refresh() {
        if (!state.sel || !CFG.endpoint) return;
        var code = state.sel;
        load(code).then(function (j) {
            if (code !== state.sel) return;
            if (!j) { main.innerHTML = ''; main.appendChild(el('div', 'rt-note rt-bad', t('unavailable'))); state.data = null; }
            else { state.data = j; state.fetchedAt = Date.now(); renderMain(); }
        }).catch(function () {
            if (!state.data) { main.innerHTML = ''; main.appendChild(el('div', 'rt-note rt-bad', t('err'))); }
        });
        state.nextAt = Date.now() + (CFG.refreshMs || 30000);
    }
    function select(code, push) {
        state.sel = code; state.data = null;
        if (push) { try { history.replaceState(null, '', '?country=' + code); } catch (e) {} }
        renderList(); main.innerHTML = ''; main.appendChild(el('div', 'rt-note', '…'));
        refresh();
        clearInterval(state.timer); clearInterval(state.tick);
        state.timer = setInterval(function () { if (!document.hidden) refresh(); }, CFG.refreshMs || 30000);
        state.tick = setInterval(tickUI, 1000);
        if (window.innerWidth < 860 && push) { var r = main.getBoundingClientRect(); window.scrollTo({ top: window.scrollY + r.top - 80, behavior: 'smooth' }); }
    }

    // ---------- disponibilité : seuls les pays avec des taux sont listés ----------
    function probe() {
        var cache = {}; try { cache = JSON.parse(sessionStorage.getItem(CKEY) || '{}'); } catch (e) {}
        var fresh = cache.t && Date.now() - cache.t < (CFG.cacheMs || 300000) && cache.e === CFG.endpoint;
        if (fresh) { cache.a.forEach(function (c) { state.avail[c] = 1; }); state.probing = false; state.done = ALL.length; return Promise.resolve(); }
        var queue = ALL.slice(), run = 0;
        return new Promise(function (resolve) {
            function next() {
                if (!queue.length) { if (run === 0) { state.probing = false; renderList(); try { sessionStorage.setItem(CKEY, JSON.stringify({ t: Date.now(), e: CFG.endpoint, a: Object.keys(state.avail) })); } catch (e) {} resolve(); } return; }
                var c = queue.shift(); run++;
                load(c.code).then(function (j) { if (j) state.avail[c.code] = 1; }).catch(function () {}).then(function () {
                    run--; state.done++; if (state.done % 5 === 0 || !queue.length) renderList(); next();
                });
            }
            for (var i = 0; i < (CFG.probeConcurrency || 6); i++) next();
        });
    }

    search.addEventListener('input', function () { state.filter = search.value; renderList(); });
    document.addEventListener('langchange', function () { renderList(); if (state.sel && state.data) renderMain(); else renderMain(); });

    var want = (new URLSearchParams(location.search).get('country') || '').toUpperCase();
    renderList(); renderMain();
    if (!CFG.endpoint) { state.probing = false; renderList(); return; }
    if (/^[A-Z]{2}$/.test(want)) { state.avail[want] = state.avail[want] || 0; }
    probe().then(function () {
        if (/^[A-Z]{2}$/.test(want) && state.avail[want]) select(want, false);
        else if (!state.sel) { renderMain(); }
    });
    if (/^[A-Z]{2}$/.test(want)) {   // ouverture rapide du pays demandé sans attendre la vérification complète
        load(want).then(function (j) { if (j) { state.avail[want] = 1; if (!state.sel) select(want, false); } }).catch(function () {});
    }
})();
