#!/usr/bin/env python3
"""Génère les pages statiques du site axOlut (français à la racine, anglais dans /en/).

    python3 tools/build.py                 # adresse par défaut (axolut.net)
    SITE_URL=https://exemple.com python3 tools/build.py

Accueil : textes de content_home.json (repris de la maquette « immersif »).
Pages intérieures : content_more.py, content_services.py et content_pages.py.
Toutes les pages sont du HTML pur, lisible par Google sans JavaScript.
"""
import hashlib
import html
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content_main import CONTACT, FAFIO_WEB, ICON, SERVICES  # noqa: E402
from content_services import DETAILS  # noqa: E402
from content_pages import P  # noqa: E402
from content_more import M  # noqa: E402
from content_privacy import PRIVACY, UPDATED  # noqa: E402
from content_terms import TERMS, TERMS_UPDATED  # noqa: E402

EMAIL = CONTACT["email"]

ROOT = Path(__file__).resolve().parent.parent
SITE = os.environ.get("SITE_URL", "https://axolut.net").rstrip("/")
H = json.loads((Path(__file__).resolve().parent / "content_home.json").read_text(encoding="utf-8"))
PAGES = []  # (fr_path, en_path) pour le plan du site

SLUGS = [s[0] for s in SERVICES]
SVC_TAG = ["WEB", "MOBILE", "SOFTWARE", "AUTOMATION", "INTELLIGENCE", "CONNECT", "DOCUMENTS", "SECURITY"]
SVC_GLYPH = ["↗", "▯", "⌘", "⟳", "✳", "⌗", "▤", "◇"]


def ver(rel_asset):
    """Empreinte courte du fichier : chaque modification change l'adresse, le navigateur recharge."""
    with open(ROOT / "assets" / rel_asset, "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()[:8]


def e(s):
    """Échappe le texte et applique la typographie française : apostrophe courbe, espaces insécables."""
    s = str(s).replace("'", "’")
    for c in ":;?!":
        s = s.replace(" " + c, " " + c)
    return html.escape(s, quote=True)


def raw(s):
    """Texte contenant du balisage voulu (<br>, <em>) : seule l'apostrophe est retouchée."""
    return str(s).replace("'", "’")


def strip(s):
    return html.unescape(str(s).replace("<br>", " ").replace("<em>", "").replace("</em>", "")).replace("  ", " ")


# ---------------------------------------------------------------- adresses
def route(lang, key):
    fr = lang == "fr"
    base = "" if fr else "en/"
    if key == "home":
        return base
    if key == "services":
        return base + "services/"
    if key.startswith("svc:"):
        slug = key[4:]
        return base + "services/" + (slug if fr else DETAILS[slug]["en"]) + "/"
    if key == "fafio":
        return base + ("realisations/fafio/" if fr else "work/fafio/")
    if key == "approach":
        return base + ("approche/" if fr else "approach/")
    if key == "about":
        return base + ("a-propos/" if fr else "about/")
    if key == "contact":
        return base + "contact/"
    if key == "privacy":
        return base + ("confidentialite/" if fr else "privacy/")
    if key == "terms":
        return base + ("conditions/" if fr else "terms/")
    raise KeyError(key)


def href(cur, target):
    out = "../" * cur.count("/") + target
    return out or "./"


def other_lang(lang):
    return "en" if lang == "fr" else "fr"


NAV = [("services", "navServices"), ("fafio", "navWork"), ("approach", "navApproach"), ("about", "navStudio"), ("contact", "navReach")]


def ways(lang, cls="", only_links=False):
    """Boutons E-mail, WhatsApp, Appel : les coordonnées restent dans les liens, jamais affichées."""
    lbl = {"fr": ("E-mail", "WhatsApp", "Appel"), "en": ("Email", "WhatsApp", "Call")}[lang]
    aria = {"fr": ("Écrire un e-mail à axOlut", "Écrire à axOlut sur WhatsApp", "Appeler axOlut"),
            "en": ("Email axOlut", "Message axOlut on WhatsApp", "Call axOlut")}[lang]
    items = [(f"mailto:{CONTACT['email']}", "mail", lbl[0], aria[0], ""),
             (f"https://wa.me/{CONTACT['wa']}", "wa", lbl[1], aria[1], ' target="_blank" rel="noopener"'),
             (f"tel:{CONTACT['tel']}", "phone", lbl[2], aria[2], "")]
    if only_links:
        return "".join(f'<a href="{u}" aria-label="{a}"{x}>{t}</a>' for u, _, t, a, x in items)
    ic = lambda n: f'<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[n]}</svg>'
    return f'<div class="ways {cls}">' + "".join(f'<a class="way" href="{u}" aria-label="{a}"{x}>{ic(n)}<span>{t}</span></a>' for u, n, t, a, x in items) + "</div>"


# ---------------------------------------------------------------- gabarit commun
def page(lang, key, title, desc, body, lds=(), active=None):
    h, m = H[lang], M[lang]
    cur, other = route(lang, key), route(other_lang(lang), key)
    rel = "../" * cur.count("/")
    fr_path, en_path = (cur, other) if lang == "fr" else (other, cur)
    if lang == "fr":
        PAGES.append((fr_path, en_path))
    org = {
        "@context": "https://schema.org", "@type": "ProfessionalService", "@id": f"{SITE}/#org",
        "name": "axOlut", "url": f"{SITE}/", "logo": f"{SITE}/assets/img/icon-512.png", "image": f"{SITE}/assets/img/og.png",
        "description": m["desc"], "email": EMAIL, "telephone": CONTACT["tel"],
        "address": {"@type": "PostalAddress", "addressLocality": "Yaoundé", "addressCountry": "CM"},
        "areaServed": ["CM", "Africa", "Europe", "North America"], "knowsLanguage": ["fr", "en"],
    }
    ld = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (org, *lds))
    nav = "".join(f'<a href="{href(cur, route(lang, k))}"{" aria-current=\"page\"" if active == k else ""}>{e(h[lbl])}</a>' for k, lbl in NAV)
    if key != "home":  # onglet Accueil sur toutes les pages intérieures
        nav = f'<a href="{href(cur, route(lang, "home"))}">{e(m["home"])}</a>' + nav
    contact = href(cur, route(lang, "contact"))
    home = href(cur, route(lang, "home"))
    o = other_lang(lang)
    lang_lbl = "FR / EN" if lang == "fr" else "EN / FR"
    lang_aria = "English version" if lang == "fr" else "Version française"
    foot_links = "".join(f'<a href="{href(cur, route(lang, k))}">{e(h[lbl])}</a>' for k, lbl in NAV)
    foot_links += ways(lang, only_links=True)
    foot_links += f'<a href="{href(cur, route(lang, "privacy"))}">{e(PRIVACY[lang]["crumb"])}</a>'
    foot_links += f'<a href="{href(cur, route(lang, "terms"))}">{e(TERMS[lang]["crumb"])}</a>'
    return f"""<!DOCTYPE html>
<html lang="{lang}" data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>(function(){{var r=document.documentElement,t;try{{t=localStorage.getItem('axolut-theme')}}catch(e){{}}if(t!=='light'&&t!=='dark')t=matchMedia('(prefers-color-scheme: light)').matches?'light':'dark';r.dataset.theme=t;r.classList.add('js')}})()</script>
<meta name="theme-color" content="#101722">
<meta name="google-adsense-account" content="ca-pub-7124164223438835">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}/{cur}">
<link rel="alternate" hreflang="fr" href="{SITE}/{fr_path}">
<link rel="alternate" hreflang="en" href="{SITE}/{en_path}">
<link rel="alternate" hreflang="x-default" href="{SITE}/{fr_path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="axOlut">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}/{cur}">
<meta property="og:image" content="{SITE}/assets/img/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{'fr_FR' if lang == 'fr' else 'en_US'}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{rel}assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{rel}assets/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{rel}assets/img/apple-touch-icon.png">
<link rel="manifest" href="{rel}site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{rel}assets/css/site.css?v={ver('css/site.css')}">
{ld}
</head>
<body>
<a class="skip" href="#main">{e(m['skip'])}</a>
<div class="wrap topbar mono"><span>{e(h['topline'])}</span><span class="right"><span class="status">●</span> {e(h['availability'])} &nbsp; / &nbsp; 2026</span></div>
<header class="wrap" id="top">
<a class="brand" href="{home}" aria-label="axOlut, {e(m['home'])}">ax<span class="dot">O</span>lut<sup>®</sup></a>
<button class="menu" id="menuBtn" aria-label="{e(m['menu'])}" aria-expanded="false" aria-controls="nav">☰</button>
<nav class="nav" id="nav" aria-label="{'Navigation principale' if lang == 'fr' else 'Main navigation'}">
{nav}<a href="{contact}" class="nav-cta">{e(h['navContact'])}</a>
</nav>
<div class="nav-tools"><a class="tool" href="{href(cur, other)}" hreflang="{o}" lang="{o}" aria-label="{lang_aria}">{lang_lbl}</a><button class="tool" id="themeBtn" type="button">{e(h['themeLight'])}</button></div>
</header>
<main id="main">
{body}
</main>
<footer><div class="wrap"><div class="footer-top"><a class="brand" href="{home}">ax<span class="dot">O</span>lut<sup>®</sup></a><p class="footer-note">{e(h['footerNote'])}</p><a class="mono" href="#top">{e(h['footerTop'])}</a></div><nav class="footer-nav" aria-label="{e(m['footer_nav'])}">{foot_links}</nav><div class="footer-bottom mono"><span>© 2026 axOlut. {e(h['rights'])}</span><span>{e(h['footerMade'])}</span></div></div></footer>
<script src="{rel}assets/js/site.js?v={ver('js/site.js')}" defer></script>
</body>
</html>
"""


# ---------------------------------------------------------------- blocs communs
def orbital():
    return ('<div class="orbital" aria-hidden="true"><div class="orb-core"></div><span class="spark a"></span><span class="spark b"></span>'
            '<span class="orb-label mono">Ideas in motion / 01</span><span class="orb-label bottom mono">Built with intention</span></div>')


def svc_card(lang, cur, slug, tag="h3"):
    h = H[lang]
    i = SLUGS.index(slug)
    n = i + 1
    return (f'<a class="service reveal" data-s="{slug}" href="{href(cur, route(lang, "svc:" + slug))}">'
            f'<div class="num mono">{n:02d} — {SVC_TAG[i]}</div><div class="glyph" aria-hidden="true">{SVC_GLYPH[i]}</div>'
            f'<{tag}>{e(h[f"s{n}t"])}</{tag}><p>{e(h[f"s{n}p"])}</p><span class="arrow" aria-hidden="true">↗</span></a>')


def svc_grid(lang, cur, slugs=SLUGS, tag="h3"):
    return '<div class="service-grid">' + "".join(svc_card(lang, cur, s, tag) for s in slugs) + "</div>"


def steps(lang, deliverables=False):
    h, m = H[lang], M[lang]
    out = []
    for i in range(1, 6):
        extra = ""
        if deliverables:
            extra = "<ul>" + "".join(f"<li>{e(x)}</li>" for x in m["appr_deliv"][i - 1]) + "</ul>"
        out.append(f'<div class="step reveal"><div class="num mono">0{i} / 05</div><h3>{e(h[f"p{i}t"])}</h3><div class="body"><p>{e(h[f"p{i}p"])}</p>{extra}</div></div>')
    return '<div class="process-list">' + "".join(out) + "</div>"


def faq(lang):
    h = H[lang]
    items = "".join(f'<div class="faq-item"><button class="faq-q" type="button" aria-expanded="false"><span>{e(h[f"q{i}"])}</span><span aria-hidden="true">+</span></button><div class="faq-a">{e(h[f"a{i}"])}</div></div>'
                    for i in range(1, 6))
    return f"""<section class="faq"><div class="wrap faq-grid"><div class="reveal"><div class="kicker mono">{e(h['faqKicker'])}</div><h2>{raw(h['faqTitle'])}</h2></div><div class="reveal">{items}</div></div></section>"""


def faq_ld(lang):
    h = H[lang]
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": h[f"q{i}"], "acceptedAnswer": {"@type": "Answer", "text": h[f"a{i}"]}} for i in range(1, 6)]}


def principles(lang):
    h = H[lang]
    return '<div class="principles">' + "".join(f'<div class="principle"><strong>{e(h[f"pr{i}t"])}</strong><span>{e(h[f"pr{i}p"])}</span></div>' for i in range(1, 5)) + "</div>"


def band(lang, cur):
    m = M[lang]
    return f"""
<section class="contact band"><div class="wrap contact-grid"><div class="reveal"><div class="mono">{e(m['band_kicker'])}</div><h2>{raw(m['band_title'])}</h2><p class="contact-copy">{e(m['band_copy'])}</p></div>
<div class="reveal band-side"><div class="band-actions"><a class="btn ink" href="{href(cur, route(lang, 'contact'))}"><span>{e(m['band_cta'])}</span><span>↗</span></a></div>{ways(lang, "on-blue")}</div></section>"""


def crumbs(lang, cur, items):
    """Fil d'Ariane : [(nom, clé de route ou None)] ; le dernier élément est la page courante."""
    m = M[lang]
    full = [(m["home"], "home")] + items
    lis = []
    for i, (name, key) in enumerate(full):
        if i == len(full) - 1:
            lis.append(f'<li aria-current="page">{e(name)}</li>')
        elif key:
            lis.append(f'<li><a href="{href(cur, route(lang, key))}">{e(name)}</a></li>')
        else:
            lis.append(f"<li>{e(name)}</li>")
    nav = f'<nav aria-label="{"Fil d’Ariane" if lang == "fr" else "Breadcrumb"}"><ol class="crumbs mono">{"".join(lis)}</ol></nav>'
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": f"{SITE}/{route(lang, k) if k else cur}"} for i, (n, k) in enumerate(full)]}
    return nav, ld


def page_hero(crumb_nav, h1_html, copy, actions="", visual=None):
    vis = visual if visual is not None else orbital()
    return f"""<section class="page-hero">{vis}<div class="wrap hero-inner">{crumb_nav}<h1>{h1_html}</h1><p class="hero-copy">{e(copy)}</p>{actions}</div></section>"""


def btn(href_, label, secondary=False, external=False, arrow="↗"):
    ext = ' target="_blank" rel="noopener"' if external else ""
    return f'<a class="btn{" secondary" if secondary else ""}" href="{href_}"{ext}><span>{e(label)}</span><span>{arrow}</span></a>'


# ---------------------------------------------------------------- accueil
def home(lang):
    h, m = H[lang], M[lang]
    cur = route(lang, "home")
    site_ld = {"@context": "https://schema.org", "@type": "WebSite", "name": "axOlut", "url": f"{SITE}/", "inLanguage": ["fr", "en"], "publisher": {"@id": f"{SITE}/#org"}}
    marquee = "".join(f"<span>{x} <b>✳</b></span>" for x in ["Digital craft", "Web experiences", "Mobile products", "Intelligent systems", "Made in Cameroon"] * 2)
    stats = "".join(f'<div class="stat"><strong>{n}</strong><span>{e(h[k])}</span></div>' for n, k in (("18", "stat1"), ("03", "stat2"), ("02", "stat3")))
    body = f"""
<section class="hero">{orbital()}
<div class="wrap hero-inner"><div class="eyebrow mono">{e(h['heroEyebrow'])}</div>
<h1>{raw(h['heroTitle'])}</h1>
<div class="hero-bottom"><div><p class="hero-copy">{e(h['heroCopy'])}</p><div class="actions">{btn(href(cur, route(lang, 'contact')), h['heroCta'])}{btn('#work', h['heroSecondary'], secondary=True, arrow='↓')}</div></div><div class="hero-meta mono">YAOUNDÉ, CM — 03°52′N 11°31′E<br>WORKING EVERYWHERE<br>FR / EN</div></div></div></section>
<div class="marquee mono" aria-hidden="true"><div class="marquee-track">{marquee}</div></div>
<section class="services" id="services"><div class="wrap"><div class="section-head reveal"><div><div class="kicker mono">{e(h['servicesKicker'])}</div><h2>{raw(h['servicesTitle'])}</h2></div><p>{e(h['servicesIntro'])}</p></div>
{svc_grid(lang, cur)}</div></section>
<section class="work" id="work"><div class="wrap work-grid"><div class="work-copy reveal"><div class="kicker mono">{e(h['workKicker'])}</div><h2>{raw(h['workTitle'])}</h2><p>{e(h['workCopy'])}</p><div class="stats">{stats}</div>{btn(href(cur, route(lang, 'fafio')), h['workCta'])}</div>
<div class="visual-stage reveal" aria-hidden="true"><div class="stage-label one">FAFIO / DOCUMENT STUDIO</div><div class="phone"><div class="phone-brand">FAFIO.</div><div class="phone-caption">CREATE SOMETHING GREAT</div><div class="paper-card"><strong>Curriculum Vitae</strong><div class="skeleton short"></div><div class="skeleton"></div><div class="skeleton"></div><div style="height:1px;background:#e5ebf4;margin:17px 0"></div><strong style="font-size:8px;color:#2457a6">EXPERIENCE</strong><div class="skeleton"></div><div class="skeleton short"></div><span class="phone-chip">PDF · DOCX · PPTX</span></div><div class="phone-caption" style="margin-top:18px">Your ideas, beautifully structured.</div></div><div class="stage-label two">18 DOCUMENT TYPES ↗</div></div></div></section>
<section class="process" id="approach"><div class="wrap"><div class="section-head reveal"><div><div class="kicker mono">{e(h['processKicker'])}</div><h2>{raw(h['processTitle'])}</h2></div><p>{e(h['processIntro'])}</p></div>{steps(lang)}
<a class="more" href="{href(cur, route(lang, 'approach'))}">{e(m['svc_proc_more'])} <span aria-hidden="true">↗</span></a></div></section>
<section class="about" id="studio"><div class="wrap about-grid"><div class="reveal"><div class="kicker mono">{e(h['aboutKicker'])}</div><h2>{raw(h['aboutTitle'])}</h2></div><div class="about-text reveal"><p>{e(h['aboutP1'])}</p><p>{e(h['aboutP2'])}</p>{principles(lang)}</div></div></section>
{faq(lang)}
{contact_section(lang, cur, "h2")}"""
    return page(lang, "home", m["title"], m["desc"], body, (site_ld, faq_ld(lang)))


def contact_section(lang, cur, tag, crumb_nav=""):
    h, m = H[lang], M[lang]
    types = "".join(f"<option>{e(x)}</option>" for x in m["form_types"])
    whens = "".join(f"<option>{e(x)}</option>" for x in m["form_whens"])
    kicker = crumb_nav or f'<div class="mono">{e(h["contactKicker"])}</div>'
    title = raw(h["contactTitle"]).replace(' style="font-family:Georgia;font-weight:400"', "")
    back = '<a href="#top">' + e(h["backTop"]) + "</a>"
    return f"""<section class="contact" id="contact"><div class="wrap contact-grid"><div class="reveal">{kicker}<{tag}>{title}</{tag}><p class="contact-copy">{e(h['contactCopy'])}</p>{ways(lang, "on-blue")}<div class="contact-links">{back}</div><p class="mono" style="margin-top:30px">{'YAOUNDÉ, CAMEROUN' if lang == 'fr' else 'YAOUNDÉ, CAMEROON'} · FR / EN</p></div>
<form class="contact-form reveal" id="leadForm" data-mail="{EMAIL}"><div class="field"><label for="name">{e(h['formName'])}</label><input id="name" name="name" required autocomplete="name" placeholder="{e(m['form_ph_name'])}"></div><div class="form-row"><div class="field"><label for="type">{e(h['formType'])}</label><select id="type" name="type">{types}</select></div><div class="field"><label for="when">{e(h['formWhen'])}</label><select id="when" name="when">{whens}</select></div></div><div class="field"><label for="idea">{e(h['formIdea'])}</label><textarea id="idea" name="idea" required placeholder="{e(m['form_ph_idea'])}"></textarea></div><button type="submit"><span>{e(h['formSubmit'])}</span><span>↗</span></button><p style="font-size:9px;color:#64758d;line-height:1.6;margin:13px 0 0">{e(h['formNote'])}</p></form></div></section>"""


# ---------------------------------------------------------------- expertises
def services_index(lang):
    h, m = H[lang], M[lang]
    cur = route(lang, "services")
    nav, ld = crumbs(lang, cur, [(m["svc_kicker"], "services")])
    body = page_hero(nav, raw(m["svc_h1"]), h["servicesIntro"]) + f"""
<section class="services"><div class="wrap">{svc_grid(lang, cur, tag="h2")}</div></section>
<section class="process"><div class="wrap"><div class="section-head reveal"><div><div class="kicker mono">{e(h['processKicker'])}</div><h2>{raw(h['processTitle'])}</h2></div><p>{e(h['processIntro'])}</p></div>{steps(lang)}
<a class="more" href="{href(cur, route(lang, 'approach'))}">{e(m['svc_proc_more'])} <span aria-hidden="true">↗</span></a></div></section>""" + band(lang, cur)
    return page(lang, "services", m["svc_title"], m["svc_desc"], body, (ld,), active="services")


def service_page(lang, slug):
    h, m = H[lang], M[lang]
    d = DETAILS[slug]
    n = SLUGS.index(slug) + 1
    key = "svc:" + slug
    cur = route(lang, key)
    name = h[f"s{n}t"]
    nav, ld = crumbs(lang, cur, [(m["svc_kicker"], "services"), (name, key)])
    actions = '<div class="hero-actions">' + btn(href(cur, route(lang, "contact")), h["heroCta"]) + btn(href(cur, route(lang, "services")), m["svc_all"], secondary=True) + "</div>"
    visual = f'<div class="illus" data-s="{slug}" aria-hidden="true"></div>'
    items = d["items"]
    total = len(items)
    deliver = "".join(f'<div class="step reveal"><div class="num mono">{i + 1:02d} / {total:02d}</div><h3>{e(a[lang])}</h3><div class="body"><p>{e(b[lang])}</p></div></div>'
                      for i, (a, b) in enumerate(items))
    who = "".join(f"<li>{e(x)}</li>" for x in d["for"][lang])
    mini = ""
    if slug in ("applications-mobiles", "intelligence-artificielle", "documents-professionnels", "sites-web"):
        mini = f"""<a class="mini-case reveal" href="{href(cur, route(lang, 'fafio'))}" style="margin-top:46px"><img src="{'../' * cur.count('/')}assets/img/fafio-icon.webp" alt="" width="56" height="56" loading="lazy"><span><strong>{e(m['mini_t'])}</strong><span>{e(m['mini_p'])}</span></span><span class="go" aria-hidden="true">↗</span></a>"""
    i = SLUGS.index(slug)
    related = [SLUGS[(i + k) % len(SLUGS)] for k in (1, 2, 3, 4)]
    body = page_hero(nav, e(d["h1"][lang]), d["lead"][lang], actions, visual) + f"""
<section class="about"><div class="wrap text-grid"><div class="reveal"><div class="kicker mono">{e(m['svc_why'])}</div><h2>{e(name)}</h2></div><div class="reveal"><div class="prose"><p>{e(d['intro'][lang])}</p><h3>{e(m['svc_for'])}</h3></div><ul class="ticks">{who}</ul></div></div></section>
<section class="process"><div class="wrap"><div class="section-head reveal"><div><div class="kicker mono">{e(name)}</div><h2>{e(m['svc_deliver'])}</h2></div><p>{e(d['desc'][lang])}</p></div><div class="process-list">{deliver}</div>{mini}</div></section>
<section class="services plain"><div class="wrap"><div class="section-head reveal"><div><div class="kicker mono">{e(m['svc_related'])}</div><h2>{raw(h['servicesTitle'])}</h2></div><p>{e(h['servicesIntro'])}</p></div>{svc_grid(lang, cur, related)}</div></section>""" + band(lang, cur)
    svc_ld = {"@context": "https://schema.org", "@type": "Service", "name": d["h1"][lang], "description": d["desc"][lang],
              "provider": {"@id": f"{SITE}/#org"}, "areaServed": ["CM", "Africa", "Europe", "North America"], "url": f"{SITE}/{cur}"}
    return page(lang, key, d["title"][lang], d["desc"][lang], body, (svc_ld, ld), active="services")


# ---------------------------------------------------------------- FAFIO
def fafio_page(lang):
    h, m, p = H[lang], M[lang], P[lang]
    cur = route(lang, "fafio")
    rel = "../" * cur.count("/")
    nav, ld = crumbs(lang, cur, [(m["work_crumb"], None), ("FAFIO", "fafio")])
    actions = '<div class="hero-actions">' + btn(FAFIO_WEB, m["fafio_try"], external=True) + btn(href(cur, route(lang, "contact")), m["fafio_like"], secondary=True) + "</div>"
    stats = "".join(f"<div><strong>{e(a)}</strong><span>{e(b)}</span></div>" for a, b in p["fafio_facts"])
    shots = "".join(f'<figure class="shot reveal"><div class="frame"><img src="{rel}assets/img/fafio-{n}.webp" alt="{e(cap)}" width="780" height="1688" loading="lazy" decoding="async"></div><figcaption class="mono">{e(cap)}</figcaption></figure>'
                    for n, cap in p["fafio_shots"])
    feats = "".join(f'<div class="step reveal"><div class="num mono">{i + 1:02d} / {len(p["fafio_feats"]):02d}</div><h3>{e(a)}</h3><div class="body"><p>{e(b)}</p></div></div>'
                    for i, (a, b) in enumerate(p["fafio_feats"]))
    cvs = "".join(f'<figure class="reveal"><img src="{rel}assets/img/fafio-cv-{k}.webp" alt="{e(a)}" width="900" height="1273" loading="lazy" decoding="async"><figcaption class="mono">{e(c)}</figcaption></figure>'
                  for k, a, c in zip(["band", "center", "dark", "light"], ["CV " + x for x in p["fafio_cv_caps"]], p["fafio_cv_caps"]))
    stack = "".join(f"<li>{e(x)}</li>" for x in p["fafio_stack"])
    body = page_hero(nav, e(p["fafio_h1"]), p["fafio_lead"], actions) + f"""
<section class="about"><div class="wrap"><div class="big-stats reveal">{stats}</div>
<div class="text-grid"><div class="reveal"><div class="kicker mono">{e(p['fafio_problem_h'])}</div><div class="prose"><p>{e(p['fafio_problem'])}</p></div></div><div class="reveal"><div class="kicker mono">{e(p['fafio_answer_h'])}</div><div class="prose"><p>{e(p['fafio_answer'])}</p></div></div></div></div></section>
<section class="services"><div class="wrap"><div class="section-head reveal"><div><div class="kicker mono">FAFIO</div><h2>{e(p['fafio_screens_h'])}</h2></div><p>{e(p['fafio_screens_p'])}</p></div><div class="shots">{shots}</div></div></section>
<section class="about"><div class="wrap"><div class="section-head reveal"><div><div class="kicker mono">FAFIO</div><h2>{e(p['fafio_feats_h'])}</h2></div><p>{e(h['workCopy'])}</p></div><div class="process-list">{feats}</div></div></section>
<section class="services"><div class="wrap"><div class="section-head reveal"><div><div class="kicker mono">CV</div><h2>{e(p['fafio_cv_h'])}</h2></div><p>{e(p['fafio_cv_p'])}</p></div><div class="cv-grid">{cvs}</div></div></section>
<section class="about"><div class="wrap text-grid"><div class="reveal"><div class="kicker mono">Stack</div><h2>{e(p['fafio_tech_h'])}</h2></div><div class="reveal"><div class="prose"><p>{e(p['fafio_tech'])}</p></div><ul class="tags">{stack}</ul></div></div></section>""" + band(lang, cur)
    app_ld = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "FAFIO", "applicationCategory": "BusinessApplication",
              "operatingSystem": "Android, Web", "url": FAFIO_WEB, "description": p["fafio_lead"], "inLanguage": ["fr", "en", "ar"],
              "creator": {"@id": f"{SITE}/#org"}}
    return page(lang, "fafio", p["fafio_title"], p["fafio_desc"], body, (app_ld, ld), active="fafio")


# ---------------------------------------------------------------- approche
def approach_page(lang):
    h, m = H[lang], M[lang]
    cur = route(lang, "approach")
    nav, ld = crumbs(lang, cur, [(m["appr_kicker"], "approach")])
    body = page_hero(nav, raw(m["appr_h1"]), h["processIntro"]) + f"""
<section class="process"><div class="wrap"><div class="section-head reveal"><div><div class="kicker mono">{e(h['processKicker'])}</div><h2>{raw(m['appr_steps_h'])}</h2></div><p>{e(m['appr_steps_p'])}</p></div>{steps(lang, deliverables=True)}</div></section>
<section class="about"><div class="wrap about-grid"><div class="reveal"><div class="kicker mono">{e(m['appr_pr_kicker'])}</div><h2>{raw(m['appr_pr_h'])}</h2></div><div class="about-text reveal"><p>{e(m['appr_pr_p'])}</p>{principles(lang)}</div></div></section>
{faq(lang)}""" + band(lang, cur)
    return page(lang, "approach", m["appr_title"], m["appr_desc"], body, (ld, faq_ld(lang)), active="approach")


# ---------------------------------------------------------------- studio
def about_page(lang):
    h, m, p = H[lang], M[lang], P[lang]
    cur = route(lang, "about")
    nav, ld = crumbs(lang, cur, [(m["about_kicker"], "about")])
    story = "".join(f"<p>{e(x)}</p>" for x in p["about_story"])
    values = "".join(f'<div class="value reveal"><div class="num mono">0{i + 1} / 04</div><h3>{e(a)}</h3><p>{e(b)}</p></div>' for i, (_, a, b) in enumerate(p["about_values"]))
    where = "".join(f"<p>{e(x)}</p>" for x in m["where_p"])
    body = page_hero(nav, raw(m["about_h1"]), h["aboutP1"]) + f"""
<section class="about"><div class="wrap text-grid"><div class="reveal"><div class="kicker mono">{e(m['story_kicker'])}</div><h2>{raw(m['story_h'])}</h2></div><div class="reveal"><div class="prose">{story}<p>{e(h['aboutP2'])}</p></div></div></div></section>
<section class="services"><div class="wrap"><div class="section-head reveal"><div><div class="kicker mono">{e(m['values_kicker'])}</div><h2>{raw(m['values_h'])}</h2></div><p>{e(p['about_values_p'])}</p></div><div class="values">{values}</div></div></section>
<section class="about"><div class="wrap about-grid"><div class="reveal"><div class="kicker mono">{e(m['appr_pr_kicker'])}</div><h2>{raw(m['appr_pr_h'])}</h2></div><div class="about-text reveal">{principles(lang)}</div></div></section>
<section class="process"><div class="wrap text-grid"><div class="reveal"><div class="kicker mono">{e(m['where_kicker'])}</div><h2>{raw(m['where_h'])}</h2></div><div class="reveal"><div class="prose">{where}</div><p class="hero-meta mono" style="text-align:left">YAOUNDÉ, CM — 03°52′N 11°31′E<br>WORKING EVERYWHERE<br>FR / EN</p></div></div></section>""" + band(lang, cur)
    return page(lang, "about", m["about_title"], m["about_desc"], body, (ld,), active="about")


# ---------------------------------------------------------------- contact
def legal_page(lang, key, data, updated):
    cur = route(lang, key)
    nav, ld = crumbs(lang, cur, [(data["crumb"], key)])
    secs = "".join(f'<div class="text-grid priv"><h2 class="priv-h">{e(t)}</h2><div class="prose">' + "".join(f"<p>{e(x)}</p>" for x in ps) + "</div></div>"
                   for t, ps in data["sections"])
    body = page_hero(nav, raw(data["h1"]), data["lead"]) + f"""
<section class="about"><div class="wrap"><p class="mono" style="color:var(--soft);margin:0 0 40px">{e(data['updated'])} : {e(updated[lang])}</p>{secs}</div></section>"""
    return page(lang, key, data["title"], data["desc"], body, (ld,))


def privacy_page(lang):
    return legal_page(lang, "privacy", PRIVACY[lang], UPDATED)


def terms_page(lang):
    return legal_page(lang, "terms", TERMS[lang], TERMS_UPDATED)


def contact_page(lang):
    m = M[lang]
    cur = route(lang, "contact")
    nav, ld = crumbs(lang, cur, [(m["contact_crumb"], "contact")])
    body = contact_section(lang, cur, "h1", nav) + faq(lang)
    return page(lang, "contact", m["contact_title"], m["contact_desc"], body, (ld, faq_ld(lang)), active="contact")


# ---------------------------------------------------------------- 404
def not_found():
    m = M["fr"]
    base = SITE.split("://", 1)[1].split("/", 1)
    root = "/" + (base[1] + "/" if len(base) > 1 and base[1] else "")
    return f"""<!DOCTYPE html>
<html lang="fr" data-theme="dark"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<script>(function(){{var r=document.documentElement,t;try{{t=localStorage.getItem('axolut-theme')}}catch(e){{}}if(t!=='light'&&t!=='dark')t=matchMedia('(prefers-color-scheme: light)').matches?'light':'dark';r.dataset.theme=t}})()</script>
<title>{e(m['nf_title'])}</title><meta name="robots" content="noindex">
<link rel="icon" href="{root}assets/img/favicon.svg" type="image/svg+xml">
<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/css/site.css?v={ver('css/site.css')}"></head>
<body><main class="page-hero nf">{orbital()}<div class="wrap hero-inner">
<a class="brand" href="{root}">ax<span class="dot">O</span>lut<sup>®</sup></a>
<h1>{raw(m['nf_h'])}</h1><p class="hero-copy">{e(m['nf_p'])}</p><p class="hero-copy" lang="en">{e(M['en']['nf_p'])}</p>
<div class="hero-actions"><a class="btn" href="{root}"><span>{e(m['nf_home'])}</span><span>↗</span></a><a class="btn secondary" href="{root}en/"><span>English site</span><span>↗</span></a></div>
</div></main></body></html>
"""


# ---------------------------------------------------------------- écriture
def write(rel_path, text):
    p = ROOT / rel_path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def main():
    for lang in ("fr", "en"):
        write(route(lang, "home") + "index.html", home(lang))
        write(route(lang, "services") + "index.html", services_index(lang))
        for slug in SLUGS:
            write(route(lang, "svc:" + slug) + "index.html", service_page(lang, slug))
        write(route(lang, "fafio") + "index.html", fafio_page(lang))
        write(route(lang, "approach") + "index.html", approach_page(lang))
        write(route(lang, "about") + "index.html", about_page(lang))
        write(route(lang, "contact") + "index.html", contact_page(lang))
        write(route(lang, "privacy") + "index.html", privacy_page(lang))
        write(route(lang, "terms") + "index.html", terms_page(lang))
    write("404.html", not_found())
    urls = "".join(f"<url><loc>{SITE}/{fr}</loc>"
                   f'<xhtml:link rel="alternate" hreflang="fr" href="{SITE}/{fr}"/>'
                   f'<xhtml:link rel="alternate" hreflang="en" href="{SITE}/{en}"/></url>'
                   f"<url><loc>{SITE}/{en}</loc>"
                   f'<xhtml:link rel="alternate" hreflang="fr" href="{SITE}/{fr}"/>'
                   f'<xhtml:link rel="alternate" hreflang="en" href="{SITE}/{en}"/></url>' for fr, en in PAGES)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">{urls}</urlset>\n')
    # Vendeur autorisé des espaces publicitaires (Google AdSense) — vaut aussi pour fafio.axolut.net
    write("ads.txt", "google.com, pub-7124164223438835, DIRECT, f08c47fec0942fa0\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    print("ok", SITE, len(PAGES) * 2, "pages")


if __name__ == "__main__":
    main()
