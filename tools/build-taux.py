#!/usr/bin/env python3
"""Génère la page interactive taux-de-change.html, l'article taux-de-change-cashpay.html,
leurs images de partage, et met à jour rss.xml / sitemap.xml. Usage : python3 tools/build-taux.py"""
import importlib.util, json, os, re, html as H
spec = importlib.util.spec_from_file_location('bp', 'tools/build-pays.py'); bp = importlib.util.module_from_spec(spec); spec.loader.exec_module(bp)
U, DATE, RFC, E = bp.U, bp.DATE, bp.RFC, bp.E
IMG = 'public/images/articles/taux-de-change-partage.jpg'
COVER = 'public/images/articles/taux-de-change-couverture.jpg'
DOC = 'https://developer.cashpay-all.com/dev/api/exchange'

def render():
    from playwright.sync_api import sync_playwright
    from PIL import Image
    pairs = [('USD', 'CDF'), ('EUR', 'XOF'), ('USD', 'XAF'), ('GBP', 'USD'), ('EUR', 'MGA'), ('USD', 'NGN')]
    cards = ''.join(f'<div class="c"><div class="p">{a} <i>→</i> {b}</div><svg viewBox="0 0 120 34"><polyline fill="none" stroke="#C79BF5" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" points="{pts}"/></svg></div>' for (a, b), pts in zip(pairs, ['2,26 22,20 40,24 60,12 80,16 100,7 118,10', '2,12 22,16 42,10 62,18 82,14 102,22 118,17', '2,22 24,14 44,18 64,8 84,13 104,9 118,6', '2,8 22,12 42,9 62,20 82,24 102,18 118,26', '2,24 22,26 42,18 62,20 82,11 102,14 118,8', '2,16 22,8 42,13 62,10 82,20 102,15 118,22']))
    css = '''*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;font-family:Inter,"Helvetica Neue",Arial,sans-serif;background:linear-gradient(135deg,#1c0735,#4a1285 60%,#6a22c0);color:#fff;position:relative;overflow:hidden}
.b{position:absolute;border-radius:50%;filter:blur(70px)}.logo{position:absolute;left:60px;top:46px;font-weight:800;font-size:26px}
.tag{position:absolute;left:60px;top:116px;background:rgba(255,255,255,.14);padding:8px 18px;border-radius:999px;font-size:19px;font-weight:700;display:flex;gap:10px;align-items:center}
.live{width:11px;height:11px;border-radius:50%;background:#4ade80;box-shadow:0 0 0 6px rgba(74,222,128,.25)}
h1{position:absolute;left:60px;top:176px;width:520px;font-size:58px;line-height:1.08;font-weight:800;letter-spacing:-1px}
p{position:absolute;left:60px;top:430px;width:500px;font-size:24px;line-height:1.4;color:#e6d6ff}
.panel{position:absolute;right:56px;top:70px;width:520px;height:490px;border-radius:30px;background:rgba(255,255,255,.1);border:1.5px solid rgba(255,255,255,.28);padding:26px;backdrop-filter:blur(6px)}
.ph{display:flex;justify-content:space-between;align-items:center;font-weight:800;font-size:22px;margin-bottom:18px}.ph span{font-size:15px;background:#16a34a;padding:6px 14px;border-radius:999px}
.g{display:grid;grid-template-columns:1fr 1fr;gap:14px}.c{background:rgba(20,6,40,.55);border-radius:18px;padding:16px 16px 10px}.p{font-weight:800;font-size:22px}.p i{color:#C79BF5;font-style:normal}.c svg{width:100%;height:50px;margin-top:8px}
.sel{margin-top:16px;border-radius:16px;background:#fff;color:#2a0d4a;padding:14px 18px;font-weight:800;font-size:19px;display:flex;justify-content:space-between}
.pill{position:absolute;left:60px;bottom:44px;background:#fff;color:#4a1285;font-weight:800;font-size:22px;padding:12px 26px;border-radius:999px}'''
    def page(h1, sub, tag, pill):
        return f'<html><head><meta charset="utf-8"><style>{css}</style></head><body><div class="b" style="width:420px;height:420px;background:#9B4DEB;left:-80px;top:-100px;opacity:.5"></div><div class="b" style="width:380px;height:380px;background:#7A22D4;right:200px;bottom:-160px;opacity:.5"></div><div class="logo">CashPay <span style="color:#C79BF5">All</span></div><div class="tag"><i class="live"></i>{tag}</div><h1>{h1}</h1><p>{sub}</p><div class="pill">{pill}</div><div class="panel"><div class="ph">Taux de change<span>EN DIRECT</span></div><div class="g">{cards}</div><div class="sel"><span>Choisir un pays</span><span>▾</span></div></div></body></html>'
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(viewport={'width': 1200, 'height': 630})
        for out, h1, sub, tag, pill in [(IMG, 'Les taux de change CashPay, en temps réel', 'Choisissez un pays et consultez les taux en direct, gratuitement.', 'Interface publique · gratuite', 'cashpay-all.com'),
                                       (COVER, 'Taux de change en temps réel', 'Pour chaque transfert, sachez avant d’envoyer.', 'Avant chaque transaction', 'Choisir un pays')]:
            pg.set_content(page(h1, sub, tag, pill)); pg.wait_for_timeout(300)
            pg.screenshot(path='/tmp/_t.png'); Image.open('/tmp/_t.png').convert('RGB').save(out, quality=90)
        br.close()

SAMPLES = {
 'cURL': open('public/downloads/exemples-taux/rates.sh', encoding='utf-8').read(),
 'JavaScript': open('public/downloads/exemples-taux/rates.js', encoding='utf-8').read(),
 'Python': open('public/downloads/exemples-taux/rates.py', encoding='utf-8').read(),
 'PHP': open('public/downloads/exemples-taux/rates.php', encoding='utf-8').read(),
}
def code_block():
    out = '<div class="rt-code">'
    for i, (k, v) in enumerate(SAMPLES.items()):
        out += f'<details{" open" if i == 0 else ""}><summary>{k}</summary><pre><code>{H.escape(v)}</code></pre></details>'
    return out + '</div>'

POP = [('CD', 'RD Congo'), ('CI', 'Côte d’Ivoire'), ('CM', 'Cameroun'), ('SN', 'Sénégal'), ('FR', 'France'), ('US', 'États-Unis'), ('MG', 'Madagascar'), ('NG', 'Nigeria')]
def flag(c): return ''.join(chr(127397 + ord(x)) for x in c)

def tool_page():
    T = 'Taux de change en temps réel : choisissez un pays'
    Dsc = 'Consultez gratuitement les taux de change CashPay en temps réel, pays par pays, avec un convertisseur et le code source pour intégrer l’API.'
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": "Taux de change CashPay en temps réel", "url": f"{U}/taux-de-change.html", "applicationCategory": "FinanceApplication", "operatingSystem": "Web", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "publisher": {"@type": "Organization", "name": "CashPay All"}},
          bp.crumbs(('Accueil', f'{U}/index.html'), ('Taux de change', None))]
    h = bp.head(T, Dsc, 'taux-de-change.html', IMG, 'Taux de change CashPay en temps réel', ld).replace('content="article"', 'content="website"').replace('<meta property="article:section" content="Réseau mondial">', '').replace('<meta property="article:published_time" content="%sT12:00:00+01:00">' % DATE, '')
    h = h.replace('</head>', '    <link rel="stylesheet" href="css/taux.css?v=20261218-taux">\n</head>')
    body = f'''<body data-page="article" class="salary-page article-page">
    <header id="site-header"></header>
    <main>
        <section class="page-hero">
            <div class="container">
                <div class="breadcrumb"><a href="index.html" data-i18n="nav.home">Accueil</a> / <span>Taux de change</span></div>
                <h1>Taux de change en temps réel</h1>
                <p>Choisissez un pays pour voir ses taux en direct et tester un montant. Gratuit, sans inscription.</p>
            </div>
        </section>
        <div class="rt-wrap">
            <div id="rates-app" aria-live="polite"></div>
            <noscript><p>Activez JavaScript pour afficher les taux en direct.</p></noscript>
            <section class="rt-dev" id="utiliser" data-article-body>
                <h2>Utiliser les taux dans votre application</h2>
                <p>Les taux CashPay sont proposés gratuitement : vous pouvez les intégrer dans votre site, votre application ou votre tableau de bord. La route est en lecture seule : elle ne reçoit aucune donnée, elle renvoie seulement les taux du pays demandé.</p>
                <p>Pour convertir, multipliez le montant par le taux de la paire : <code>100 × rates.EUR_CDF</code> donne 100 EUR en CDF. Voici un code source de référence, à télécharger et à adapter.</p>
                <div class="rt-links">
                    <a class="btn btn-primary" href="{DOC}" target="_blank" rel="noopener"><i class="fa-solid fa-book" aria-hidden="true"></i> <span>Documentation de l’API</span></a>
                    <a class="btn btn-outline" href="https://developer.cashpay-all.com" target="_blank" rel="noopener"><i class="fa-solid fa-code" aria-hidden="true"></i> <span>Portail développeurs</span></a>
                    <a class="btn btn-outline" href="public/downloads/exemples-taux/LISEZMOI.txt" download><i class="fa-solid fa-download" aria-hidden="true"></i> <span>Exemples (LISEZMOI)</span></a>
                </div>
                {code_block()}
                <p style="margin-top:12px">Fichiers à télécharger : <a href="public/downloads/exemples-taux/rates.sh" download>rates.sh</a> · <a href="public/downloads/exemples-taux/rates.js" download>rates.js</a> · <a href="public/downloads/exemples-taux/rates.py" download>rates.py</a> · <a href="public/downloads/exemples-taux/rates.php" download>rates.php</a></p>
                <p>Pour comprendre comment lire un taux avant un transfert, lisez notre article : <a href="taux-de-change-cashpay.html">Taux de change CashPay en temps réel</a>.</p>
            </section>
        </div>
    </main>
    <footer id="site-footer"></footer>
    <script src="js/i18n.js?v=20261118220206"></script>
    <script src="js/layout.js?v=20261119-newsletter-feedback-v1"></script>
    <script src="js/main.js?v=20261118220206"></script>
    <script src="js/rates-config.js?v=20261218-taux"></script>
    <script src="js/rates-countries.js?v=20261218-taux"></script>
    <script src="js/rates.js?v=20261218-taux"></script>
    <script src="js/share.js?v=20261216-share"></script>
</body>
</html>
'''
    open('taux-de-change.html', 'w', encoding='utf-8').write(h + '\n' + body)

def article_page():
    T = 'Taux de change CashPay en temps réel : consultez-les pays par pays avant chaque transaction'
    Dsc = 'Comment lire un taux de change avant un transfert, choisir son pays et consulter gratuitement les taux CashPay en temps réel, avec le code pour les intégrer.'
    faq = [('Les taux CashPay en temps réel sont-ils gratuits ?', 'Oui. L’interface publique et la route de taux en lecture seule sont proposées gratuitement.'),
           ('Faut-il un compte pour voir les taux ?', 'Non. Choisissez un pays sur la page des taux : aucune inscription n’est nécessaire pour les consulter.'),
           ('Pourquoi mon pays n’apparaît-il pas dans la liste ?', 'Seuls les pays pour lesquels CashPay a des taux enregistrés sont affichés. La liste s’allonge quand de nouveaux taux sont ajoutés.'),
           ('Comment convertir un montant avec un taux ?', 'Multipliez le montant par le taux de la paire. Par exemple, 100 EUR en CDF : 100 × le taux EUR_CDF.'),
           ('Puis-je utiliser ces taux dans mon application ?', 'Oui. Un code source de référence (cURL, JavaScript, Python, PHP) et la documentation développeur sont disponibles sur la page des taux.')]
    ld = [bp.art_ld(T, Dsc, 'taux-de-change-cashpay.html', IMG), bp.faq_ld(faq), bp.crumbs(('Accueil', f'{U}/index.html'), ('Articles', f'{U}/articles.html'), ('Taux de change', None))]
    h = bp.head(T, Dsc, 'taux-de-change-cashpay.html', IMG, 'Les taux de change CashPay en temps réel', ld).replace('content="Réseau mondial"', 'content="Taux de change"')
    pop = '<div class="rt-pop">' + ''.join(f'<a href="taux-de-change.html?country={c}"><span style="font-size:22px">{flag(c)}</span> {n}</a>' for c, n in POP) + '</div>'
    faqh = ''.join(f'<h3>{E(q)}</h3><p>{E(a)}</p>' for q, a in faq)
    lead = 'Avant d’envoyer ou de recevoir de l’argent, le taux de change décide de ce que votre destinataire recevra vraiment. CashPay vous le montre en temps réel, pays par pays.'
    body = f'''                <p>Quand on envoie de l’argent à l’étranger, la vraie question n’est pas seulement « combien j’envoie ? », mais « combien ma famille ou mon fournisseur va-t-il recevoir ? ». La réponse dépend du <strong>taux de change</strong> entre les deux devises, un chiffre qui bouge tout au long de la journée.</p>
                <h2>Voir le taux avant de payer</h2>
                <p>CashPay met à votre disposition une page publique où vous choisissez un pays et consultez ses taux en direct : la devise nationale face au dollar, à l’euro et aux autres devises disponibles. Un convertisseur intégré vous permet de tester un montant tout de suite.</p>
                <ul class="a-list">
                    <li><span><strong>Gratuit</strong> et sans inscription : ouvrez la page, choisissez un pays.</span></li>
                    <li><span><strong>En direct</strong> : les taux se rafraîchissent automatiquement, avec l’heure de la dernière mise à jour.</span></li>
                    <li><span><strong>Filtré par pays</strong> : seuls les pays qui ont des taux enregistrés apparaissent dans la liste.</span></li>
                    <li><span><strong>Convertisseur</strong> : tapez un montant, choisissez les devises, lisez le résultat.</span></li>
                </ul>
                <div class="a-actions"><a class="btn btn-primary" href="taux-de-change.html"><i class="fa-solid fa-chart-line" aria-hidden="true"></i> <span>Ouvrir les taux en temps réel</span></a></div>
                <h2>Accès rapide par pays</h2>
                <p>Cliquez sur un pays pour ouvrir directement ses taux :</p>
                {pop}
                <h2>Comment lire un taux</h2>
                <p>Un taux s’écrit sous la forme <strong>A → B</strong> : combien d’unités de B vous obtenez pour 1 unité de A. Si le taux USD → CDF vaut 2 800, alors 10 USD donnent 28 000 CDF. Pour le sens inverse, on utilise la paire CDF → USD. Regardez toujours la paire dans le bon sens avant de comparer.</p>
                <div class="a-call"><i class="fa-solid fa-lightbulb" aria-hidden="true"></i><p>Le taux affiché sert d’information. Le montant exact d’une transaction est confirmé dans l’application au moment de l’envoi.</p></div>
                <h2>Pour les développeurs : l’API des taux</h2>
                <p>Les taux sont aussi disponibles pour vos propres outils, gratuitement. Un code source de référence en cURL, JavaScript, Python et PHP est fourni, avec les liens vers la documentation du portail développeurs.</p>
                <div class="a-actions"><a class="btn btn-primary" href="taux-de-change.html#utiliser"><i class="fa-solid fa-code" aria-hidden="true"></i> <span>Code source de référence</span></a><a class="btn btn-outline" href="{DOC}" target="_blank" rel="noopener"><i class="fa-solid fa-book" aria-hidden="true"></i> <span>Documentation de l’API</span></a></div>
                <h2>Questions fréquentes</h2>
                {faqh}
{bp.panel()}'''
    page = h + '\n' + bp.shell(T, '<span>Taux de change</span>', lead, body, COVER, 'Taux de change CashPay en temps réel')
    open('taux-de-change-cashpay.html', 'w', encoding='utf-8').write(page)

def feeds():
    T = 'Taux de change CashPay en temps réel : consultez-les pays par pays avant chaque transaction'
    Dsc = 'Comment lire un taux de change avant un transfert, choisir son pays et consulter gratuitement les taux CashPay en temps réel.'
    url = f'{U}/taux-de-change-cashpay.html'
    item = f'''    <item>
      <title>{E(T)}</title>
      <link>{url}</link>
      <guid isPermaLink="true">{url}</guid>
      <pubDate>{RFC}</pubDate>
      <category>Taux de change</category>
      <description>{E(Dsc)}</description>
      <enclosure url="{U}/{IMG}" length="{os.path.getsize(IMG)}" type="image/jpeg"/>
      <media:content url="{U}/{IMG}" medium="image" type="image/jpeg" width="1200" height="630"/>
    </item>
'''
    s = open('rss.xml', encoding='utf-8').read()
    s = re.sub(r'    <item>\n      <title>[^<]*</title>\n      <link>[^<]*taux-de-change-cashpay\.html</link>.*?</item>\n', '', s, flags=re.S)
    s = s.replace('    <item>', item + '    <item>', 1)
    open('rss.xml', 'w', encoding='utf-8').write(s)
    m = open('sitemap.xml', encoding='utf-8').read()
    for f, pr in (('taux-de-change.html', '0.8'), ('taux-de-change-cashpay.html', '0.7')):
        m = re.sub(r'  <url>\s*<loc>[^<]*/%s</loc>.*?</url>\n' % re.escape(f), '', m, flags=re.S)
        m = m.replace('</urlset>', f'  <url>\n    <loc>{U}/{f}</loc>\n    <lastmod>{DATE}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>{pr}</priority>\n  </url>\n</urlset>')
    open('sitemap.xml', 'w', encoding='utf-8').write(m)

if __name__ == '__main__':
    render(); tool_page(); article_page(); feeds(); print('ok')
