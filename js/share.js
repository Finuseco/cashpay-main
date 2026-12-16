/* Boutons de partage sur chaque article : WhatsApp, Facebook, Instagram, X, copie du lien.
   Instagram n'offre pas d'adresse de partage web : on utilise le partage du téléphone s'il existe,
   sinon on copie le lien et on ouvre Instagram. */
(function () {
    var EN = function () { return (window.I18N && window.I18N.lang === 'en') || document.documentElement.lang === 'en'; };
    var T = {
        fr: { title: 'Partager cet article', wa: 'WhatsApp', fb: 'Facebook', ig: 'Instagram', x: 'X (Twitter)', copy: 'Copier le lien', copied: 'Lien copié ! Collez-le dans votre publication ou message.', igcopied: 'Lien copié. Instagram s’ouvre : collez-le dans votre story ou votre message.' },
        en: { title: 'Share this article', wa: 'WhatsApp', fb: 'Facebook', ig: 'Instagram', x: 'X (Twitter)', copy: 'Copy link', copied: 'Link copied! Paste it in your post or message.', igcopied: 'Link copied. Instagram opens: paste it in your story or message.' }
    };
    function url() {
        var c = document.querySelector('link[rel="canonical"]');
        return (c && c.href) || (location.origin + location.pathname + location.search);
    }
    function title() { var h = document.querySelector('h1'); return (h && h.textContent.trim()) || document.title; }
    function toast(t, msg) {
        var el = t.querySelector('.share-toast'); el.textContent = msg; el.hidden = false;
        clearTimeout(el._t); el._t = setTimeout(function () { el.hidden = true; }, 4500);
    }
    function copy(text) {
        if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text);
        return new Promise(function (ok, ko) {
            var a = document.createElement('textarea'); a.value = text; a.style.position = 'fixed'; a.style.opacity = '0';
            document.body.appendChild(a); a.select();
            try { document.execCommand('copy') ? ok() : ko(); } catch (e) { ko(e); } a.remove();
        });
    }
    function build() {
        var l = T[EN() ? 'en' : 'fr'], u = url(), tt = title(), eu = encodeURIComponent(u), et = encodeURIComponent(tt);
        var box = document.createElement('div'); box.className = 'share-bar'; box.setAttribute('data-share-bar', '');
        box.innerHTML =
            '<h3 class="share-title"><i class="fa-solid fa-share-nodes" aria-hidden="true"></i> ' + l.title + '</h3>' +
            '<div class="share-btns">' +
            '<a class="sh sh-wa" target="_blank" rel="noopener noreferrer" href="https://wa.me/?text=' + encodeURIComponent(tt + ' ' + u) + '"><i class="fa-brands fa-whatsapp" aria-hidden="true"></i><span>' + l.wa + '</span></a>' +
            '<a class="sh sh-fb" target="_blank" rel="noopener noreferrer" href="https://www.facebook.com/sharer/sharer.php?u=' + eu + '"><i class="fa-brands fa-facebook-f" aria-hidden="true"></i><span>' + l.fb + '</span></a>' +
            '<button type="button" class="sh sh-ig" data-share="ig"><i class="fa-brands fa-instagram" aria-hidden="true"></i><span>' + l.ig + '</span></button>' +
            '<a class="sh sh-x" target="_blank" rel="noopener noreferrer" href="https://twitter.com/intent/tweet?text=' + et + '&url=' + eu + '"><i class="fa-brands fa-x-twitter" aria-hidden="true"></i><span>' + l.x + '</span></a>' +
            '<button type="button" class="sh sh-cp" data-share="copy"><i class="fa-solid fa-link" aria-hidden="true"></i><span>' + l.copy + '</span></button>' +
            '</div><p class="share-toast" role="status" aria-live="polite" hidden></p>';
        box.addEventListener('click', function (e) {
            var b = e.target.closest('[data-share]'); if (!b) return;
            var kind = b.getAttribute('data-share'), lang = T[EN() ? 'en' : 'fr'];
            if (kind === 'ig' && navigator.share && /Android|iPhone|iPad/i.test(navigator.userAgent)) {
                navigator.share({ title: tt, url: u }).catch(function () {}); return;
            }
            copy(u).then(function () {
                toast(box, kind === 'ig' ? lang.igcopied : lang.copied);
                if (kind === 'ig') window.open('https://www.instagram.com/', '_blank', 'noopener');
            }, function () { toast(box, u); });
        });
        return box;
    }
    function mount(host) {
        if (!host || host.querySelector('[data-share-bar]')) return;
        host.appendChild(build());
    }
    function init() {
        var s = document.querySelector('.article-page .a-body');
        if (s) return mount(s);
        var d = document.querySelector('[data-article-body]');
        if (!d) return;
        var tryMount = function () { if (d.children.length || d.textContent.trim()) { mount(d); return true; } return false; };
        if (tryMount()) return;
        new MutationObserver(function (m, o) { if (tryMount()) o.disconnect(); }).observe(d, { childList: true });
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
