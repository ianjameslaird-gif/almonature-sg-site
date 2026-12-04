#!/usr/bin/env python3
"""Static site generator for Almo Nature Singapore (stdlib only).
Usage: python3 tools/build.py   -> writes the site into ./_site
Edit data/site.json (contacts, stockists) and data/products.json (catalogue)."""
import json, os, re, shutil, html, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '_site')
S = json.load(open(os.path.join(ROOT, 'data/site.json'), encoding='utf-8'))
P = json.load(open(os.path.join(ROOT, 'data/products.json'), encoding='utf-8'))
BASE = S['base_url'].rstrip('/')
TODAY = datetime.date.today().isoformat()
E = lambda s: html.escape(str(s or ''), quote=True)
def ph(v): return isinstance(v, str) and v.strip().startswith('[')
def val(v):
    """Render a site.json value; placeholders get a visible highlight."""
    return f'<mark class="phv" title="Placeholder – client to supply">{E(v)}</mark>' if ph(v) else E(v)
URLS = []
ANIMAL = {'cat': 'Cat', 'dog': 'Dog'}
TYPE = {'WET': ('wet', 'Wet food'), 'DRY': ('dry', 'Dry food'), 'SNACK': ('treats', 'Treats'), 'LITTER': ('litter', 'Cat litter')}
PACK = {'cans': 'Can', 'pouches': 'Pouch', 'pouches / multi pack': 'Multipack', 'pouches / value pack': 'Multipack', 'multi-pack': 'Multipack',
        'bags': 'Bag', 'bag': 'Bag', 'alu': 'Tray', 'mega/ film': 'Megapack'}
AGE = {'kitten': 'Kitten', 'puppy': 'Puppy', 'adult': 'Adult', 'senior': 'Senior'}
def slug(s): return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', str(s).lower())).strip('-')
BYID = {(p['animal'], p['id']): p for p in P}
for p in P:
    p['url'] = f"{p['animal']}/{p['slug']}/"
    p['type'], p['type_label'] = TYPE.get(p['food_type'], ('other', 'Other'))
    p['pack_label'] = PACK.get(p['pack'], '')
    cur = [s['label'] for s in p['sizes'] if s['id'] == p['id']]
    p['size'] = cur[0] if cur else (p['sizes'][0]['label'] if p['sizes'] else '')
    p['range'] = (p['brand'] or 'Other').title().replace('Hfc', 'HFC')

WA_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M20.5 3.5A11.8 11.8 0 0 0 12 0C5.4 0 .1 5.3.1 11.9c0 2.1.6 4.1 1.6 5.9L0 24l6.3-1.7a12 12 0 0 0 5.7 1.4c6.6 0 11.9-5.3 11.9-11.9 0-3.2-1.2-6.2-3.4-8.3ZM12 21.8c-1.8 0-3.5-.5-5-1.4l-.4-.2-3.7 1 1-3.6-.2-.4a9.9 9.9 0 1 1 8.3 4.6Zm5.4-7.4c-.3-.1-1.8-.9-2-1s-.5-.1-.7.2-.8 1-.9 1.1-.3.2-.6.1a8.1 8.1 0 0 1-4-3.5c-.3-.5.3-.5.9-1.6.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4s-1 1-1 2.5 1.1 2.9 1.2 3.1c.1.2 2.1 3.2 5.1 4.5 1.9.8 2.6.9 3.6.7.6-.1 1.8-.7 2-1.4.2-.7.2-1.3.2-1.4-.1-.1-.3-.2-.6-.3Z"/></svg>'
MAIL_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/></svg>'
from urllib.parse import quote
def wa_href(topic=''):
    num = re.sub(r'\D', '', S['whatsapp_number']) if not ph(S['whatsapp_number']) else S['whatsapp_number'].strip('[]')
    msg = S.get('whatsapp_message', '') + (' ' + topic if topic else '') + '.'
    return f"https://wa.me/{num}?text={quote(msg)}"
def mail_href(subject='Enquiry from almonature.sg'):
    return f"mailto:{S['email'].strip('[]')}?subject={quote(subject)}"
def contact_btns(topic='', subject='Enquiry from almonature.sg', cls=''):
    return (f'<a class="btn btn-wa {cls}" href="{E(wa_href(topic))}" target="_blank" rel="noopener">{WA_SVG}WhatsApp us</a>'
            f'<a class="btn {cls}" href="{E(mail_href(subject))}">{MAIL_SVG}Email us</a>')

NAV = [('Cat', 'cat/', [('All cat products', 'cat/'), ('Wet food', 'cat/?type=wet'), ('Dry food', 'cat/?type=dry'), ('Treats', 'cat/?type=treats'), ('Plant-based cat litter', 'cat/?type=litter')]),
       ('Dog', 'dog/', [('All dog products', 'dog/'), ('Wet food', 'dog/?type=wet'), ('Dry food', 'dog/?type=dry'), ('Treats', 'dog/?type=treats')]),
       ('Companion for Life', 'companion-for-life/', None),
       ('About', 'about/', None),
       ('Where to buy', 'where-to-buy/', None),
       ('Contact', 'contact/', None)]

def org_ld():
    o = {"@type": "Organization", "@id": BASE + "/#org", "name": S['site_name'], "url": BASE + "/",
         "logo": BASE + "/assets/img/logo.svg", "brand": {"@type": "Brand", "name": "Almo Nature"},
         "parentOrganization": {"@type": "Organization", "name": "Almo Nature Benefit S.p.A.", "url": "https://www.almonature.com/"},
         "areaServed": {"@type": "Country", "name": "Singapore"}}
    if not ph(S['company_name']): o['legalName'] = S['company_name']
    cp = {"@type": "ContactPoint", "contactType": "customer service", "areaServed": "SG", "availableLanguage": ["en"]}
    if not ph(S['email']): o['email'] = cp['email'] = S['email']
    if not ph(S['phone_display']): o['telephone'] = cp['telephone'] = S['phone_display']
    if 'email' in cp or 'telephone' in cp: o['contactPoint'] = cp
    a = S['address']
    if not ph(a['street']) and not ph(a['postal_code']):
        o['address'] = {"@type": "PostalAddress", "streetAddress": a['street'], "postalCode": a['postal_code'], "addressLocality": a['city'], "addressCountry": a['country']}
    same = [v for v in S.get('social', {}).values() if v]
    if same: o['sameAs'] = same
    return o
def crumbs_ld(items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + "/" + u} for i, (n, u) in enumerate(items)]}
def faq_ld(faqs):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub('<[^>]+>', '', a)}} for q, a in faqs]}
def faq_html(faqs):
    return '<div class="faq">' + ''.join(f'<details><summary>{E(q)}</summary><p>{a}</p></details>' for q, a in faqs) + '</div>'
def crumbs_html(items, R):
    li = ''.join((f'<li><a href="{R}{u}">{E(n)}</a></li>' if i < len(items) - 1 else f'<li aria-current="page">{E(n)}</li>') for i, (n, u) in enumerate(items))
    return f'<nav class="crumbs wrap" aria-label="Breadcrumb"><ol>{li}</ol></nav>'

def page(path, title, desc, body, ld=None, og_img='assets/img/og-default.jpg', og_type='website', current=''):
    depth = path.count('/') if path else 0
    R = '../' * depth
    canon = BASE + '/' + path
    URLS.append(path)
    nav = ''
    for n, u, sub in NAV:
        cur = ' aria-current="page"' if current == u else ''
        if sub:
            nav += f'<li class="dd"><a href="{R}{u}"{cur}>{n}</a><ul>' + ''.join(f'<li><a href="{R}{su}">{sn}</a></li>' for sn, su in sub) + '</ul></li>'
        else:
            nav += f'<li><a href="{R}{u}"{cur}>{n}</a></li>'
    mnav = ''.join(f'<li><a href="{R}{u}">{n}</a>' + (('<ul>' + ''.join(f'<li><a href="{R}{su}">{sn}</a></li>' for sn, su in sub[1:]) + '</ul>') if sub else '') + '</li>' for n, u, sub in NAV)
    graph = [org_ld()] + (ld or [])
    ldj = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace('</', '<\\/')
    robots = '<meta name="robots" content="noindex, follow">' if S.get('noindex') else '<meta name="robots" content="index, follow, max-image-preview:large">'
    og_abs = og_img if og_img.startswith('http') else BASE + '/' + og_img
    doc = f'''<!doctype html>
<html lang="{S['language']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
{robots}
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="en-SG" href="{canon}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{E(S['site_name'])}">
<meta property="og:locale" content="en_SG">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{og_abs}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#2f4011">
<meta name="geo.region" content="SG">
<link rel="icon" href="{R}favicon.png" type="image/png">
<link rel="apple-touch-icon" href="{R}apple-touch-icon.png">
<link rel="preload" href="{R}assets/fonts/poppins-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{R}assets/fonts/poppins-600.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{R}assets/site.css">
<script type="application/ld+json">{ldj}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><b>All profits to the planet</b><span class="x"> · Almo Nature in Singapore</span></div>
<header class="hdr">
 <div class="wrap">
  <a class="logo" href="{R}" aria-label="Almo Nature Singapore – home"><img src="{R}assets/img/logo.svg" alt="Almo Nature" width="120" height="36"></a>
  <nav class="nav" aria-label="Main"><ul>{nav}</ul></nav>
  <a class="btn btn-f cta" href="{R}contact/">Contact us</a>
  <button class="burger" aria-label="Menu" aria-expanded="false" aria-controls="mnav"><span></span><span></span><span></span></button>
 </div>
 <nav class="mnav" id="mnav" aria-label="Mobile"><ul>{mnav}</ul><div class="wrap btns" style="padding-bottom:18px">{contact_btns()}</div></nav>
</header>
<main id="main">
{body.replace('{R}', R)}
</main>
<footer class="ftr">
 <div class="wrap">
  <div class="cols">
   <div class="brand"><img src="{R}assets/img/logo-white.svg" alt="Almo Nature" width="140" height="42" loading="lazy">
    <p>Almo Nature is the activist pet food brand wholly owned by Fondazione Capellino. 100% of profits, after what is needed for business continuity, go to protecting biodiversity.</p>
    <p><strong style="color:#fff">{val(S['company_name'])}</strong><br>{val(S['address']['street'])}, Singapore {val(S['address']['postal_code'])}<br>UEN {val(S['uen'])}</p></div>
   <div><h2>Products</h2><ul><li><a href="{R}cat/">All cat products</a></li><li><a href="{R}dog/">All dog products</a></li><li><a href="{R}cat/?type=litter">Plant-based cat litter</a></li><li><a href="{R}where-to-buy/">Where to buy in Singapore</a></li></ul></div>
   <div><h2>All profits to the planet</h2><ul><li><a href="{R}about/">About Almo Nature</a></li><li><a href="{R}about/#reintegration-economy">Reintegration Economy</a></li><li><a href="{R}about/#history">Our history</a></li><li><a href="{R}companion-for-life/">Companion for Life</a></li></ul></div>
   <div><h2>Talk to us</h2><ul><li><a href="{E(wa_href())}" target="_blank" rel="noopener">WhatsApp {val(S['whatsapp_display'])}</a></li><li><a href="{E(mail_href())}">{val(S['email'])}</a></li><li><a href="{R}contact/">Contact page</a></li></ul></div>
  </div>
  <div class="legal"><span>© {datetime.date.today().year} Almo Nature. Almo Nature and HFC are trademarks of Almo Nature Benefit S.p.A. Singapore site operated by {val(S['company_name'])}.</span><span>Some visual content on this website has been created using artificial intelligence for illustrative purposes.</span></div>
 </div>
</footer>
<script src="{R}assets/site.js" defer></script>
</body>
</html>
'''
    fn = os.path.join(OUT, path, 'index.html') if not path.endswith('.html') else os.path.join(OUT, path)
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    open(fn, 'w', encoding='utf-8').write(doc)

def img(src, alt, w=None, h=None, lazy=True, cls='', sizes=None):
    a = f' width="{w}" height="{h}"' if w else ''
    return f'<img src="{{R}}{src}" alt="{E(alt)}"{a}{" loading=\"lazy\" decoding=\"async\"" if lazy else " fetchpriority=\"high\""}{f" class=\"{cls}\"" if cls else ""}>'

FAQ_GENERAL = [
 ("Is Almo Nature available in Singapore?", "Yes. This is the Singapore website for Almo Nature cat and dog food and plant-based cat litter. See <a href=\"{R}where-to-buy/\">Where to buy</a> for Singapore stockists, or message us on WhatsApp or email and we will point you to the nearest shop."),
 ("What does HFC mean?", "HFC stands for Human Food Chain. HFC recipes use meat and fish that were originally fit for human consumption and are now used in food for cats and dogs. Almo Nature was the first company to make wet pet food with 100% HFC ingredients (in 2000) and extended the standard to dry food in 2013."),
 ("Who owns Almo Nature?", "Almo Nature has been 100% owned by Fondazione Capellino since 2019. Profits, after what is needed for business continuity, go to projects that protect biodiversity – the Reintegration Economy model."),
 ("Is Almo Nature cat litter compostable?", "Almo Nature cat litter, launched in 2017, is 100% plant-based, 100% compostable and 100% additive-free."),
 ("What is the difference between complete and complementary food?", "A complete food provides everything a cat or dog needs as its daily diet. A complementary food (for example many HFC wet recipes and treats) is meant to be fed alongside a complete food. Each product page shows which type it is."),
]

def product_card(p):
    im = p['images'][0] if p['images'] else None
    data = {'type': p['type'], 'range': slug(p['range']), 'age': ' '.join(p['ages']), 'nutrition': p['nutrition'].lower(),
            'need': ' '.join(slug(s) for s in p['special']), 'flavour': ' '.join(p['flavour_tags']), 'pack': slug(p['pack_label'])}
    attrs = ' '.join(f'data-{k}="{E(v)}"' for k, v in data.items())
    s = E((p['name'] + ' ' + p['line'] + ' ' + ' '.join(p['flavour_tags'])).lower())
    imh = img(im['src'], p['name'], im['w'], im['h']) if im else ''
    return f'<a class="pc" href="{{R}}{p["url"]}" {attrs} data-s="{s}"><div class="im">{imh}</div><div class="tx"><div class="ln">{E(p["line"])}</div><h3>{E(p["name"])}</h3><div class="sz">{E(p["type_label"])}{" · " + E(p["size"]) if p["size"] else ""}</div></div></a>'

def listing(animal):
    items = sorted([p for p in P if p['animal'] == animal], key=lambda p: (p['order'], p['name']))
    A = ANIMAL[animal]
    def opts(key, values, label):
        from collections import Counter
        c = Counter(v for p in items for v in values(p) if v[0])
        if len(c) < 2: return ''
        order = sorted(c, key=lambda kv: (-c[kv], kv[1]))
        return f'<details{" open" if key in ("range","age") else ""}><summary>{label}</summary>' + ''.join(f'<label><input type="checkbox" name="{key}" value="{E(v[0])}"> {E(v[1])} <small style="color:#999">({c[v]})</small></label>' for v in order) + '</details>'
    filt = (opts('range', lambda p: [(slug(p['range']), p['range'])], 'Range') +
            opts('age', lambda p: [(a, AGE.get(a, a.title())) for a in p['ages']], 'Life stage') +
            opts('nutrition', lambda p: [(p['nutrition'].lower(), p['nutrition'])], 'Nutrition') +
            opts('need', lambda p: [(slug(s), s.replace('skin coat', 'skin & coat').capitalize()) for s in p['special']], 'Specific needs') +
            opts('flavour', lambda p: [(f, f.capitalize()) for f in p['flavour_tags']], 'Main protein / flavour') +
            opts('pack', lambda p: [(slug(p['pack_label']), p['pack_label'])], 'Format'))
    types = [t for t in ['wet', 'dry', 'treats', 'litter'] if any(p['type'] == t for p in items)]
    TL = {'wet': 'Wet food', 'dry': 'Dry food', 'treats': 'Treats', 'litter': 'Cat litter'}
    tabs = f'<button class="tab" data-type="" aria-pressed="true">All</button>' + ''.join(f'<button class="tab" data-type="{t}" aria-pressed="false">{TL[t]}</button>' for t in types)
    hero = 'hero-cats' if animal == 'cat' else 'hero-dog'
    intro = ("Wet food, dry food, treats and 100% plant-based cat litter. Explore the full Almo Nature cat range for Singapore – from HFC recipes made with ingredients originally fit for human consumption to Daily and Bio Organic." if animal == 'cat'
             else "Wet food, dry food and treats for dogs of every size and age. Explore the full Almo Nature dog range for Singapore – HFC, Almo Nature, Daily and Bio Organic recipes.")
    crumbs = [('Home', ''), (f'{A} products', f'{animal}/')]
    body = f'''<section class="phero">{img(f"assets/img/{hero}.webp", f"Almo Nature {A.lower()} food", 1536, 1024, lazy=False)}<div class="ov"><div class="wrap"><span class="eyebrow" style="color:#e6f2cf">Almo Nature Singapore</span><h1>{A} food{" & litter" if animal=="cat" else ""}</h1><p>{len(items)} products</p></div></div></section>
{crumbs_html(crumbs, '{R}')}
<section class="wrap" style="padding-bottom:56px">
<p class="lead mx" style="margin:0 0 20px;max-width:900px">{intro}</p>
<div class="tabs" role="group" aria-label="Product type">{tabs}</div>
<div class="lst">
 <aside><button class="btn ftoggle" aria-expanded="false" aria-controls="filters">Filters</button>
  <div class="filters-wrap" id="filters"><div class="filters">{filt}</div><button class="clear" id="clear" type="button">Clear all filters</button></div></aside>
 <div>
  <div class="fbar"><label class="sr" for="q">Search products</label><input type="search" id="q" placeholder="Search {A.lower()} products, e.g. tuna, kitten, sterilised"><span class="count" id="count" aria-live="polite">{len(items)} products</span></div>
  <div class="pgrid" data-listing>{"".join(product_card(p) for p in items)}</div>
  <p class="empty" id="empty" hidden>No products match these filters. Try removing one.</p>
 </div>
</div>
</section>
{buy_band()}'''
    ld = [crumbs_ld(crumbs), {"@type": "CollectionPage", "name": f"Almo Nature {A} Products – Singapore", "url": f"{BASE}/{animal}/", "inLanguage": "en-SG",
          "mainEntity": {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{BASE}/{p['url']}", "name": p['name']} for i, p in enumerate(items)]}}]
    title = f"{A} Food{' & Cat Litter' if animal=='cat' else ''} – All Products | Almo Nature Singapore"
    desc = (f"Browse all {len(items)} Almo Nature cat products in Singapore: HFC wet food, dry kibble, treats and plant-based cat litter. Filter by life stage, needs and flavour." if animal == 'cat'
            else f"Browse all {len(items)} Almo Nature dog products in Singapore: HFC wet food, dry kibble and treats. Filter by life stage, range and flavour.")
    page(f'{animal}/', title, desc, body, ld, og_img=f'assets/img/{hero}.webp', current=f'{animal}/')

def buy_band():
    return f'''<section class="sec sec-green"><div class="wrap split"><div><span class="eyebrow">Where to buy</span><h2>Find Almo Nature in Singapore</h2><p>Ask us which shop near you stocks your pet's favourite recipe, or for help choosing the right food.</p><div class="btns" style="display:flex;flex-wrap:wrap;gap:10px"><a class="btn btn-w" href="{{R}}where-to-buy/">Singapore stockists</a>{contact_btns(cls="")}</div></div>{img("assets/img/where-to-buy.webp","Golden retriever opening a box of Almo Nature food",1180,916)}</div></section>'''

def meta_desc(p):
    head = f"{p['name']}{' ' + p['size'] if p['size'] else ''} – Almo Nature {p['type_label'].lower() if p['type']!='litter' else ''}{' for ' + p['animal'] + 's' if p['type']!='litter' else 'cat litter'} in Singapore. "
    head = head.replace('  ', ' ')
    base = re.sub(r'\s+', ' ', p['lead'] or p['description'] or '').strip()
    lim = 158 - len(head)
    if lim > 30 and base:
        if len(base) > lim: base = base[:lim - 1].rsplit(' ', 1)[0].rstrip(',.;:') + '…'
        return head + base
    return head.strip()

def product_page(p):
    A = ANIMAL[p['animal']]
    sib = lambda i: BYID.get((p['animal'], i))
    crumbs = [('Home', ''), (f'{A} products', f"{p['animal']}/"), (p['name'], p['url'])]
    imgs = p['images']
    figs = ''.join(f'<figure class="{"pack" if i==0 else ""}">{img(m["src"], p["name"] + ("" if i==0 else f" – image {i+1}"), m["w"], m["h"], lazy=i>0)}</figure>' for i, m in enumerate(imgs))
    ths = ''.join(f'<button type="button" aria-label="Image {i+1} of {len(imgs)}" aria-current="{"true" if i==0 else "false"}">{img(m["src"], "", m["w"], m["h"])}</button>' for i, m in enumerate(imgs)) if len(imgs) > 1 else ''
    chips = ''.join(f'<li>{E(c)}</li>' for c in p['chips'])
    def optlist(lst):
        out = ''
        for o in lst:
            q = sib(o['id'])
            if o['id'] == p['id']: out += f'<li><span class="on" aria-current="true">{E(o["label"])}</span></li>'
            elif q: out += f'<li><a href="{{R}}{q["url"]}">{E(o["label"])}</a></li>'
            else: out += f'<li><span>{E(o["label"])}</span></li>'
        return out
    fl = f'<p class="lab">Flavour</p><ul class="opts">{optlist(p["flavours"])}</ul>' if len(p['flavours']) > 1 else ''
    sz = f'<p class="lab">Size</p><ul class="opts">{optlist(p["sizes"])}</ul>' if p['sizes'] else ''
    feats = ''.join(f'<li>{"<img src=\"{R}assets/icons/" + E(f["icon"]) + "\" alt=\"\" width=\"40\" height=\"40\" loading=\"lazy\">" if f["icon"] else ""}<div><b>{E(f["title"])}</b><span>{E(f["text"])}</span></div></li>' for f in p['features'])
    acc = ''
    for k, v in p['sections'].items():
        if isinstance(v, list):
            inner = '<table><tbody>' + ''.join('<tr>' + ''.join(f'<td>{E(c)}</td>' for c in row) + '</tr>' for row in v) + '</tbody></table>'
        else: inner = f'<p>{E(v)}</p>'
        acc += f'<details{" open" if k=="Ingredients" else ""}><summary>{E(k)}</summary><div class="in">{inner}</div></details>'
    details = [('Product code', p['code']), ('EAN', p['ean']), ('Range', p['line']), ('Type', p['type_label']), ('Format', p['pack_label']), ('Nutrition', p['nutrition'])]
    acc += '<details><summary>Product details</summary><div class="in"><table><tbody>' + ''.join(f'<tr><td>{k}</td><td>{E(v)}</td></tr>' for k, v in details if v) + '</tbody></table></div></details>'
    rel = [sib(i) for i in dict.fromkeys(p['related']) if i != p['id'] and sib(i)]
    if len(rel) < 4:
        rel += [q for q in P if q['animal'] == p['animal'] and q['line'] == p['line'] and q['id'] != p['id'] and q not in rel]
    if len(rel) < 4:
        rel += [q for q in P if q['animal'] == p['animal'] and q['type'] == p['type'] and q['id'] != p['id'] and q not in rel]
    rel = rel[:4]
    body = f'''{crumbs_html(crumbs, '{R}')}
<section class="wrap"><div class="pd">
 <div class="gal" data-gal><div class="main" tabindex="0" aria-label="Product images">{figs}</div>{f'<div class="ths">{ths}</div>' if ths else ''}</div>
 <div class="pinfo">
  <p class="ln">{E(p['line'])}</p>
  <h1>{E(p['name'])}</h1>
  {f'<p class="lead">{E(p["lead"])}</p>' if p['lead'] else ''}
  {f'<ul class="chips">{chips}</ul>' if chips else ''}
  {fl}{sz}
  {f'<ul class="feats">{feats}</ul>' if feats else ''}
  {f'<p>{E(p["description"])}</p>' if p['description'] else ''}
  <div class="acc">{acc}</div>
  <div class="buy"><h2>Buy in Singapore</h2><p>Ask us where to find {E(p['name'])} near you, or check our Singapore stockists.</p><div class="btns">{contact_btns(topic=p['name'] + ' (' + p['code'] + ')', subject='Enquiry: ' + p['name'] + ' (' + p['code'] + ')')}<a class="btn" href="{{R}}where-to-buy/">Stockists</a></div></div>
 </div>
</div></section>
<section class="sec sec-alt"><div class="wrap"><h2>You may also like</h2><div class="pgrid">{"".join(product_card(q) for q in rel)}</div></div></section>'''
    ld_p = {"@type": "Product", "@id": f"{BASE}/{p['url']}#product", "name": p['name'], "url": f"{BASE}/{p['url']}", "sku": p['code'], "mpn": p['code'],
            "image": [f"{BASE}/{m['src']}" for m in imgs], "description": re.sub(r'\s+', ' ', ((p['lead'] + ' ') if p['lead'] else '') + p['description']).strip(),
            "brand": {"@type": "Brand", "name": "Almo Nature"}, "manufacturer": {"@type": "Organization", "name": "Almo Nature Benefit S.p.A."},
            "category": f"Animals & Pet Supplies > Pet Supplies > {'Cat Supplies > Cat Litter' if p['type']=='litter' else A + ' Food'}",
            "additionalProperty": [{"@type": "PropertyValue", "name": k, "value": v} for k, v in [('Range', p['line']), ('Food type', p['type_label']), ('Nutrition', p['nutrition']), ('Size', p['size']), ('Format', p['pack_label'])] if v] +
                                  [{"@type": "PropertyValue", "name": f['title'], "value": f['text']} for f in p['features']]}
    if re.fullmatch(r'\d{13}', p['ean'] or ''): ld_p['gtin13'] = p['ean']
    if p['sections'].get('Ingredients') and isinstance(p['sections']['Ingredients'], str):
        ld_p['additionalProperty'].append({"@type": "PropertyValue", "name": "Ingredients", "value": p['sections']['Ingredients']})
    title = f"{p['name']} – {('Cat Litter' if p['type']=='litter' else A + ' ' + p['type_label'].replace(' food','').replace('Treats','Treats').title() + ('' if p['type']=='treats' else ' Food'))} | Almo Nature SG"
    og = imgs[0]['src'] if imgs else 'assets/img/og-default.jpg'
    page(p['url'], title, meta_desc(p), body, [crumbs_ld(crumbs), ld_p], og_img=og, og_type='product', current=f"{p['animal']}/")

def home():
    nc, nd = sum(p['animal'] == 'cat' for p in P), sum(p['animal'] == 'dog' for p in P)
    body = f'''<section class="hero">{img("assets/img/hero-cats.webp","Two cats sitting together – Almo Nature Singapore",1536,1024,lazy=False)}<div class="ov"><div class="wrap"><span class="eyebrow" style="color:#e6f2cf">Almo Nature Singapore</span><h1>Natural cat &amp; dog food. All profits to the planet.</h1><p>Italian pet food made with real meat and fish, now in Singapore. Almo Nature is the activist brand wholly owned by Fondazione Capellino.</p><div class="btns"><a class="btn btn-f" href="{{R}}cat/">Cat food</a><a class="btn btn-w" href="{{R}}dog/">Dog food</a><a class="btn btn-w" href="{{R}}where-to-buy/">Where to buy</a></div></div></div></section>
<section class="sec"><div class="wrap"><div class="grid g3">
 <a class="card" href="{{R}}cat/">{img("assets/img/hero-cats.webp","Cats – Almo Nature cat food",1536,1024)}<div class="cb"><h3>Cat food</h3><p>{nc} wet, dry and treat recipes for kittens, adults and seniors.</p></div></a>
 <a class="card" href="{{R}}dog/">{img("assets/img/hero-dog.webp","Dog resting – Almo Nature dog food",1536,1024)}<div class="cb"><h3>Dog food</h3><p>{nd} wet, dry and treat recipes for puppies and adult dogs.</p></div></a>
 <a class="card" href="{{R}}cat/?type=litter">{img("assets/img/hero-litter.webp","Cat next to Almo Nature plant-based cat litter",1536,1024)}<div class="cb"><h3>Plant-based cat litter</h3><p>100% plant-based, 100% compostable, 100% additive-free.</p></div></a>
</div></div></section>
<section class="sec sec-cream"><div class="wrap split"><div><span class="eyebrow">Our quality standard</span><h2>HFC: ingredients originally fit for human consumption</h2><p>In 2000 Almo Nature became the first company in the world to make wet pet food with 100% HFC ingredients – meat and fish originally fit for human consumption. In 2013 the HFC standard was extended to dry food, another world first.</p><ul class="ticks"><li><b>HFC Super Premium</b> – our top range of wet and dry recipes</li><li><b>Almo Nature Premium</b> – maintenance, Bio Organic and specific-needs recipes</li><li><b>Daily</b> – guaranteed Almo Nature quality at an even better value</li></ul><a class="btn btn-f" href="{{R}}cat/?range=hfc">Explore HFC for cats</a> <a class="btn" href="{{R}}dog/?range=hfc">HFC for dogs</a></div>{img("assets/img/hfc-range.webp","Almo Nature HFC wet food range",1400,788)}</div></section>
<section class="sec"><div class="wrap split rev"><div><span class="eyebrow">All profits to the planet</span><h2>Reintegration Economy</h2><p>Returning the added value generated by our work to biodiversity through activism. Almo Nature is 100% owned by Fondazione Capellino: after what is needed for business continuity, all profits go to projects that protect and restore nature.</p><a class="btn btn-f" href="{{R}}about/#reintegration-economy">How it works</a></div>{img("assets/img/nature.webp","Wetland landscape – biodiversity protected by Fondazione Capellino",950,500)}</div></section>
<section class="sec sec-alt"><div class="wrap split"><div><span class="eyebrow">Activism</span><h2>Projects to protect biodiversity</h2><p>Projects to protect and conserve biodiversity, made possible by the Reintegration Economy model – and Companion for Life, our ongoing initiative supporting dogs and cats in need.</p><a class="btn btn-f" href="{{R}}companion-for-life/">Companion for Life</a> <a class="btn" href="{{R}}about/">About Almo Nature</a></div>{img("assets/img/activism.webp","Coral reef – Almo Nature activism for biodiversity",1200,500)}</div></section>
{buy_band()}
<section class="sec"><div class="wrap mx"><h2 class="center">Frequently asked questions</h2>{faq_html(FAQ_GENERAL)}</div></section>'''
    ld = [{"@type": "WebSite", "@id": BASE + "/#website", "name": S['site_name'], "url": BASE + "/", "inLanguage": "en-SG", "publisher": {"@id": BASE + "/#org"}}, faq_ld([(q, a) for q, a in FAQ_GENERAL])]
    page('', 'Almo Nature Singapore | Natural Cat & Dog Food – All Profits to the Planet',
         f'Almo Nature in Singapore: HFC cat and dog food made with ingredients originally fit for human consumption, plus plant-based cat litter. {nc} cat and {nd} dog products.',
         body, ld, current='')

def about():
    body = f'''<section class="phero">{img("assets/img/about-hero.webp","Cat and toucan sharing a bowl – the bowl as an ark for the planet",1600,1039,lazy=False)}<div class="ov"><div class="wrap"><h1>About Almo Nature</h1><p>One bowl to feed those you love and protect biodiversity.</p></div></div></section>
{crumbs_html([("Home",""),("About","about/")],'{R}')}
<section class="sec" style="padding-top:20px"><div class="wrap split"><div><span class="eyebrow">Mission &amp; vision</span><h2>Pet food from their point of view</h2><p>Like a modern-day Noah's Ark, our pet food brings together the very best for your Companion for Life with a commitment to protecting our planet and its biodiversity.</p><p><b>Mission.</b> Our Companions for Life deserve the very best in their bowls. Our mission is to create dog and cat food from their point of view, with products to suit every family's lifestyle. Our ranges include Super Premium, Premium and Daily.</p><p><b>Vision.</b> Our planet is facing a serious loss of biodiversity caused by human activity. Caring for our Companions for Life can also be part of the solution. That is why, once we have secured the company's financial future and paid our taxes, we allocate 100 per cent of our profits to protecting the planet.</p></div>{img("assets/img/about-dog-cat.webp","Dog and cat resting together at home",1600,924)}</div></section>
<section class="sec sec-cream" id="reintegration-economy"><div class="wrap split rev"><div><span class="eyebrow">All profits to the planet</span><h2>The Reintegration Economy</h2><p>An economy that stops consuming the nature it depends on and starts restoring it. It stems from an idea by Pier Giovanni Capellino, has been adopted by Fondazione Capellino and is already practised by a real business: Almo Nature.</p><ul class="ticks"><li>Results are measured directly in the ecosystems where interventions take place and independently verified by third parties.</li><li>What is irreplaceable cannot be offset.</li><li>Businesses contribute to biodiversity through a lasting commitment embedded in their governing documents.</li><li>Companies assess and reduce the environmental impact of their products.</li></ul></div>{img("assets/img/nature.webp","Natural wetland habitat",950,500)}</div></section>
<section class="sec" id="history"><div class="wrap"><span class="eyebrow">Our history</span><h2>From the first 100% HFC wet food to All Profits to the Planet</h2>
<div class="grid g3" style="margin-top:20px">
<div class="stat"><b>2000</b><span>Founded to make the world's first wet pet food with 100% HFC ingredients, originally suitable for human consumption.</span></div>
<div class="stat"><b>2013</b><span>The HFC standard is extended to dry food – another world first.</span></div>
<div class="stat"><b>2017</b><span>100% plant-based, compostable and additive-free cat litter is introduced.</span></div>
<div class="stat"><b>2018</b><span>Fondazione Capellino is established to safeguard biodiversity and combat climate change.</span></div>
<div class="stat"><b>2019</b><span>Pier Giovanni and Lorenzo Capellino donate 100% of Almo Nature to Fondazione Capellino.</span></div>
<div class="stat"><b>2024</b><span>The new tagline “All profits to the planet” sums up the Reintegration Economy model.</span></div>
</div></div></section>
<section class="sec sec-alt"><div class="wrap split"><div><span class="eyebrow">Almo Nature today</span><h2>A “pocket multinational” from Genoa</h2><p>Headquartered in Genoa, Italy, Almo Nature sells its products in around 50 countries – and is now available in Singapore.</p><div class="stats"><div class="stat"><b>~50</b><span>countries served</span></div><div class="stat"><b>2000</b><span>first 100% HFC wet food</span></div><div class="stat"><b>100%</b><span>owned by Fondazione Capellino</span></div></div></div>{img("assets/img/world-map.webp","World map – Almo Nature sells in around 50 countries",1080,1080)}</div></section>
{buy_band()}'''
    page('about/', 'About Almo Nature – All Profits to the Planet | Almo Nature Singapore',
         'Almo Nature is the activist pet food brand wholly owned by Fondazione Capellino. Learn about HFC quality, our history and the Reintegration Economy.', body,
         [crumbs_ld([("Home", ""), ("About", "about/")]), {"@type": "AboutPage", "name": "About Almo Nature", "url": BASE + "/about/", "inLanguage": "en-SG"}], og_img='assets/img/about-hero.webp', current='about/')

def cfl():
    faqs = [("What is Companion for Life?", "Companion for Life is Almo Nature's ongoing charitable initiative, run as part of its commitment as a Benefit Corporation to supporting dogs and cats – mainly by donating food to dogs and cats in need, in shelters or with families facing financial difficulties."),
            ("Is the Solidarity Bowl campaign running in Singapore?", "No. The Solidarity Bowl campaign runs only in selected EU countries. Singapore-specific Companion for Life activities will be announced on this site.")]
    body = f'''<section class="phero">{img("assets/img/cfl-hero.webp","Dog and cat lying on the grass at sunset",1440,896,lazy=False)}<div class="ov"><div class="wrap"><h1>Companion for Life</h1><p>Almo Nature's ongoing charitable initiative for dogs and cats.</p></div></div></section>
{crumbs_html([("Home",""),("Companion for Life","companion-for-life/")],'{R}')}
<section class="sec" style="padding-top:20px"><div class="wrap split"><div><p class="lead">Companion for Life is run as part of Almo Nature's commitment as a Benefit Corporation to supporting dogs and cats.</p><p>The initiative works with institutions and organisations to promote greater recognition of the unique nature and needs of dogs and cats, while challenging their growing and excessive humanisation. It also provides practical support, mainly by donating food to dogs and cats in need – whether they live in shelters or with families facing financial difficulties.</p><div class="stats"><div class="stat"><b>6M+</b><span>meals donated since 2018 during emergencies or to families in difficulty*</span></div><div class="stat"><b>40,000+</b><span>adoptions supported*</span></div></div><p style="font-size:.8rem;color:var(--muted);margin-top:10px">*Global figures published by Almo Nature, December 2026.</p></div>{img("assets/img/cfl-contributo.webp","Dog and cat being stroked",600,900)}</div></section>
<section class="sec sec-alt"><div class="wrap"><h2>Past and ongoing initiatives</h2><div class="grid g2" style="margin-top:16px">
<div class="card">{img("assets/img/cfl-love-food-bank.webp","Dog at a shelter",1400,933)}<div class="cb"><h3>Love Food Bank</h3><p>The virtual charity warehouse through which Almo Nature provides high-quality food to dogs and cats in need, and to families facing financial difficulties.</p></div></div>
<div class="card">{img("assets/img/cfl-working-dogs.webp","Livestock guardian dog with a flock",1400,933)}<div class="cb"><h3>Support for working dogs</h3><p>Food for livestock guardian dogs that help farmers coexist with wolves, bears and cheetahs, and for dogs serving in Anti-Poison Dog Units.</p></div></div>
</div></div></section>
<section class="sec"><div class="wrap mx"><div class="ph"><b>Placeholder – Singapore activities.</b> Add any Singapore shelter partnerships, donation drives or adoption events here (client to supply).</div><h2 style="margin-top:32px">FAQ</h2>{faq_html(faqs)}</div></section>
{buy_band()}'''
    page('companion-for-life/', 'Companion for Life – Supporting Dogs & Cats | Almo Nature Singapore',
         "Companion for Life is Almo Nature's ongoing charitable initiative supporting dogs and cats in need through food donations, adoptions and advocacy.", body,
         [crumbs_ld([("Home", ""), ("Companion for Life", "companion-for-life/")]), faq_ld(faqs)], og_img='assets/img/cfl-hero.webp', current='companion-for-life/')

def where():
    st = S.get('stockists') or []
    on = S.get('online_retailers') or []
    if st:
        stk = '<div class="stk">' + ''.join(f'<div class="card"><h3>{E(s.get("name"))}</h3><p>{E(s.get("area",""))}</p><p>{E(s.get("address",""))}</p>{f"<p>{E(s.get(chr(112)+chr(104)+chr(111)+chr(110)+chr(101)))}</p>" if s.get("phone") else ""}{f"<p>{E(s.get(chr(114)+chr(97)+chr(110)+chr(103)+chr(101)+chr(115)))}</p>" if s.get("ranges") else ""}{f"<p><a href=\"{E(s.get(chr(117)+chr(114)+chr(108)))}\" rel=\"noopener\" target=\"_blank\">Website</a></p>" if s.get("url") else ""}</div>' for s in st) + '</div>'
    else:
        stk = '<div class="ph"><b>Placeholder – Singapore stockists.</b> The list of Singapore pet shops, vets and groomers carrying Almo Nature goes here (client to supply: name, area, address, phone, website, ranges stocked). Until then, please message us on WhatsApp or email and we will tell you where to buy.</div>'
    onl = ('<ul class="ticks">' + ''.join(f'<li><a href="{E(o["url"])}" target="_blank" rel="noopener">{E(o["name"])}</a></li>' for o in on) + '</ul>') if on else '<div class="ph"><b>Placeholder – online retailers.</b> Links to Singapore online shops / marketplaces selling Almo Nature go here (client to supply).</div>'
    faqs = [("Where can I buy Almo Nature in Singapore?", "Check the Singapore stockist list on this page, or message us on WhatsApp or email and we will point you to the nearest shop that carries the recipe you need."),
            ("Can I ask whether a specific product is available in Singapore?", "Yes – every product page has WhatsApp and email buttons that include the product name and code, so we can check availability for you."),
            ("Do you supply pet shops and vets in Singapore?", "Retailers interested in stocking Almo Nature in Singapore can contact us by email or WhatsApp.")]
    body = f'''<section class="phero">{img("assets/img/where-to-buy.webp","Golden retriever opening a box of Almo Nature food",1180,916,lazy=False)}<div class="ov"><div class="wrap"><h1>Where to buy in Singapore</h1><p>Find Almo Nature at Singapore stockists and online.</p></div></div></section>
{crumbs_html([("Home",""),("Where to buy","where-to-buy/")],'{R}')}
<section class="sec" style="padding-top:20px"><div class="wrap"><h2>Singapore stockists</h2>{stk}
<h2 style="margin-top:40px">Buy online</h2>{onl}
<div class="cbox" style="margin-top:40px"><h2>Can't find your recipe?</h2><p>Tell us which product you are looking for and we will check where it is available in Singapore.</p><div class="btns">{contact_btns(topic="where to buy in Singapore", subject="Where to buy in Singapore")}</div></div></div></section>
<section class="sec sec-alt"><div class="wrap mx"><h2 class="center">FAQ</h2>{faq_html(faqs)}</div></section>'''
    ld = [crumbs_ld([("Home", ""), ("Where to buy", "where-to-buy/")]), faq_ld(faqs)]
    for s in st:
        ld.append({"@type": "PetStore", "name": s.get('name'), "address": {"@type": "PostalAddress", "streetAddress": s.get('address', ''), "addressCountry": "SG"}, **({"telephone": s['phone']} if s.get('phone') else {}), **({"url": s['url']} if s.get('url') else {})})
    page('where-to-buy/', 'Where to Buy Almo Nature in Singapore | Stockists & Online',
         'Find Almo Nature cat and dog food and plant-based cat litter in Singapore: pet shop stockists, online retailers, or ask us on WhatsApp or email.', body, ld, og_img='assets/img/where-to-buy.webp', current='where-to-buy/')

def contact():
    a = S['address']
    body = f'''<div class="ptitle wrap"><span class="eyebrow">Almo Nature Singapore</span><h1>Contact us</h1><p class="lead">Questions about a recipe, where to buy in Singapore, or stocking Almo Nature? Message us on WhatsApp or send us an email.</p></div>
{crumbs_html([("Home",""),("Contact","contact/")],'{R}')}
<section class="sec" style="padding-top:10px"><div class="wrap split" style="align-items:start">
<div class="cbox"><h2>Talk to us</h2><p>We usually reply during business hours: {val(S['opening_hours'])}.</p><div class="btns">{contact_btns()}</div>
<dl class="kv" style="margin-top:24px"><dt>WhatsApp</dt><dd>{val(S['whatsapp_display'])}</dd><dt>Email</dt><dd>{val(S['email'])}</dd><dt>Phone</dt><dd>{val(S['phone_display'])}</dd></dl></div>
<div class="cbox"><h2>Singapore office</h2><dl class="kv"><dt>Company</dt><dd>{val(S['company_name'])}</dd><dt>UEN</dt><dd>{val(S['uen'])}</dd><dt>Address</dt><dd>{val(a['street'])}<br>{E(a['city'])} {val(a['postal_code'])}</dd><dt>Hours</dt><dd>{val(S['opening_hours'])}</dd></dl>
<p style="margin-top:18px;font-size:.88rem;color:var(--muted)">Almo Nature brand owner: Almo Nature Benefit S.p.A., Genoa, Italy.</p></div>
</div></section>'''
    page('contact/', 'Contact Almo Nature Singapore | WhatsApp & Email',
         'Contact Almo Nature Singapore by WhatsApp or email for product questions, where to buy in Singapore and retail enquiries.', body,
         [crumbs_ld([("Home", ""), ("Contact", "contact/")]), {"@type": "ContactPage", "name": "Contact Almo Nature Singapore", "url": BASE + "/contact/", "inLanguage": "en-SG"}], current='contact/')

def notfound():
    page('404.html', 'Page not found | Almo Nature Singapore', 'The page you are looking for could not be found.',
         '<section class="sec"><div class="wrap mx center"><h1>Page not found</h1><p class="lead">Sorry, we couldn\'t find that page.</p><p><a class="btn btn-f" href="{R}">Home</a> <a class="btn" href="{R}cat/">Cat food</a> <a class="btn" href="{R}dog/">Dog food</a></p></div></section>')
    URLS.remove('404.html')
    # 404 can be served at any depth: set a <base> so relative links resolve to the site root.
    fn = os.path.join(OUT, '404.html'); d = open(fn, encoding='utf-8').read()
    d = d.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<script>(function(){var h=location.hostname,b=document.createElement("base");b.href=/\\.github\\.io$/.test(h)?"/"+location.pathname.split("/")[1]+"/":"/";document.head.appendChild(b)})()</script>', 1)
    d = d.replace('<meta name="robots" content="index, follow, max-image-preview:large">', '<meta name="robots" content="noindex">')
    open(fn, 'w', encoding='utf-8').write(d)

def extras():
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    imgmap = {p['url']: p['images'] for p in P}
    for u in URLS:
        pr = '1.0' if u == '' else ('0.9' if u in ('cat/', 'dog/') else ('0.6' if u in imgmap else '0.7'))
        ims = ''.join(f'<image:image><image:loc>{BASE}/{m["src"]}</image:loc></image:image>' for m in imgmap.get(u, [])[:3])
        sm.append(f'<url><loc>{BASE}/{u}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority>{ims}</url>')
    sm.append('</urlset>')
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write('\n'.join(sm))
    rob = 'User-agent: *\n' + ('Disallow: /\n' if False else 'Allow: /\n') + f'\nSitemap: {BASE}/sitemap.xml\n'
    open(os.path.join(OUT, 'robots.txt'), 'w').write(rob)
    L = [f"# {S['site_name']}", '', "> Official Singapore website for Almo Nature, the Italian activist pet food brand wholly owned by Fondazione Capellino. Cat and dog food (wet, dry, treats) made to the HFC standard – meat and fish originally fit for human consumption – plus 100% plant-based, compostable cat litter. All profits, after what is needed for business continuity, go to protecting biodiversity (the Reintegration Economy).", '',
         f"- Market: Singapore (en-SG). Prices are not listed on this site; see Where to buy.", f"- Catalogue: {sum(p['animal']=='cat' for p in P)} cat products and {sum(p['animal']=='dog' for p in P)} dog products, each with ingredients and analytical components.",
         f"- Machine-readable catalogue: {BASE}/data/products.json", '', '## Key pages', '',
         f"- [Home]({BASE}/): overview, HFC quality standard, FAQ", f"- [Cat products]({BASE}/cat/): wet, dry, treats, cat litter with filters", f"- [Dog products]({BASE}/dog/): wet, dry, treats with filters",
         f"- [About]({BASE}/about/): mission, history, Reintegration Economy", f"- [Companion for Life]({BASE}/companion-for-life/): charitable initiative for dogs and cats",
         f"- [Where to buy in Singapore]({BASE}/where-to-buy/): stockists and online retailers", f"- [Contact]({BASE}/contact/): WhatsApp and email", '', '## FAQ', '']
    L += [f"- **{q}** {re.sub('<[^>]+>', '', a)}" for q, a in FAQ_GENERAL]
    for an in ['cat', 'dog']:
        L += ['', f'## {ANIMAL[an]} products', '']
        for p in sorted([p for p in P if p['animal'] == an], key=lambda p: (p['line'], p['name'])):
            L.append(f"- [{p['name']}]({BASE}/{p['url']}): {p['line']}; {p['type_label']}{'; ' + p['size'] if p['size'] else ''}{'; ' + p['nutrition'] if p['nutrition'] else ''}")
    open(os.path.join(OUT, 'llms.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    open(os.path.join(OUT, '.nojekyll'), 'w').write('')

def main():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, 'assets'), os.path.join(OUT, 'assets'))
    os.makedirs(os.path.join(OUT, 'data'))
    shutil.copy(os.path.join(ROOT, 'data/products.json'), os.path.join(OUT, 'data/products.json'))
    for f in ['favicon.png', 'favicon.ico', 'apple-touch-icon.png', 'CNAME']:
        if os.path.exists(os.path.join(ROOT, f)): shutil.copy(os.path.join(ROOT, f), os.path.join(OUT, f))
    home(); listing('cat'); listing('dog')
    for p in P: product_page(p)
    about(); cfl(); where(); contact(); notfound(); extras()
    print(f'Built {len(URLS)} pages into {OUT}')
if __name__ == '__main__': main()
