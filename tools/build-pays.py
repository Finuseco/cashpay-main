#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Génère les articles pays d'Afrique, la page « CashPay en Afrique », l'article « Réseau mondial »,
leurs images de partage, js/africa-data.js, rss.xml et sitemap.xml.
Usage (depuis la racine du dépôt) :  python3 tools/build-pays.py
Pour ajouter/retirer un pays : modifier ACTIVE dans js/worldmap.js (et tools/pays_afrique.py), puis relancer."""
import json, re, os, sys, html as H
from xml.sax.saxutils import escape as E
sys.path.insert(0, os.path.dirname(__file__))
from pays_afrique import PAYS as PAYS_AF, EXISTANTS
from pays_autres import PAYS_EU, PAYS_AM, PAYS_AS, PAYS_OC, CONTINENTS
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
U = "https://cashpay-all.com"; DATE = "2026-12-17"; RFC = "Thu, 17 Dec 2026 12:00:00 +0100"
D = json.loads(open('js/worldmap-data.js', encoding='utf-8').read().split('=', 1)[1].rstrip().rstrip(';'))
src = open('js/worldmap.js', encoding='utf-8').read()
ACTIVE = {k: v.split() for k, v in re.findall(r"(\w\w): '([A-Z ]+)'", src[src.index('var ACTIVE'):src.index('var CONT')])}
BY = {'af': PAYS_AF, 'eu': PAYS_EU, 'am': PAYS_AM, 'as': PAYS_AS, 'oc': PAYS_OC}
PAYS = {}; CONT_OF = {}
for _k, _d in BY.items():
    assert set(ACTIVE[_k]) == set(_d), (_k, set(ACTIVE[_k]) ^ set(_d))
    for _c, _v in _d.items(): PAYS[_c] = _v; CONT_OF[_c] = _k
ORDER = ['af', 'eu', 'am', 'as', 'oc']
ALL_ACTIVE = {c for v in ACTIVE.values() for c in v}
XOF = "Bénin, Burkina Faso, Côte d’Ivoire, Guinée-Bissau, Mali, Niger, Sénégal et Togo"
XAF = "Cameroun, Centrafrique, Congo-Brazzaville, Gabon, Guinée équatoriale et Tchad"

def href(c): return EXISTANTS.get(c) or f"cashpay-{PAYS[c][0]}.html"
def title_of(c):
    s, short, prep = PAYS[c][:3]
    return f"CashPay {prep} : envoyer et recevoir de l’argent"
def cur_of(c): return D['cur'][c]

# ---------- images de partage ----------
def africa_svg(focus=None, cont='af'):
    out = []
    for c, p in D['paths'].items():
        cl = 'f' if c == focus else ('a' if c in ACTIVE[cont] else 'i')
        out.append(f'<path class="{cl}" data-c="{c}" d="{p}"/>')
    return ''.join(out)

CSS_IMG = '''*{box-sizing:border-box}body{margin:0;width:1200px;height:630px;overflow:hidden;position:relative;font-family:Inter,Roboto,Arial,sans-serif;color:#fff;background:linear-gradient(150deg,#12061f,#3a1068 60%,#59158D)}
.b{position:absolute;border-radius:50%;filter:blur(70px)}svg{position:absolute;right:30px;top:20px;width:600px;height:590px}
path{stroke:#12061f;stroke-width:.3}path.i{fill:rgba(255,255,255,.14)}path.a{fill:#6B2DBA}path.f{fill:#E4C9FF;stroke:#fff;stroke-width:.9;filter:drop-shadow(0 0 4px rgba(255,255,255,.9))}
.t{position:absolute;left:60px;top:150px;width:490px}.tag{display:inline-block;padding:6px 16px;border-radius:30px;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.3);font-size:18px;margin-bottom:18px}
.h{font-size:50px;font-weight:900;line-height:1.1}.s{font-size:22px;color:#e0d0f5;margin-top:18px;line-height:1.4}
.logo{position:absolute;left:60px;top:56px;font-weight:800;font-size:26px}'''
def render_images(items):
    items = list(items)
    from playwright.sync_api import sync_playwright
    from PIL import Image
    os.makedirs('public/images/articles/pays', exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(viewport={'width': 1200, 'height': 630})
        for (name, focus, h1, sub, tag, cont) in items:
            VB = CONTINENTS[cont]['vb']; vx, vy, vw, vh = [float(x) for x in VB.split()]
            labelname = D['fr'][focus] if focus else ''
            body = f'''<html><head><meta charset="utf-8"><style>{CSS_IMG}</style></head><body>
<div class="b" style="width:420px;height:420px;background:#9B4DEB;left:-80px;top:-100px;opacity:.5"></div>
<div class="b" style="width:380px;height:380px;background:#7A22D4;right:60px;bottom:-140px;opacity:.5"></div>
<div class="logo">CashPay <span style="color:#C79BF5">All</span></div>
<div class="t"><span class="tag">{tag}</span><div class="h">{h1}</div><div class="s">{sub}</div></div>
<svg id="m" viewBox="{VB}">{africa_svg(focus, cont)}<g id="L"></g></svg></body></html>'''
            pg.set_content(body); pg.wait_for_timeout(120)
            if focus:
                pg.evaluate("""([c,label,vx,vy,vw,vh,anc])=>{const s=document.getElementById('m'),L=document.getElementById('L');
const NS='http://www.w3.org/2000/svg';const p=s.querySelector('[data-c='+c+']');
let best=null,ar=-1;const probe=document.createElementNS(NS,'path');s.appendChild(probe);
p.getAttribute('d').split(/(?=M)/).forEach(sp=>{probe.setAttribute('d',sp);const b=probe.getBBox();if(b.width*b.height>ar){ar=b.width*b.height;best=b}});s.removeChild(probe);
let cx=best.x+best.width/2,cy=best.y+best.height/2;if(anc){cx=anc[0];cy=anc[1]}const left=cx<vx+vw/2,fs=vw*0.0292;
const t=document.createElementNS(NS,'text');t.textContent=label;t.setAttribute('font-size',fs);t.setAttribute('font-weight','800');t.setAttribute('fill','#1c0a33');L.appendChild(t);
const w=t.getBBox().width+fs*1.15;let lf=left,px=lf?vx+vw*0.02:vx+vw*0.98-w;if(cx>px-fs*1.5&&cx<px+w+fs*1.5){lf=!lf;px=lf?vx+vw*0.02:vx+vw*0.98-w}const py=Math.min(Math.max(anc?cy+fs*3.2:cy,vy+fs),vy+vh-fs);
t.setAttribute('x',px+fs*.58);t.setAttribute('y',py+fs*.37);
const r=document.createElementNS(NS,'rect');r.setAttribute('x',px);r.setAttribute('y',py-fs*.72);r.setAttribute('width',w);r.setAttribute('height',fs*1.48);r.setAttribute('rx',fs*.72);r.setAttribute('fill','#fff');L.insertBefore(r,t);
const ln=document.createElementNS(NS,'line');ln.setAttribute('x1',cx);ln.setAttribute('y1',cy);ln.setAttribute('x2',lf?px+w:px);ln.setAttribute('y2',py);ln.setAttribute('stroke','#fff');ln.setAttribute('stroke-width',fs*.13);L.insertBefore(ln,r);
const d=document.createElementNS(NS,'circle');d.setAttribute('cx',cx);d.setAttribute('cy',cy);d.setAttribute('r',fs*.26);d.setAttribute('fill','#fff');L.appendChild(d);const rg=document.createElementNS(NS,'circle');rg.setAttribute('cx',cx);rg.setAttribute('cy',cy);rg.setAttribute('r',fs*.85);rg.setAttribute('fill','none');rg.setAttribute('stroke','#fff');rg.setAttribute('stroke-width',fs*.12);L.appendChild(rg);}""", [focus, labelname, vx, vy, vw, vh, CONTINENTS[cont]['anchors'].get(focus)])
            pg.screenshot(path='/tmp/_pimg.png')
            Image.open('/tmp/_pimg.png').convert('RGB').save(f'public/images/articles/pays/{name}.jpg', quality=86, optimize=True)
        br.close()


def render_world(total, ncont, ncur):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    col = {'af': '#7A22D4', 'eu': '#B26BF0', 'am': '#5A25B5', 'as': '#9B4DEB', 'oc': '#D3A6FF'}
    where = {c: k for k, v in ACTIVE.items() for c in v}
    paths = "".join(f'<path d="{p}" fill="{col[where[c]] if c in where else "rgba(255,255,255,.14)"}"/>' for c, p in D['paths'].items())
    body = f'''<html><head><meta charset="utf-8"><style>*{{box-sizing:border-box}}body{{margin:0;width:1200px;height:630px;overflow:hidden;position:relative;font-family:Inter,Roboto,Arial,sans-serif;color:#fff;background:linear-gradient(150deg,#12061f,#3a1068 60%,#59158D)}}
svg{{position:absolute;left:100px;top:128px;width:1000px;height:auto}}path{{stroke:#12061f;stroke-width:.4}}.b{{position:absolute;border-radius:50%;filter:blur(80px);opacity:.5}}</style></head><body>
<div class="b" style="width:420px;height:420px;background:#9B4DEB;left:-100px;top:-120px"></div><div class="b" style="width:420px;height:420px;background:#7A22D4;right:-80px;bottom:-140px"></div>
<div style="position:absolute;left:60px;top:34px;font-weight:800;font-size:24px">CashPay <span style="color:#C79BF5">All</span></div>
<div style="position:absolute;left:60px;top:66px;font-size:42px;font-weight:900">Réseau mondial CashPay</div>
<div style="position:absolute;right:60px;top:40px;text-align:right;font-size:22px;color:#e0d0f5;line-height:1.5"><b style="color:#fff">{total} pays</b> · <b style="color:#fff">{ncont} continents</b><br><b style="color:#fff">{ncur} devises</b> nationales + USD + EUR</div>
<svg viewBox="0 0 900 440.7">{paths}</svg></body></html>'''
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(viewport={'width': 1200, 'height': 630}); pg.set_content(body); pg.wait_for_timeout(150)
        pg.screenshot(path='/tmp/_w.png'); br.close()
    Image.open('/tmp/_w.png').convert('RGB').save('public/images/articles/reseau-mondial-partage.jpg', quality=86, optimize=True)

# ---------- gabarit de page ----------
def head(T, Dsc, canon, img, alt, ld, css_extra=''):
    ldh = "\n".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>' for x in ld)
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{E(T)} — CashPay All</title>
    <meta name="description" content="{H.escape(Dsc, quote=True)}">
    <meta name="robots" content="index, follow, max-image-preview:large">
    <link rel="canonical" href="{U}/{canon}">
    <link rel="alternate" type="application/rss+xml" title="CashPay All : articles et actualités" href="{U}/rss.xml">
    <meta property="og:type" content="article">
    <meta property="og:site_name" content="CashPay All">
    <meta property="og:locale" content="fr_FR">
    <meta property="og:url" content="{U}/{canon}">
    <meta property="og:title" content="{H.escape(T, quote=True)}">
    <meta property="og:description" content="{H.escape(Dsc, quote=True)}">
    <meta property="og:image" content="{U}/{img}">
    <meta property="og:image:secure_url" content="{U}/{img}">
    <meta property="og:image:type" content="image/jpeg">
    <meta property="og:image:width" content="1200">
    <meta property="og:image:height" content="630">
    <meta property="og:image:alt" content="{H.escape(alt, quote=True)}">
    <meta property="article:published_time" content="{DATE}T12:00:00+01:00">
    <meta property="article:section" content="Réseau mondial">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{H.escape(T, quote=True)}">
    <meta name="twitter:description" content="{H.escape(Dsc, quote=True)}">
    <meta name="twitter:image" content="{U}/{img}">
    <link rel="icon" type="image/png" href="public/images/favicon.png">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
    <link rel="stylesheet" href="css/style.css?v=20261218-map">
    <link rel="stylesheet" href="css/salaire.css?v=20261118220206">
    <link rel="stylesheet" href="css/articles.css?v=20261218-map">
{ldh}
</head>'''
def shell(T, crumb, lead, body, img, alt, scripts=''):
    return f'''<body data-page="article" class="salary-page article-page">
    <header id="site-header"></header>
    <main>
        <section class="page-hero">
            <div class="container">
                <div class="breadcrumb"><a href="index.html" data-i18n="nav.home">Accueil</a> / <a href="articles.html">Articles</a> / {crumb}</div>
                <h1>{E(T)}</h1>
                <p>{lead}</p>
            </div>
        </section>
        <article class="a-wrap">
            <figure class="a-cover"><img src="{img}" alt="{H.escape(alt, quote=True)}" width="1200" height="630" style="max-width:860px;aspect-ratio:1200/630;object-fit:contain"></figure>
            <div class="a-body">
{body}
            </div>
        </article>
        <section class="cta-band">
            <div class="container">
                <h2>Une question sur CashPay ?</h2>
                <p>Écrivez-nous sur WhatsApp, nous vous répondons.</p>
                <a class="btn btn-ghost" href="https://wa.me/243853868021" target="_blank" rel="noopener"><i class="fa-brands fa-whatsapp" aria-hidden="true"></i> <span data-i18n="cta.wa">Écrire sur WhatsApp</span></a>
            </div>
        </section>
    </main>
    <footer id="site-footer"></footer>
    <script src="js/i18n.js?v=20261118220206"></script>
    <script src="js/layout.js?v=20261119-newsletter-feedback-v1"></script>
    <script src="js/main.js?v=20261118220206"></script>
{scripts}    <script src="js/share.js?v=20261216-share"></script>
</body>
</html>
'''
def crumbs(*items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, **({"item": u} if u else {})} for i, (n, u) in enumerate(items)]}
def faq_ld(faq): return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
def art_ld(T, Dsc, canon, img):
    return {"@context": "https://schema.org", "@type": "Article", "headline": T, "description": Dsc, "image": [f"{U}/{img}"], "datePublished": DATE, "dateModified": DATE, "inLanguage": "fr", "mainEntityOfPage": f"{U}/{canon}", "author": {"@type": "Organization", "name": "CashPay All"}, "publisher": {"@type": "Organization", "name": "CashPay All", "logo": {"@type": "ImageObject", "url": f"{U}/public/images/logo1.png"}}}
def ol(L): return "".join(f"<li><span><b>{a}.</b> {b}</span></li>" for a, b in L)
def panel():
    return '''<div class="dl-panel">
<h3><i class="fa-brands fa-android" aria-hidden="true"></i> Télécharger CashPay</h3>
<p>Android 7.0 ou supérieur · gratuit</p>
<div class="a-actions"><a class="btn btn-primary" href="public/downloads/WalletBest.apk" download><i class="fa-solid fa-download" aria-hidden="true"></i> <span>Télécharger l’APK Android</span></a><a class="btn btn-outline" href="telecharger-application-cashpay.html"><i class="fa-solid fa-circle-question" aria-hidden="true"></i> <span>Guide d’installation</span></a></div>
</div>
<div class="dl-panel">
<h3><i class="fa-solid fa-user-plus" aria-hidden="true"></i> Ouvrir votre compte</h3>
<p>Inscription directe sur l’application principale CashPay All.</p>
<div class="a-actions"><a class="btn btn-primary" href="https://app.cashpay-all.com/register" target="_blank" rel="noopener"><i class="fa-solid fa-user-plus" aria-hidden="true"></i> <span>Créer mon compte</span></a><a class="btn btn-outline" href="https://app.cashpay-all.com/auth/login" target="_blank" rel="noopener"><i class="fa-solid fa-right-to-bracket" aria-hidden="true"></i> <span>Se connecter</span></a></div>
</div>'''

# ---------- article pays ----------
def devs_of(cur):
    out = []
    for x in (cur, 'USD', 'EUR'):
        if x not in out: out.append(x)
    return out
CURNAME = {'USD': 'dollar américain', 'EUR': 'euro'}
def nav_continents(current):
    return '<div class="cont-nav">' + "".join(f'<a href="{CONTINENTS[k]["file"]}"{" class=on" if k == current else ""}>{CONTINENTS[k]["name"]}</a>' for k in ORDER) + '</div>'

def country_page(c):
    k = CONT_OF[c]; CF = CONTINENTS[k]
    slug, short, prep, cap, tel, region, curname = PAYS[c]
    cur = cur_of(c); T = title_of(c); canon = href(c); img = f"public/images/articles/pays/{slug}.jpg"
    devs = devs_of(cur); n3 = len(devs) == 3
    Dsc = f"CashPay {prep} : devise {curname}, code {cur}, avec le dollar (USD) et l’euro (EUR) sur un même compte. Comment envoyer, recevoir de l’argent et ouvrir votre compte."
    alt = f"Carte : {short}, pays où CashPay est disponible"
    zone = ""
    if cur == 'XOF': zone = f"<p>Le franc CFA (XOF) est partagé par huit pays de l’Union économique et monétaire ouest-africaine : {XOF}. Un compte en XOF fonctionne donc avec la même monnaie dans toute la zone.</p>"
    if cur == 'XAF': zone = f"<p>Le franc CFA (XAF) est partagé par six pays de la Communauté économique et monétaire de l’Afrique centrale : {XAF}. Un compte en XAF fonctionne donc avec la même monnaie dans toute la zone.</p>"
    if cur == 'EUR': zone = "<p>L’euro est partagé par plusieurs pays de la zone euro : un compte en euro fonctionne avec la même monnaie dans toute la zone.</p>"
    if n3:
        dev_txt = f"Chaque compte CashPay dispose de trois devises : deux devises internationales, le dollar américain (USD) et l’euro (EUR), et la devise nationale du pays, ici le {curname}, code {cur}. Vous gardez votre argent dans la monnaie qui vous convient et vous changez de devise depuis l’application."
        d_short = f"devises du compte {cur} · USD · EUR"
        envoi = f"Envoyez en {cur}, en dollar (USD) ou en euro (EUR). Pour un envoi international, CashPay convertit au taux du marché."
        fq_dev = f"Votre compte peut détenir la devise nationale (le {curname}, code {cur}), le dollar américain (USD) et l’euro (EUR)."
        fiche_dev = " · ".join(devs)
    else:
        autre = 'USD' if cur == 'EUR' else 'EUR'
        dev_txt = f"Ici, la devise nationale ({curname}, code {cur}) est déjà l’une des deux devises internationales de CashPay. Chaque compte dispose donc de deux devises : le dollar américain (USD) et l’euro (EUR). Vous gardez votre argent dans la monnaie qui vous convient et vous changez de devise depuis l’application."
        d_short = "devises du compte USD · EUR"
        envoi = f"Envoyez en {cur} ou en {CURNAME[autre]} ({autre}). Pour un envoi international, CashPay convertit au taux du marché."
        fq_dev = f"La devise nationale ({curname}, code {cur}) est l’une des deux devises internationales du compte : vous disposez du dollar américain (USD) et de l’euro (EUR)."
        fiche_dev = " · ".join(devs)
    steps = [("Ouvrir votre compte", f"Téléchargez CashPay et créez votre compte avec votre numéro de téléphone (indicatif +{tel})."),
             ("Choisir le bénéficiaire", "Saisissez son numéro de compte CP, son numéro de téléphone ou scannez son QR code."),
             ("Choisir la devise et le montant", envoi),
             ("Confirmer avec votre code PIN", "Vérifiez le nom du destinataire puis validez avec votre code PIN. Le bénéficiaire est notifié.")]
    recv = [("Partager votre numéro de compte CP", "Communiquez-le à l’expéditeur ou montrez votre QR code personnel."),
            ("Recevoir la notification", "Dès que le transfert arrive, l’application vous prévient et votre solde est mis à jour."),
            ("Utiliser votre argent", "Envoyez-le, payez avec, ou retirez-le selon les services disponibles.")]
    faq = [(f"Quelle devise utiliser {prep} avec CashPay ?", fq_dev),
           (f"Quel indicatif utiliser pour s’inscrire {prep} ?", f"L’indicatif téléphonique est +{tel}. Saisissez votre numéro puis choisissez où recevoir votre code OTP : SMS, WhatsApp ou e-mail."),
           (f"Puis-je envoyer de l’argent {prep} depuis un autre pays ?", f"Oui. L’envoi est converti au taux du marché en temps réel et le bénéficiaire reçoit dans la devise de son compte, en {cur}, en USD ou en EUR." if n3 else "Oui. L’envoi est converti au taux du marché en temps réel et le bénéficiaire reçoit dans la devise de son compte, en dollar (USD) ou en euro (EUR)."),
           ("Comment télécharger l’application ?", "Téléchargez le fichier APK depuis cashpay-all.com puis suivez le guide d’installation : l’installation prend environ cinq minutes.")]
    body = f"""<p>Envoyer de l’argent {prep}, en recevoir ou le garder dans la devise de votre choix : avec CashPay, un seul compte regroupe vos devises. Voici ce qu’il faut savoir sur CashPay {prep}, comment ouvrir votre compte et comment faire vos premiers transferts.</p>
<aside class="a-call"><i class="fa-solid fa-circle-info" aria-hidden="true"></i><p><b>En bref :</b> {d_short} — indicatif +{tel} — {region}.</p></aside>
<h2>CashPay {prep} en un coup d’œil</h2>
<table class="fiche"><tbody>
<tr><th>Pays</th><td>{D['fr'][c]}</td></tr><tr><th>Capitale</th><td>{cap}</td></tr><tr><th>Région</th><td>{region}</td></tr>
<tr><th>Indicatif téléphonique</th><td>+{tel}</td></tr><tr><th>Devise nationale</th><td>{curname[0].upper()+curname[1:]} · {cur}</td></tr>
<tr><th>Devises du compte CashPay</th><td>{fiche_dev}</td></tr></tbody></table>
<h2>Les devises de votre compte CashPay {prep}</h2>
<p>{dev_txt}</p>
{zone}
<h2>Comment envoyer de l’argent {prep}</h2>
<ol class="a-list">{ol(steps)}</ol>
<h2>Comment recevoir de l’argent {prep}</h2>
<ol class="a-list">{ol(recv)}</ol>
<h2>Ouvrir un compte CashPay {prep}</h2>
<p>L’inscription est gratuite et dure environ trois minutes : numéro de téléphone, code OTP à 6 chiffres reçu par SMS, WhatsApp ou e-mail, profil, puis code PIN personnel. Le détail de chaque étape est expliqué dans le <a href="telecharger-application-cashpay.html">guide pour télécharger CashPay et créer un compte</a>.</p>
<h2>Un réseau qui respecte les règles de chaque pays</h2>
<p>CashPay est un réseau indépendant qui suit la logique et les normes de chaque pays et respecte son économie. {short} fait partie des pays de la carte du réseau : découvrez <a href="reseau-mondial-cashpay.html">comment fonctionne le réseau CashPay</a> et retrouvez les autres pays sur la <a href="{CF['file']}">carte {('de l’Afrique' if k=='af' else 'de l’Europe' if k=='eu' else 'des Amériques' if k=='am' else 'de l’Asie' if k=='as' else 'de l’Océanie')}</a>.</p>
<h2>Questions fréquentes</h2>
{"".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faq)}
<h2>Télécharger CashPay et créer un compte</h2>
{panel()}"""
    ld = [art_ld(T, Dsc, canon, img), faq_ld(faq), crumbs(("Accueil", U + "/"), (f"CashPay {CF['prep']}", f"{U}/{CF['file']}"), (short, None))]
    page = head(T, Dsc, canon, img, alt, ld) + shell(T, f'<a href="{CF["file"]}">{CF["name"]}</a> / <span>{short}</span>', f"Votre devise, le dollar et l’euro sur un même compte : envoyez et recevez de l’argent {prep}.", body, img, alt)
    open(canon, 'w', encoding='utf-8').write(page)
    return T, Dsc, img

# ---------- page continent ----------
LIEUX = {'af': 'de l’Afrique', 'eu': 'de l’Europe', 'am': 'des Amériques', 'as': 'de l’Asie', 'oc': 'de l’Océanie'}
def continent_page(k, cards):
    CF = CONTINENTS[k]; name = CF['name']; canon = CF['file']; img = f"public/images/articles/pays/{CF['slug']}.jpg"
    T = f"CashPay {CF['prep']} : la carte des pays disponibles et les guides par pays"
    Dsc = f"Carte {LIEUX[k]} des pays où CashPay est disponible : choisissez un pays pour lire son guide (devise nationale, indicatif, envoi, réception, ouverture de compte)."
    alt = f"Carte {LIEUX[k]} : les pays où CashPay est disponible"
    faq = [(f"Dans quels pays {LIEUX[k].replace('de l’','d’').replace('des ','d’') if False else 'de ce continent'} CashPay est-il disponible ?", "Les pays disponibles sont colorés en violet sur la carte. Touchez un pays pour lire son guide."),
           ("Quelles devises sont disponibles ?", "Chaque compte dispose de la devise nationale du pays, du dollar américain (USD) et de l’euro (EUR). Quand la devise nationale est déjà le dollar ou l’euro, le compte compte deux devises."),
           ("Comment ouvrir un compte ?", "Téléchargez l’application puis créez votre compte avec votre numéro de téléphone : le guide d’installation détaille chaque étape.")]
    grid = "".join(f'<a class="pc" href="{h}"><span class="pc-t">{short}</span><span class="pc-d">{t}</span><span class="pc-c">{curs}</span></a>' for (h, short, t, curs) in cards)
    body = f"""<p>CashPay relie les pays {LIEUX[k]} entre eux et au reste du monde. Sur la carte ci-dessous, les pays où CashPay est disponible sont colorés en violet. Touchez un pays pour voir son nom, le titre de son article et ses devises, puis ouvrez son guide complet.</p>
{nav_continents(k)}
<div class="wm-map afr-map" id="africamap" data-continent="{k}"></div>
<p class="wm-hint afr-hint">Touchez un pays coloré pour ouvrir son article.</p>
<h2>Comment lire la carte</h2>
<ul class="a-list"><li><span><b>Violet :</b> pays où CashPay est disponible, avec un article dédié.</span></li><li><span><b>Gris :</b> pays hors réseau pour le moment.</span></li><li><span><b>Les devises :</b> au survol d’un pays, la carte affiche sa devise nationale, le dollar (USD) et l’euro (EUR).</span></li></ul>
<h2>Un réseau fidèle aux règles de chaque pays</h2>
<p>CashPay est un réseau indépendant, mais il suit la logique et les normes de chaque pays et respecte son économie. Pour comprendre le principe en détail, lisez l’article <a href="reseau-mondial-cashpay.html">Réseau mondial CashPay : comprendre la carte</a>.</p>
<h2>Les guides par pays</h2>
<div class="pc-grid">{grid}</div>
<h2>Les autres continents</h2>
{nav_continents(k)}
<h2>Questions fréquentes</h2>
{"".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faq)}
<h2>Télécharger CashPay et créer un compte</h2>
{panel()}"""
    ld = [art_ld(T, Dsc, canon, img), faq_ld(faq), crumbs(("Accueil", U + "/"), (f"CashPay {CF['prep']}", None))]
    page = head(T, Dsc, canon, img, alt, ld) + shell(T, f"<span>{name}</span>", "Choisissez un pays sur la carte pour lire son guide.", body, img, alt,
        '    <script src="js/worldmap-data.js?v=20261218-map"></script>\n    <script src="js/maps-data.js?v=20261218-map"></script>\n    <script src="js/continent-map.js?v=20261218-map"></script>\n')
    open(canon, 'w', encoding='utf-8').write(page)
    return T, Dsc, img

# ---------- article réseau mondial ----------
def network_page(total, ncont, ncur):
    T = f"Réseau mondial CashPay : {total} pays, {ncont} continents, {ncur} devises (comprendre la carte)"
    canon = "reseau-mondial-cashpay.html"; img = "public/images/articles/reseau-mondial-partage.jpg"
    Dsc = f"Comment lire la carte du réseau CashPay : un réseau indépendant dans {total} pays, fidèle aux normes de chaque pays, avec {ncur} devises nationales plus le dollar et l’euro."
    alt = "Carte du monde du réseau CashPay"
    faq = [("CashPay est-il disponible dans le monde entier ?", f"CashPay est disponible dans {total} pays répartis sur {ncont} continents, colorés sur la carte. Chaque pays est ouvert avec son cadre local."),
           (f"Pourquoi {ncur} devises et pas {total} ?", f"Le nombre de devises n’est pas celui des pays : certaines devises sont partagées par plusieurs pays (l’euro, le franc CFA), et d’autres pays ont chacun la leur. CashPay couvre {ncur} devises nationales, plus le dollar et l’euro."),
           ("Combien de devises par compte ?", "Trois : la devise nationale du pays, le dollar américain (USD) et l’euro (EUR). Quand la devise nationale est déjà le dollar ou l’euro, le compte en compte deux."),
           ("CashPay respecte-t-il les règles de chaque pays ?", "Oui. Le réseau est indépendant, mais il répond à la logique et aux normes de chaque pays et respecte son économie : il ne fonctionne jamais en dehors du cadre local.")]
    steps = [("Vous envoyez dans votre devise", "Depuis votre pays, vous choisissez le bénéficiaire, la devise et le montant."), ("CashPay convertit", "Le montant est converti au taux du marché, en temps réel."), ("Le bénéficiaire reçoit", "Il reçoit dans la devise de son pays, en dollar (USD) ou en euro (EUR).")]
    conts = "".join(f'<li><span><b><a href="{CONTINENTS[k]["file"]}">{CONTINENTS[k]["name"]}</a> :</b> carte et guide de chaque pays.</span></li>' for k in ORDER)
    body = f"""<p>CashPay est un réseau financier indépendant pensé pour que l’argent circule sans frontières. La carte ci-dessous montre les pays où le réseau est disponible. Voici comment la lire et ce que chaque élément signifie.</p>
<div class="wm-map" id="worldmap"></div>
<p class="wm-hint">Touchez ou survolez un pays pour voir ses devises.</p>
<h2>Ce que montre la carte</h2>
<ul class="a-list"><li><span><b>{total} pays colorés :</b> les pays où CashPay est disponible.</span></li><li><span><b>{ncont} continents :</b> Afrique, Europe, Amériques, Asie et Océanie, chacun avec sa teinte de violet.</span></li><li><span><b>Les pays en gris :</b> hors réseau pour le moment.</span></li><li><span><b>Les devises :</b> au survol d’un pays, la carte affiche sa devise nationale, le dollar (USD) et l’euro (EUR).</span></li></ul>
<h2>Un réseau indépendant</h2>
<p>CashPay n’est pas un simple service rattaché à un seul pays. C’est un réseau financier indépendant, construit pour relier les pays entre eux et faire circuler l’argent d’un pays à l’autre.</p>
<h2>Fidèle aux normes de chaque pays</h2>
<p>Indépendant ne veut pas dire en dehors des règles. Le réseau suit la logique et les normes de chaque pays et respecte son économie. CashPay ne fonctionne jamais en dehors du cadre local : dans chacun des {total} pays, il répond à l’autorisation locale correspondante, sur le plan international.</p>
<h2>{ncur} devises, pas {total}</h2>
<p>Il y a {total} pays sur la carte, mais pas {total} devises. Chaque pays a sa devise nationale, mais certaines sont partagées par plusieurs pays, comme l’euro ou le franc CFA, et d’autres pays ont chacun la leur. Au total, CashPay couvre <b>{ncur} devises nationales</b>. À cela s’ajoutent deux devises internationales, le dollar américain (USD) et l’euro (EUR), disponibles pour tous.</p>
<p>Chaque compte CashPay dispose ainsi de <b>trois devises</b> : la devise nationale du pays, le dollar et l’euro (deux devises seulement lorsque la devise nationale est déjà le dollar ou l’euro).</p>
<h2>Comment fonctionne un transfert international</h2>
<ol class="a-list">{ol(steps)}</ol>
<h2>Explorer pays par pays</h2>
<p>Chaque continent a sa carte et ses guides : devise nationale, indicatif, envoi, réception et ouverture de compte.</p>
<ul class="a-list">{conts}</ul>
<h2>Questions fréquentes</h2>
{"".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faq)}
<h2>Télécharger CashPay et créer un compte</h2>
{panel()}"""
    ld = [art_ld(T, Dsc, canon, img), faq_ld(faq), crumbs(("Accueil", U + "/"), ("Réseau mondial", None))]
    page = head(T, Dsc, canon, img, alt, ld) + shell(T, "<span>Réseau mondial</span>", "Pays, continents, devises : tout ce que la carte du réseau CashPay signifie.", body, img, alt,
        '    <script src="js/worldmap-data.js?v=20261218-map"></script>\n    <script src="js/worldmap.js?v=20261218-map"></script>\n')
    open(canon, 'w', encoding='utf-8').write(page)
    return T, Dsc, img

def main():
    total = sum(len(v) for v in ACTIVE.values()); ncont = len(ACTIVE)
    ncur = int(re.search(r'<b>(\d+)</b><span data-i18n="wm.s3"', open('index.html', encoding='utf-8').read()).group(1))
    items = []
    for k in ORDER:
        items += [(PAYS[c][0], c, f"CashPay {PAYS[c][2]}", "Devises : " + " · ".join(devs_of(cur_of(c))), f"Guide pays · {CONTINENTS[k]['name']}", k) for c in ACTIVE[k] if c not in EXISTANTS]
        items += [(CONTINENTS[k]['slug'], None, f"CashPay {CONTINENTS[k]['prep']}", "Les pays disponibles et leurs guides", f"Carte {LIEUX[k]}", k)]
    if '--no-images' not in sys.argv: render_images(items); render_world(total, ncont, ncur)
    feed, maps = [], {}
    for k in ORDER:
        cards = []; maps[k] = {'vb': CONTINENTS[k]['vb'], 'anchors': CONTINENTS[k]['anchors'], 'out': CONTINENTS[k]['out'], 'countries': {}}
        for c in ACTIVE[k]:
            if c in EXISTANTS:
                t = re.search(r'<title>(.*?)</title>', open(EXISTANTS[c], encoding='utf-8').read(), re.S).group(1).split(' — ')[0].strip()
                h = EXISTANTS[c]
            else:
                t, Dsc, img = country_page(c); h = href(c); feed.append((t, h, Dsc, img))
            cards.append((h, PAYS[c][1], t, " · ".join(devs_of(cur_of(c)))))
            maps[k]['countries'][c] = {'href': h, 'title': t, 'cur': " · ".join(devs_of(cur_of(c))), 'name': PAYS[c][1]}
        cards.sort(key=lambda x: x[1])
        T, Dsc, img = continent_page(k, cards); feed.insert(0, (T, CONTINENTS[k]['file'], Dsc, img))
    open('js/maps-data.js', 'w', encoding='utf-8').write("/* Généré par tools/build-pays.py */\nwindow.CASHPAY_MAPS=" + json.dumps(maps, ensure_ascii=False, separators=(',', ':')) + ";\n")
    net = network_page(total, ncont, ncur); feed.insert(0, (net[0], "reseau-mondial-cashpay.html", net[1], net[2]))
    r = open('rss.xml', encoding='utf-8').read()
    r = re.sub(r'  <item>\n   <title>[^<]*</title>\n   <link>[^<]*/(cashpay-[a-z0-9\-]+|reseau-mondial-cashpay)\.html</link>.*?</item>\n', lambda m: m.group(0) if m.group(1) in ('cashpay-cameroun', 'cashpay-cote-d-ivoire') else '', r, flags=re.S)
    items = ""
    for t, h, d, im in feed:
        items += f"""  <item>
   <title>{E(t)}</title>
   <link>{U}/{h}</link>
   <guid isPermaLink="true">{U}/{h}</guid>
   <pubDate>{RFC}</pubDate>
   <description>{E(d)}</description>
   <enclosure url="{U}/{im}" length="{os.path.getsize(im)}" type="image/jpeg"/>
   <media:content url="{U}/{im}" medium="image" type="image/jpeg"/>
   <media:thumbnail url="{U}/{im}"/>
  </item>
"""
    r = r.replace("  <item>", items + "  <item>", 1)
    r = re.sub(r'<lastBuildDate>.*?</lastBuildDate>', f'<lastBuildDate>{RFC}</lastBuildDate>', r)
    open('rss.xml', 'w', encoding='utf-8').write(r)
    sm = open('sitemap.xml', encoding='utf-8').read()
    sm = re.sub(r'  <url><loc>[^<]*/(cashpay-(?!cameroun|cote)[a-z0-9\-]+|reseau-mondial-cashpay)\.html</loc>.*?</url>\n', '', sm)
    add = "".join(f"  <url><loc>{U}/{h}</loc><lastmod>{DATE}</lastmod></url>\n" for _, h, _, _ in feed)
    sm = sm.replace("</urlset>", add + "</urlset>"); open('sitemap.xml', 'w', encoding='utf-8').write(sm)
    print('pages:', len(feed), 'ncur', ncur, 'total', total)
if __name__ == '__main__': main()
