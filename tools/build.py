#!/usr/bin/env python3
"""Static page generator for the Ruvoria showcase.

Reads data/products.json and data/site.json, writes the HTML pages, patches the
homepage header, product grid and footer, and rewrites sitemap.xml.
No third-party packages. Run from anywhere:  python -I tools/build.py

data/site.json "enabled" lists the page groups that exist so far, so links to
pages that are not built yet are never written:
  shop, product, about, contact, legal
Prices are NOT part of this site until the owner confirms them on Etsy.
Domain is Pending: canonical, sitemap and JSON-LD urls use https://ruvoria.com/.
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://ruvoria.com"  # Pending: domain not confirmed
ETSY_SHOP = "https://www.etsy.com/shop/Ruvoria"
# (label, url, icon file in assets/icons, contact tile line). Icons are the official Simple Icons (CC0).
SOCIALS = [
    ("Etsy", ETSY_SHOP, "etsy", "Products and order questions"),
    ("YouTube", "https://www.youtube.com/@Ruvoria", "youtube", "Follow and message on YouTube"),
    ("TikTok", "https://www.tiktok.com/@ruvoria", "tiktok", "Follow and message on TikTok"),
    ("Instagram", "https://www.instagram.com/ruvoria.shop", "instagram", "Follow and message on Instagram"),
    ("Facebook", "https://www.facebook.com/Ruvoria", "facebook", "Follow and message on Facebook"),
    ("Pinterest", "https://www.pinterest.com/Ruvoria", "pinterest", "Follow and message on Pinterest"),
]
EXT = 'target="_blank" rel="noopener noreferrer"'
LEGAL = [
    ("privacy", "Privacy Policy", "privacy.html"),
    ("terms", "Terms of Service", "terms.html"),
    ("refund", "Refund Policy", "refund.html"),
]
TAGS = {"html-planners": "HTML app", "pdf-planners": "PDF", "coloring-books": "Coloring"}
e = html.escape

with open(os.path.join(ROOT, "data", "products.json"), encoding="utf-8") as fh:
    DATA = json.load(fh)
with open(os.path.join(ROOT, "data", "site.json"), encoding="utf-8") as fh:
    ENABLED = set(json.load(fh)["enabled"])
GROUPS = DATA["groups"]
PRODUCTS = DATA["products"]
GROUP = {g["id"]: g for g in GROUPS}


def pre(depth):
    return "../" * depth


def write(rel, text):
    path = os.path.join(ROOT, *rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def check_len(label, title, desc):
    if len(title) >= 60:
        raise SystemExit(f"{label}: title is {len(title)} chars, must be under 60")
    if not (120 <= len(desc) <= 154):
        raise SystemExit(f"{label}: description is {len(desc)} chars, want 120 to 154")


_ICONS = {}


def icon(name):
    """Inline an official brand icon from assets/icons/<name>.svg, filled with currentColor."""
    if name not in _ICONS:
        with open(os.path.join(ROOT, "assets", "icons", name + ".svg"), encoding="utf-8") as fh:
            d = re.search(r'<path d="([^"]+)"', fh.read()).group(1)
        _ICONS[name] = ('<svg class="ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
                        f'<path fill="currentColor" d="{d}"/></svg>')
    return _ICONS[name]


def social_list(cls="social"):
    """Icon plus label buttons for every channel (homepage and About page)."""
    items = "".join(
        f'<li><a href="{url}" {EXT} aria-label="Ruvoria on {label}">{icon(ic)}</a></li>'
        for label, url, ic, _ in SOCIALS
    )
    return f'<ul class="{cls}">{items}</ul>'


# ---------- shared parts ----------
def nav_links(depth, current=None):
    items = [("shop", "Shop", "shop.html"), ("about", "About", "about.html"), ("contact", "Contact", "contact.html")]
    out = []
    for key, label, href in items:
        if key in ENABLED:
            cur = ' aria-current="page"' if current == key else ""
            out.append(f'        <a class="nav-link" href="{pre(depth)}{href}"{cur}>{label}</a>')
    return "\n".join(out)


def drawer_html(depth, current=None):
    return (
        '<nav id="drawer" class="drawer" aria-label="Main">\n'
        '        <div class="drawer-head">\n'
        '          <span class="brand">Ruvoria</span>\n'
        '          <button class="drawer-close" type="button" aria-label="Close menu">&times;</button>\n'
        '        </div>\n'
        f'{nav_links(depth, current)}\n'
        f'        <a class="btn btn-pink" href="{ETSY_SHOP}" target="_blank" rel="noopener noreferrer">Visit Etsy shop</a>\n'
        '      </nav>'
    )


def header_html(depth, current=None):
    p = pre(depth)
    return (
        '  <header class="site-header">\n'
        '    <div class="wrap header-bar">\n'
        f'      <a class="brand" href="/" aria-label="Ruvoria, home">\n'
        f'        <img src="{p}assets/logo.svg" alt="" aria-hidden="true" width="40" height="40">\n'
        '        Ruvoria\n'
        '      </a>\n'
        '      <button class="hamburger" type="button" aria-label="Open menu" aria-controls="drawer" aria-expanded="false">\n'
        '        <span></span><span></span><span></span>\n'
        '      </button>\n'
        '      <div class="shade" aria-hidden="true"></div>\n'
        f'      {drawer_html(depth, current)}\n'
        '    </div>\n'
        '  </header>\n'
    )


def footer_html(depth):
    p = pre(depth)
    explore = []
    for key, label, href in [("shop", "Shop", "shop.html"), ("about", "About", "about.html"), ("contact", "Contact", "contact.html")]:
        if key in ENABLED:
            explore.append(f'            <li><a href="{p}{href}">{label}</a></li>')
    legal = []
    if "legal" in ENABLED:
        for _, label, href in LEGAL:
            legal.append(f'            <li><a href="{p}{href}">{label}</a></li>')
    cols = [
        f'        <div class="footer-about">\n          <a class="footer-home" href="/" aria-label="Ruvoria, go to the homepage"><img class="footer-logo" src="{p}assets/logo.svg" alt="" width="84" height="84" loading="lazy"></a>\n'
        '          <div class="footer-brand">Ruvoria</div>\n          <p>Digital planners and coloring books, sold on Etsy.</p>\n        </div>'
    ]
    if explore:
        cols.append('        <div>\n          <h2>Explore</h2>\n          <ul class="footer-links">\n' + "\n".join(explore) + "\n          </ul>\n        </div>")
    if legal:
        cols.append('        <div>\n          <h2>Legal</h2>\n          <ul class="footer-links">\n' + "\n".join(legal) + "\n          </ul>\n        </div>")
    return (
        '  <footer class="site-footer">\n    <div class="wrap">\n      <div class="footer-grid">\n'
        + "\n".join(cols)
        + '\n      </div>\n      <div class="footer-bottom">&copy; 2026 Ruvoria. All rights reserved.</div>\n    </div>\n  </footer>'
    )


def crumbs(depth, trail):
    """trail: list of (label, href or None). Last item is the current page."""
    items = []
    for i, (label, href) in enumerate(trail):
        if href and i < len(trail) - 1:
            items.append(f'<li><a href="{href}">{e(label)}</a></li>')
        else:
            items.append(f'<li aria-current="page">{e(label)}</li>')
    return '<nav class="crumbs" aria-label="Breadcrumb"><ol>' + "".join(items) + "</ol></nav>"


def ld(obj):
    return '  <script type="application/ld+json">\n  ' + json.dumps(obj, indent=2).replace("\n", "\n  ") + "\n  </script>\n"


def breadcrumb_ld(trail):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": f"{SITE}/{path}"}
            for i, (name, path) in enumerate(trail)
        ],
    }


def shell(depth, title, desc, path, body, current=None, jsonld=(), noindex=False):
    p = pre(depth)
    robots = '  <meta name="robots" content="noindex">\n' if noindex else ""
    return (
        '<!doctype html>\n<html lang="en">\n<head>\n'
        '  <meta charset="utf-8">\n'
        '  <meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"  <title>{e(title)}</title>\n"
        f'  <meta name="description" content="{e(desc)}">\n'
        f"{robots}"
        "  <!-- Domain is Pending. Canonical, Open Graph and JSON-LD urls assume https://ruvoria.com/ until the domain is confirmed. -->\n"
        f'  <link rel="canonical" href="{SITE}/{path}">\n'
        '  <meta property="og:type" content="website">\n'
        '  <meta property="og:site_name" content="Ruvoria">\n'
        f'  <meta property="og:title" content="{e(title)}">\n'
        f'  <meta property="og:description" content="{e(desc)}">\n'
        f'  <meta property="og:url" content="{SITE}/{path}">\n'
        '  <meta name="theme-color" content="#793749">\n'
        f'  <link rel="icon" href="{p}favicon.svg" type="image/svg+xml">\n'
        '  <link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        '  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Poppins:wght@500;600&display=swap">\n'
        f'  <link rel="stylesheet" href="{p}css/style.css">\n'
        '  <script>document.documentElement.classList.add("js")</script>\n'
        + "".join(ld(j) for j in jsonld)
        + "</head>\n<body>\n"
        '  <a class="skip-link" href="#main">Skip to content</a>\n\n'
        + header_html(depth, current)
        + '\n  <main id="main">\n'
        + body
        + "\n  </main>\n\n"
        + footer_html(depth)
        + f'\n\n  <script src="{p}js/main.js" defer></script>\n</body>\n</html>\n'
    )


# ---------- components ----------
def buy_button(prod, extra_class=""):
    cls = ("btn btn-etsy " + extra_class).strip()
    if prod["etsy"]:
        return (f'<a class="{cls}" href="{prod["etsy"]}" target="_blank" rel="noopener noreferrer" '
                f'aria-label="Buy {e(prod["name"])} on Etsy">Buy on Etsy</a>')
    return (f'<a class="{cls}" href="{ETSY_SHOP}" target="_blank" rel="noopener noreferrer" '
            f'aria-label="See {e(prod["name"])} in the Ruvoria Etsy shop">View on Etsy</a>')


GROUP_CLASS = {"html-planners": "html", "pdf-planners": "pdf", "coloring-books": "color"}
# Live since 30 Nov 2026 (Fresh Start) and 1 Dec 2026 (Debt Payoff), from the owner's record.
NEW_SLUGS = {"fresh-start-habit-tracker", "debt-payoff-tracker"}
GROUP_ICON = {
    "html-planners": '<svg class="gi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="3" y="4" width="18" height="16" rx="3"/><path d="M3 9h18"/><path d="M6.5 6.5h.01M9.5 6.5h.01"/></svg>',
    "pdf-planners": '<svg class="gi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5"/><path d="M10 13h6M10 17h6"/></svg>',
    "coloring-books": '<svg class="gi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 20l1-4L16.5 4.5a2 2 0 0 1 3 3L8 19z"/><path d="M14 7l3 3"/></svg>',
}


def image_html(prod, depth, eager=False):
    load = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    imgs = prod.get("images")
    if imgs:
        src = f'{pre(depth)}assets/products/{prod["slug"]}/{imgs["main"]}'
        return f'<img src="{src}" alt="{e(imgs["main_alt"])}" width="800" height="600" {load}>'
    return (f'<img src="{pre(depth)}assets/mockups/{prod["slug"]}.svg" '
            f'alt="Sample mockup of {e(prod["name"])}" width="800" height="600" {load}>')


CUR = " aria-current=\"true\""


def gallery_html(prod, depth):
    """Main image plus thumbnail buttons. Falls back to a single image when there is no gallery."""
    imgs = prod.get("images")
    gal = imgs["gallery"] if imgs else []
    if len(gal) < 2:
        return f'<figure class="product-media card--{GROUP_CLASS[prod["group"]]}">{media_html(prod, depth, eager=True)}</figure>'
    base = f'{pre(depth)}assets/products/{prod["slug"]}/'
    first = gal[0]
    thumbs = "".join(
        f'<button class="gthumb" type="button" data-full="{base}{g["full"]}" data-w="{g["w"]}" data-h="{g["h"]}" '
        f'data-alt="{e(g["alt"])}" aria-label="Show image {i} of {len(gal)}"'
        f'{CUR if i == 1 else ""}>'
        f'<img src="{base}{g["thumb"]}" alt="" width="240" height="180" loading="lazy" decoding="async"></button>'
        for i, g in enumerate(gal, 1))
    flag = '<span class="flag">New</span>' if prod["slug"] in NEW_SLUGS else ""
    return (
        f'<div class="gallery" data-gallery>'
        f'<figure class="product-media card--{GROUP_CLASS[prod["group"]]}"><div class="media">'
        f'<img data-gallery-main src="{base}{first["full"]}" alt="{e(first["alt"])}" width="{first["w"]}" height="{first["h"]}" loading="eager" fetchpriority="high">'
        f'</div></figure>'
        f'<div class="gthumbs" role="group" aria-label="Product images">{thumbs}</div></div>')


NEW_FLAG = '<span class="flag">New</span>'


def media_html(prod, depth, eager=False):
    flag = '<span class="flag">New</span>' if prod["slug"] in NEW_SLUGS else ""
    return (f'<div class="media">{image_html(prod, depth, eager)}'
            f'</div>')


def product_href(prod, depth):
    return f'{pre(depth)}product/{prod["slug"]}.html'


def card_html(prod, depth, indent="            "):
    with_details = "product" in ENABLED
    pending = ' data-link-status="pending"' if not prod["etsy"] else ""
    name = e(prod["name"])
    title = f'<a class="card-link" href="{product_href(prod, depth)}">{name}</a>' if with_details else name
    actions = [buy_button(prod)]
    if with_details:
        actions.append(f'<a class="btn btn-secondary" href="{product_href(prod, depth)}" aria-label="View details for {name}">View details</a>')
    i = indent
    new_flag = '<span class="flag">New</span>' if prod["slug"] in NEW_SLUGS else ""
    return (
        f'{i}<article class="card card--{GROUP_CLASS[prod["group"]]}"{pending}>\n'
        f'{i}  <div class="media">{image_html(prod, depth)}</div>\n'
        f'{i}  <div class="card-body">\n'
        f'{i}    <div class="card-meta"><span class="tag">{GROUP_ICON[prod["group"]]}{TAGS[prod["group"]]}</span>{new_flag}</div>\n'
        f'{i}    <h4>{title}</h4>\n'
        f'{i}    <p>{e(prod["card"])}</p>\n'
        f'{i}    <div class="card-actions">{"".join(actions)}</div>\n'
        f'{i}  </div>\n'
        f'{i}</article>'
    )


# Homepage shows one featured product per group (the first group member if a slug is missing).
FEATURED = {"html-planners": "daily-planner-html", "pdf-planners": "biweekly-budget-planner-pdf",
            "coloring-books": "dinosaur-coloring-pages-50"}


def featured_block(depth, indent="        "):
    picks = []
    for g in GROUPS:
        members = [p for p in PRODUCTS if p["group"] == g["id"]]
        want = FEATURED.get(g["id"])
        pick = next((p for p in members if p["slug"] == want), members[0] if members else None)
        if pick:
            picks.append(pick)
    cards = "\n".join(card_html(p, depth, indent + "  ") for p in picks)
    return (f'{indent}<div class="grid">\n{cards}\n{indent}</div>\n'
            f'{indent}<div class="section-cta"><a class="btn btn-primary" href="{pre(depth)}shop.html">View all products</a></div>')


def group_products(gid):
    return [p for p in PRODUCTS if p["group"] == gid]


def groups_block(depth, heading_tag="h3", with_ids=False, indent="        "):
    out = []
    for g in GROUPS:
        gid = g["id"]
        hid = f"cat-{gid}"
        cards = "\n".join(card_html(p, depth, indent + "    ") for p in group_products(gid))
        sec_id = f' id="{gid}"' if with_ids else ""
        out.append(
            f'{indent}<div class="category"{sec_id} aria-labelledby="{hid}">\n'
            f'{indent}  <div class="category-head"><{heading_tag} id="{hid}">{e(g["name"])}</{heading_tag}><span>{e(g["blurb"])}</span></div>\n'
            f'{indent}  <div class="grid">\n{cards}\n{indent}  </div>\n'
            f'{indent}</div>'
        )
    return "\n\n".join(out)


# ---------- pages ----------
def build_shop():
    title = "Shop Digital Planners and Coloring Books | Ruvoria"
    desc = ("Browse Ruvoria digital planners and coloring books: HTML planners, PDF budget planners and "
            "printable coloring packs. Every purchase happens on Etsy.")
    check_len("shop", title, desc)
    answer = "Digital planners and coloring books, sold on Etsy. Every purchase happens on Etsy."
    chips = "".join(f'<a class="btn btn-secondary" href="#{g["id"]}">{e(g["name"])}</a>' for g in GROUPS)
    groups = ""
    for g in GROUPS:
        gid = g["id"]
        cards = "\n".join(card_html(p, 0, "            ") for p in group_products(gid))
        groups += (
            f'    <section id="{gid}" class="section section-tight" aria-labelledby="h-{gid}">\n'
            '      <div class="wrap">\n'
            f'        <div class="category-head"><h2 id="h-{gid}">{e(g["name"])}</h2><span>{e(g["blurb"])}</span></div>\n'
            f'        <div class="grid">\n{cards}\n        </div>\n'
            '      </div>\n    </section>\n\n'
        )
    body = (
        '    <section class="page-hero">\n      <div class="wrap">\n'
        f'        {crumbs(0, [("Home", "/"), ("Shop", None)])}\n'
        '        <span class="eyebrow">The collection</span>\n        <h1>Shop planners and <span class="accent">coloring books</span></h1>\n'
        f'        <p class="answer">{e(answer)}</p>\n'
        f'        <div class="chips">{chips}</div>\n'
        '      </div>\n    </section>\n\n'
        + groups
        + '    <section class="section band" aria-labelledby="format-title">\n      <div class="wrap">\n'
        '        <div class="section-head"><h2 id="format-title">Which format <span class="accent">fits?</span></h2>'
        '<p>Ruvoria planners come as apps and as documents. The coloring books are printable.</p></div>\n'
        '        <div class="table-wrap"><table class="tbl">\n'
        '          <thead><tr><th scope="col">Group</th><th scope="col">What it is</th></tr></thead>\n'
        '          <tbody>\n'
        '            <tr><th scope="row">HTML Planners</th><td>An app you open in a web browser.</td></tr>\n'
        '            <tr><th scope="row">PDF Planners</th><td>A document you view or print.</td></tr>\n'
        '            <tr><th scope="row">Coloring Books</th><td>Printable coloring pages and activity packs.</td></tr>\n'
        '          </tbody>\n        </table></div>\n'
        '      </div>\n    </section>\n\n'
        '    <section class="section" aria-labelledby="cta-title">\n      <div class="wrap cta">\n'
        '        <h2 id="cta-title">Buying happens on <span class="accent">Etsy</span></h2>\n'
        '        <p>This website is the showcase. Checkout happens on Etsy, so every Buy on Etsy button opens the listing in the Ruvoria Etsy shop.</p>\n'
        f'        <a class="btn btn-primary" href="{ETSY_SHOP}" target="_blank" rel="noopener noreferrer">Visit the Etsy shop</a>\n'
        '      </div>\n    </section>'
    )
    trail = [("Home", ""), ("Shop", "shop.html")]
    jsonld = [breadcrumb_ld(trail)]
    if "product" in ENABLED:
        jsonld.append({
            "@context": "https://schema.org", "@type": "ItemList", "name": "Ruvoria products",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": p["name"], "url": f'{SITE}/product/{p["slug"]}.html'}
                for i, p in enumerate(PRODUCTS)
            ],
        })
    write("shop.html", shell(0, title, desc, "shop.html", body, current="shop", jsonld=jsonld))


def build_product(prod):
    name = e(prod["name"])
    g = GROUP[prod["group"]]
    title, desc = prod["seo_title"], prod["seo_desc"]
    check_len(prod["slug"], title, desc)
    path = f'product/{prod["slug"]}.html'
    glance = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in prod["glance"])
    if prod["etsy"]:
        where = (f'<p>Checkout happens on Etsy, not on this website. Press the button to open {name} in the Ruvoria Etsy shop.</p>')
    else:
        where = (f'<p>Checkout happens on Etsy, not on this website. Open the Ruvoria Etsy shop to find {name}.</p>')
    others = [p for p in group_products(prod["group"]) if p["slug"] != prod["slug"]][:3]
    related = ""
    if others:
        cards = "\n".join(card_html(p, 1, "            ") for p in others)
        related = (
            '    <section class="section related" aria-labelledby="more-title">\n      <div class="wrap">\n'
            f'        <div class="section-head"><h2 id="more-title">More from <span class="accent">{e(g["name"])}</span></h2></div>\n'
            f'        <div class="grid">\n{cards}\n        </div>\n'
            '      </div>\n    </section>'
        )
    body = (
        '    <div class="wrap page-top">\n'
        f'      {crumbs(1, [("Home", "/"), ("Shop", "../shop.html"), (prod["name"], None)])}\n'
        '    </div>\n\n'
        '    <section class="product" aria-labelledby="product-title">\n      <div class="wrap product-grid">\n'
        f'        {gallery_html(prod, 1)}\n'
        '        <div class="product-info">\n'
        f'          <div class="product-meta"><span class="eyebrow">{e(g["name"])}</span>{NEW_FLAG if prod["slug"] in NEW_SLUGS else ""}</div>\n'
        f'          <h1 id="product-title">{name}</h1>\n'
        f'          <p class="answer">{e(prod["answer"])}</p>\n'
        f'          <div class="hero-actions">{buy_button(prod)}<a class="btn btn-secondary" href="../shop.html">Back to the shop</a></div>\n'
        '        </div>\n      </div>\n    </section>\n\n'
        '    <section class="section section-tight" aria-labelledby="glance-title">\n      <div class="wrap two-col">\n'
        f'        <div><h2 id="glance-title">At a glance</h2><dl class="glance">{glance}</dl></div>\n'
        f'        <div><h2>About this product</h2><p>{e(prod["about"])}</p>\n'
        f'          <h3 class="sub">Where to buy</h3>{where}</div>\n'
        '      </div>\n    </section>\n\n'
        + related
    )
    trail = [("Home", ""), ("Shop", "shop.html"), (prod["name"], path)]
    product_ld = {
        "@context": "https://schema.org", "@type": "Product", "name": prod["name"],
        "description": prod["answer"], "category": g["name"],
        "brand": {"@type": "Brand", "name": "Ruvoria"}, "url": f"{SITE}/{path}",
    }
    if prod["etsy"]:
        product_ld["sameAs"] = [prod["etsy"]]
    write(path, shell(1, title, desc, path, body, current="shop", jsonld=[breadcrumb_ld(trail), product_ld]))


def build_about():
    title = "About Ruvoria | Planners and Coloring Books on Etsy"
    desc = ("Ruvoria is an Etsy shop for digital planners and coloring books. Learn what the shop makes, "
            "how buying works, and where to find Ruvoria online.")
    check_len("about", title, desc)
    cards = ""
    for g in GROUPS:
        cards += (
            '          <li class="info-card">\n'
            f'            <h3>{e(g["name"])}</h3>\n'
            f'            <p>{e(g["blurb"])}.</p>\n'
            f'            <a href="shop.html#{g["id"]}">See {e(g["name"])}</a>\n'
            '          </li>\n'
        )
    body = (
        '    <section class="page-hero">\n      <div class="wrap">\n'
        f'        {crumbs(0, [("Home", "/"), ("About", None)])}\n'
        '        <span class="eyebrow">The shop</span>\n        <h1>About <span class="accent">Ruvoria</span></h1>\n'
        '        <p class="answer">Ruvoria is an Etsy shop that makes digital planners and coloring books. '
        'This website shows the collection and sends you to Etsy to buy.</p>\n'
        '      </div>\n    </section>\n\n'
        '    <section class="section section-tight" aria-labelledby="make-title">\n      <div class="wrap">\n'
        '        <div class="section-head"><h2 id="make-title">What Ruvoria <span class="accent">makes</span></h2>'
        '<p>Digital planners and coloring books, all sold on Etsy.</p></div>\n'
        f'        <ul class="info-grid">\n{cards}        </ul>\n'
        '      </div>\n    </section>\n\n'
        '    <section class="section band" aria-labelledby="buy-title">\n      <div class="wrap">\n'
        '        <div class="section-head"><h2 id="buy-title">How buying <span class="accent">works</span></h2>'
        '<p>This website is the showcase. Etsy handles the checkout.</p></div>\n'
        '        <ol class="steps">\n'
        '          <li><div><h3>Pick a product</h3><p>Browse the shop and find the planner or coloring pack you need.</p></div></li>\n'
        '          <li><div><h3>Open it on Etsy</h3><p>Press Buy on Etsy. The listing opens in the Ruvoria Etsy shop in a new tab.</p></div></li>\n'
        '          <li><div><h3>Check out on Etsy</h3><p>You pay on Etsy. Ruvoria does not take payments on this website.</p></div></li>\n'
        '        </ol>\n      </div>\n    </section>\n\n'
        '    <section class="section" aria-labelledby="find-title">\n      <div class="wrap">\n'
        '        <div class="section-head"><h2 id="find-title">Find Ruvoria <span class="accent">online</span></h2>'
        '<p>New planners and coloring packs appear on these channels.</p></div>\n'
        f'        {social_list()}\n'
        '      </div>\n    </section>'
    )
    trail = [("Home", ""), ("About", "about.html")]
    write("about.html", shell(0, title, desc, "about.html", body, current="about", jsonld=[breadcrumb_ld(trail)]))


def build_contact():
    title = "Contact Ruvoria | Etsy Shop and Social Channels"
    desc = ("Reach Ruvoria through the Etsy shop, YouTube, TikTok, Instagram, Facebook or Pinterest. "
            "Questions about an order go through Etsy.")
    check_len("contact", title, desc)
    tiles = "".join(
        f'<li><a href="{url}" {EXT}>{icon(ic)}<span>{"Etsy shop" if label == "Etsy" else label}</span></a></li>'
        for label, url, ic, line in SOCIALS
    )
    body = (
        '    <section class="page-hero">\n      <div class="wrap">\n'
        f'        {crumbs(0, [("Home", "/"), ("Contact", None)])}\n'
        '        <span class="eyebrow">Get in touch</span>\n        <h1>Contact <span class="accent">Ruvoria</span></h1>\n'
        '        <p class="answer">You can reach Ruvoria through the Etsy shop or on any channel below. '
        'Purchases happen on Etsy, so questions about an order go through your Etsy account.</p>\n'
        '      </div>\n    </section>\n\n'
        '    <section class="section section-tight" aria-labelledby="where-title">\n      <div class="wrap">\n'
        '        <div class="section-head"><h2 id="where-title">Where to <span class="accent">find Ruvoria</span></h2></div>\n'
        f'        <ul class="find">{tiles}</ul>\n'
        '      </div>\n    </section>\n'
        '    <!-- Contact form: Pending. Formspree form ID not set yet (see .env.example FORMSPREE_FORM_ID). -->'
    )
    trail = [("Home", ""), ("Contact", "contact.html")]
    write("contact.html", shell(0, title, desc, "contact.html", body, current="contact",
                                jsonld=[breadcrumb_ld(trail)]))


def build_legal():
    with open(os.path.join(ROOT, "data", "legal.json"), encoding="utf-8") as fh:
        legal = json.load(fh)
    updated = legal["updated"]
    for key, label, href in LEGAL:
        page = legal["pages"][key]
        title = f"{label} | Ruvoria"
        desc = page["desc"]
        check_len(key, title, desc)
        sections = "\n".join(
            f'        <h2>{e(h)}</h2>\n        {text}' for h, text in page["sections"]
        )
        body = (
            '    <section class="page-hero">\n      <div class="wrap">\n'
            f'        {crumbs(0, [("Home", "/"), (label, None)])}\n'
            '        <span class="eyebrow">Legal</span>\n'
            f'        <h1>{e(label.rpartition(" ")[0])} <span class="accent">{e(label.rpartition(" ")[2])}</span></h1>\n'
            f'        <p class="answer">{e(page["intro"])}</p>\n'
            '      </div>\n    </section>\n\n'
            '    <section class="section section-tight">\n      <div class="wrap prose legal">\n'
            f'        <p class="legal-updated">Last updated: {e(updated)}</p>\n'
            f'{sections}\n'
            '        <p class="legal-back"><a class="btn btn-secondary" href="/">Back to the homepage</a></p>\n'
            '      </div>\n    </section>'
        )
        trail = [("Home", ""), (label, href)]
        write(href, shell(0, title, desc, href, body, jsonld=[breadcrumb_ld(trail)]))


# ---------- homepage patch ----------
def patch_home():
    path = os.path.join(ROOT, "index.html")
    with open(path, encoding="utf-8") as fh:
        t = fh.read()
    t = re.sub(r'<nav id="drawer".*?</nav>', lambda m: drawer_html(0), t, count=1, flags=re.S)
    t = re.sub(r'<footer class="site-footer">.*?</footer>', lambda m: footer_html(0).lstrip(), t, count=1, flags=re.S)
    block = featured_block(0)
    t, n = re.subn(r"(<!-- build:products -->\n).*?(\n\s*<!-- /build:products -->)",
                   lambda m: m.group(1) + block + m.group(2), t, count=1, flags=re.S)
    if n != 1:
        raise SystemExit("index.html is missing the build:products markers")
    t, n = re.subn(r"(<!-- build:social -->\n\s*).*?(\n\s*<!-- /build:social -->)",
                   lambda m: m.group(1) + social_list() + m.group(2), t, count=1, flags=re.S)
    if n != 1:
        raise SystemExit("index.html is missing the build:social markers")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(t)


def build_sitemap():
    urls = [f"{SITE}/"]
    for key, href in (("shop", "shop.html"), ("about", "about.html"), ("contact", "contact.html")):
        if key in ENABLED:
            urls.append(f"{SITE}/{href}")
    if "product" in ENABLED:
        urls += [f'{SITE}/product/{p["slug"]}.html' for p in PRODUCTS]
    if "legal" in ENABLED:
        urls += [f"{SITE}/{href}" for _, _, href in LEGAL]
    body = "\n".join(f"  <url>\n    <loc>{u}</loc>\n  </url>" for u in urls)
    write("sitemap.xml",
          '<?xml version="1.0" encoding="UTF-8"?>\n'
          "<!-- Domain is Pending. Update the loc values once the domain is confirmed. -->\n"
          f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}\n</urlset>\n')


def main():
    patch_home()
    if "shop" in ENABLED:
        build_shop()
    if "product" in ENABLED:
        for p in PRODUCTS:
            build_product(p)
    if "about" in ENABLED:
        build_about()
    if "contact" in ENABLED:
        build_contact()
    if "legal" in ENABLED:
        build_legal()
    build_sitemap()
    print("built. enabled:", ", ".join(sorted(ENABLED)))


if __name__ == "__main__":
    sys.exit(main())
