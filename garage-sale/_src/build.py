#!/usr/bin/env python3
"""Writes the item pages, the LEGO group page and sitemap.xml from items.json.

Run it from anywhere:  python3 garage-sale/_src/build.py
Folders starting with "_" are not published by GitHub Pages, so this one stays private to the repo.
The two listing pages are edited by hand. This script only updates their date and stylesheet version.
"""
import hashlib, html, json, pathlib, re

UPDATED = "2026-12-04"  # shown on every page and in the sitemap, change it when the content changes

SRC = pathlib.Path(__file__).resolve().parent
OUT = SRC.parent
HOST = "https://www.x-labz.net"
BASE = "/garage-sale/"
LANGS = ("en", "hu")
ITEMS = json.loads((SRC / "items.json").read_text(encoding="utf-8"))
esc = html.escape

LEGO = {
    "keys": ["lego8046", "lego42022", "nxt"],
    "slug": {"en": "used-lego-technic-mindstorms-sets", "hu": "hasznalt-lego-technic-mindstorms-szettek"},
    "crumb": {"en": "LEGO sets", "hu": "LEGO szettek"},
    "title": {"en": "Used LEGO Technic & Mindstorms sets for sale in Hungary",
              "hu": "Használt LEGO Technic és Mindstorms szettek eladók Csömörön"},
    "h1": {"en": "Used LEGO Technic and Mindstorms sets for sale in Hungary",
           "hu": "Használt LEGO Technic és Mindstorms szettek eladók Csömörön"},
    "lead": {
        "en": "Three LEGO sets for sale in Csömör: Technic 8046 Helicopter, Technic 42022 Hot Rod and Mindstorms NXT 2.0. "
              "Prices start at {low}. Pick one up in person or get it by Foxpost.",
        "hu": "Három LEGO szett eladó Csömörön: Technic 8046 helikopter, Technic 42022 Hot Rod és Mindstorms NXT 2.0. "
              "Az árak {low}-tól indulnak. Személyesen átvehető, vagy Foxposttal küldöm.",
    },
    "meta": {
        "en": "Used, complete LEGO sets for sale in Csömör: Technic 8046 Helicopter, Technic 42022 Hot Rod, Mindstorms NXT 2.0. From {low}.",
        "hu": "Használt, hiánytalan LEGO szettek eladók Csömörön: Technic 8046 helikopter, Technic 42022 Hot Rod, Mindstorms NXT 2.0.",
    },
    "notes_h": {"en": "Buying a used LEGO set", "hu": "Használt LEGO szett vásárlása"},
    "notes": {
        "en": ["All three sets are very little used and complete (checked twice), with the original box and instructions. "
               "Every electronic part of the Mindstorms NXT 2.0 works.",
               "Message me on Facebook Marketplace from the listing linked on each set's page, and we agree on pickup or Foxpost.",
               "Pickup in Csömör is free. Foxpost postage is shown on each set, and I post it after payment. Sold as is, no returns."],
        "hu": ["Mindhárom szett nagyon keveset használt és hiánytalan (kétszer ellenőrizve), eredeti dobozzal és leírással. "
               "A Mindstorms NXT 2.0 minden elektronikus alkatrésze működik.",
               "Írjon a Marketplace-en a szett oldalán linkelt hirdetés alatt, és megbeszéljük az átvételt vagy a Foxpostot.",
               "A csömöri átvétel ingyenes. A Foxpost postaköltség minden szettnél látható, a csomagot fizetés után adom fel. "
               "Visszavétel nincs, a szettek a jelenlegi állapotukban kerülnek eladásra."],
    },
    "all": {"en": "Everything else for sale", "hu": "Minden más eladó termék"},
}

CONDITIONS = {
    "used_like_new": {"en": "Used, like new", "hu": "Használt, újszerű", "word": {"en": "Used", "hu": "Használt"}},
    "used_good": {"en": "Used, good condition", "hu": "Használt, jó állapotú", "word": {"en": "Used", "hu": "Használt"}},
    "new": {"en": "New", "hu": "Új", "word": {"en": "New", "hu": "Új"}},
}

TEXT = {
    "en": {
        "locale": "en_US", "home": "Garage Sale", "back": "All items", "more": "More items", "skip": "Skip to content",
        "crumbs": "Breadcrumb", "switch": "Magyar", "switch_aria": "Magyar nyelvű változat", "drop": "Price drop", "was": "was",
        "message": "Message me on Marketplace", "view": "View on Marketplace", "pickup_short": "Pickup or Foxpost",
        "sale": "{word} {label} for sale", "meta_end": "Pickup in Csömör or Foxpost.",
        "rows": ["Condition", "Brand", "Model", "Category", "Location", "Pickup", "Delivery", "Returns"],
        "location": "Csömör, Hungary", "pickup": "Free, in person, at a time we agree on",
        "delivery": "Foxpost to a parcel locker anywhere in Hungary, postage {fee}. I post it within 1 to 3 days after payment.",
        "returns": "None, sold as is",
        "foot": "Prices in Hungarian forint (HUF). Items are sold as is, no returns.", "updated": "Last updated",
    },
    "hu": {
        "locale": "hu_HU", "home": "Garázsvásár", "back": "Összes termék", "more": "További termékek", "skip": "Ugrás a tartalomhoz",
        "crumbs": "Morzsamenü", "switch": "English", "switch_aria": "English version", "drop": "Leárazva", "was": "korábban",
        "message": "Írjon nekem a Marketplace-en", "view": "Megnézem a Marketplace-en", "pickup_short": "Átvétel vagy Foxpost",
        "sale": "{word} {label} eladó", "meta_end": "Átvétel Csömörön vagy Foxpost.",
        "rows": ["Állapot", "Márka", "Típus", "Kategória", "Hely", "Átvétel", "Szállítás", "Visszavétel"],
        "location": "Csömör", "pickup": "Ingyenes, személyesen, egyeztetett időpontban",
        "delivery": "Foxpost csomagautomatába bárhová az országban, postaköltség {fee}. Fizetés után 1-3 napon belül feladom.",
        "returns": "Nincs, a termék a jelenlegi állapotában kerül eladásra",
        "foot": "Az árak forintban (HUF) értendők. A termékek a jelenlegi állapotukban kerülnek eladásra, visszavétel nincs.",
        "updated": "Utolsó frissítés",
    },
}

ANALYTICS = """  <!-- Google tag (gtag.js) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-0EM35VYM28"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){dataLayer.push(arguments);}
    gtag('js', new Date());
    gtag('config', 'G-0EM35VYM28');
  </script>"""

HOUSE = ('<svg width="32" height="32" viewBox="0 0 24 24" aria-hidden="true">'
         '<path d="M3 10 12 4l9 6M5 9v11h14V9M8 20v-7h8v7M8 16h8"/></svg>')
BOX_ICON = ('<svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true">'
            '<path d="M3 7l9-4 9 4-9 4-9-4z"/><path d="M3 7v10l9 4 9-4V7"/><path d="M12 11v10"/></svg>')
OUT_ICON = '<svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>'


def other(lang):
    return "hu" if lang == "en" else "en"


def home_path(lang):
    return BASE if lang == "en" else BASE + "hu/"


def item_path(item, lang):
    return f"{home_path(lang)}{item['slug'][lang]}/"


def lego_path(lang):
    return f"{home_path(lang)}{LEGO['slug'][lang]}/"


def money(lang, amount):
    if lang == "en":
        return f"{amount:,} Ft"
    return (f"{amount:,}".replace(",", " ") if amount >= 10000 else str(amount)) + " Ft"


def image(item, size=None):
    return f"{BASE}img/{item['key']}" + (f"-{size}.webp" if size else ".jpg")


def version(name):
    return hashlib.sha1((OUT / name).read_bytes()).hexdigest()[:8]


def meta_text(item, lang):
    """Lead sentence and price, plus the pickup line when it still fits a search snippet."""
    start = f"{item['lead'][lang]} {money(lang, item['price'])}."
    full = f"{start} {TEXT[lang]['meta_end']}"
    return full if len(full) <= 158 else start


def offer(item, lang):
    def days(low, high):
        return {"@type": "QuantitativeValue", "minValue": low, "maxValue": high, "unitCode": "DAY"}

    return {
        "@type": "Offer", "url": HOST + item_path(item, lang), "price": item["price"], "priceCurrency": "HUF",
        "availability": "https://schema.org/InStock",
        "itemCondition": "https://schema.org/" + ("NewCondition" if item["condition"] == "new" else "UsedCondition"),
        "hasMerchantReturnPolicy": {"@type": "MerchantReturnPolicy", "applicableCountry": "HU",
                                    "returnPolicyCategory": "https://schema.org/MerchantReturnNotPermitted"},
        "areaServed": {"@type": "Country", "name": "HU"},
        "availableDeliveryMethod": ["http://purl.org/goodrelations/v1#DeliveryModePickUp",
                                    "http://purl.org/goodrelations/v1#DeliveryModeMail"],
        "shippingDetails": {
            "@type": "OfferShippingDetails",
            "shippingRate": {"@type": "MonetaryAmount", "value": item["ship"], "currency": "HUF"},
            "shippingDestination": {"@type": "DefinedRegion", "addressCountry": "HU"},
            "deliveryTime": {"@type": "ShippingDeliveryTime", "handlingTime": days(1, 3), "transitTime": days(1, 3)},
        },
    }


def page(lang, *, paths, title, description, og_image, og_size, og_alt, data, styles, main_id, body):
    """The head, header and footer shared by item pages and the group page."""
    t = TEXT[lang]
    url = HOST + paths[lang]
    sheets = "\n".join(f'  <link rel="stylesheet" href="{BASE}{name}?v={version(name)}">' for name in styles)
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)} | x-labz</title>
  <meta name="description" content="{esc(description)}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <link rel="canonical" href="{url}">
  <link rel="alternate" hreflang="en" href="{HOST + paths['en']}">
  <link rel="alternate" hreflang="hu" href="{HOST + paths['hu']}">
  <link rel="alternate" hreflang="x-default" href="{HOST + paths['en']}">
  <meta name="theme-color" content="#F6F1E7">
  <meta name="format-detection" content="telephone=no">
  <link rel="icon" href="{BASE}favicon.ico" sizes="48x48">
  <link rel="icon" href="{BASE}favicon.svg" type="image/svg+xml">
  <link rel="icon" href="{BASE}icon-192.png" type="image/png" sizes="192x192">
  <link rel="apple-touch-icon" href="{BASE}img/touch-icon.png">

  <meta property="og:type" content="website">
  <meta property="og:site_name" content="x-labz.net">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:image" content="{HOST + og_image}">
  <meta property="og:image:width" content="{og_size[0]}">
  <meta property="og:image:height" content="{og_size[1]}">
  <meta property="og:image:alt" content="{esc(og_alt)}">
  <meta property="og:locale" content="{t['locale']}">
  <meta property="og:locale:alternate" content="{TEXT[other(lang)]['locale']}">
  <meta name="twitter:card" content="summary_large_image">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@700&display=swap">
{sheets}

  <script type="application/ld+json">
{json.dumps(data, ensure_ascii=False, indent=2)}
  </script>
{ANALYTICS}
</head>
<body>
  <a class="skip" href="#{main_id}">{t['skip']}</a>
  <div class="wrap">
    <header class="top">
      <p class="brand">
        {HOUSE}
        <a href="{home_path(lang)}" style="text-decoration:none;color:inherit">{t['home']}</a>
      </p>
      <nav aria-label="Language / Nyelv">
        <a class="lang" href="{paths[other(lang)]}" hreflang="{other(lang)}" lang="{other(lang)}" data-lang="{other(lang)}" aria-label="{t['switch_aria']}">{t['switch']}</a>
      </nav>
    </header>

{body}
    <footer class="foot">
      <p>{t['foot']}</p>
      <p>{t['updated']}: <time datetime="{UPDATED}">{UPDATED}</time></p>
    </footer>
  </div>
  <script>
    // remember the chosen language, the listing page redirects by it
    document.querySelector('.lang').addEventListener('click', function () {{
      try {{ localStorage.setItem('language', this.getAttribute('data-lang')); }} catch (e) {{}}
    }});
  </script>
</body>
</html>
"""


def item_page(item, lang):
    t = TEXT[lang]
    name = item["name"][lang]
    url = HOST + item_path(item, lang)
    heading = t["sale"].format(word=CONDITIONS[item["condition"]]["word"][lang], label=item["label"][lang])
    title = heading + ", Csömör"
    description = meta_text(item, lang)
    in_lego = item["key"] in LEGO["keys"]
    price = money(lang, item["price"])

    trail = [(t["home"], HOST + home_path(lang))]
    if in_lego:
        trail.append((LEGO["crumb"][lang], HOST + lego_path(lang)))
    trail.append((name, url))

    product = {"@type": "Product", "@id": url + "#product", "name": name, "description": item["lead"][lang],
               "image": [HOST + image(item)], "offers": offer(item, lang), "sameAs": item["mp"]}
    if item.get("brand"):
        product["brand"] = {"@type": "Brand", "name": item["brand"]}
    if item.get("mpn"):
        product["mpn"] = item["mpn"]
    data = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "description": description,
         "inLanguage": lang, "dateModified": UPDATED, "mainEntity": {"@id": url + "#product"},
         "breadcrumb": {"@id": url + "#breadcrumb"}},
        {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": n, "name": label, "item": link} for n, (label, link) in enumerate(trail, 1)]},
        product]}

    values = [CONDITIONS[item["condition"]][lang], item.get("brand"), item.get("mpn"), item["catlabel"][lang],
              t["location"], t["pickup"], t["delivery"].format(fee=money(lang, item["ship"])), t["returns"]]
    facts = "\n".join(f"          <div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>" for k, v in zip(t["rows"], values) if v)
    checks = "\n".join(f"            <li>{esc(line)}</li>" for line in item["facts"][lang])
    was = f' <s class="was"><span class="sr-only">{t["was"]} </span>{money(lang, item["was"])}</s>' if item.get("was") else ""
    badge = f'\n          <span class="badge">{t["drop"]}</span>' if item.get("was") else ""
    group = f'\n      <a href="{lego_path(lang)}">{LEGO["crumb"][lang]}</a> <span aria-hidden="true">/</span>' if in_lego else ""
    more = "\n".join(
        f'          <li><a href="{item_path(o, lang)}">{esc(o["name"][lang])} <span>{money(lang, o["price"])}</span></a></li>'
        for o in ITEMS if o is not item)

    body = f"""    <nav class="crumbs" aria-label="{t['crumbs']}">
      <a href="{home_path(lang)}">{t['home']}</a> <span aria-hidden="true">/</span>{group}
      <span aria-current="page">{esc(name)}</span>
    </nav>

    <main id="main">
      <article class="item">
        <div class="item-photo photo--{item['cat']}">
          <img src="{image(item, 1200)}" srcset="{image(item, 600)} 600w, {image(item, 1200)} 1200w" sizes="(max-width: 820px) 100vw, 560px" alt="{esc(item['alt'][lang])}" width="1200" height="1200" fetchpriority="high" decoding="async">{badge}
        </div>
        <div class="item-body">
          <p class="cat">{esc(item['catlabel'][lang])}</p>
          <h1>{esc(heading)}</h1>
          <p class="lead">{esc(item['lead'][lang])}</p>
          <ul class="checks">
{checks}
          </ul>
          <p class="prices"><span class="price">{price}</span>{was}</p>
          <div class="actions">
            <span class="bar-price" aria-hidden="true">{price}</span>
            <a class="btn btn--solid" href="{item['mp']}" target="_blank" rel="noopener">{t['message']} {OUT_ICON}</a>
            <a class="btn btn--line" href="{home_path(lang)}">{t['back']}</a>
          </div>
          <dl class="facts">
{facts}
          </dl>
        </div>
      </article>

      <section class="more" aria-labelledby="more-h">
        <h2 id="more-h">{t['more']}</h2>
        <ul>
{more}
        </ul>
      </section>
    </main>
"""
    return page(lang, paths={code: item_path(item, code) for code in LANGS}, title=title, description=description,
                og_image=image(item), og_size=(1200, 1200), og_alt=item["alt"][lang], data=data,
                styles=("style.css", "item.css"), main_id="main", body=body)


def card(item, lang):
    t = TEXT[lang]
    was = f' <s class="was"><span class="sr-only">{t["was"]} </span>{money(lang, item["was"])}</s>' if item.get("was") else ""
    badge = f'\n            <span class="badge">{t["drop"]}</span>' if item.get("was") else ""
    fee = f"+{item['ship']:,} Ft" if lang == "en" else f"+{item['ship']} Ft"
    return f"""        <li class="card" data-cat="{item['cat']}">
          <article>
            <div class="photo photo--{item['cat']}">
              <a class="photo-link" href="{item_path(item, lang)}" tabindex="-1" aria-hidden="true">
                <img src="{image(item, 600)}" srcset="{image(item, 600)} 600w, {image(item, 1200)} 1200w" sizes="(max-width: 640px) 50vw, (max-width: 1200px) 50vw, 380px" alt="{esc(item['alt'][lang])}" width="600" height="600" loading="lazy" decoding="async">
              </a>{badge}
            </div>
            <div class="body">
              <p class="cat">{esc(item['catlabel'][lang])}</p>
              <h2><a href="{item_path(item, lang)}">{esc(item['name'][lang])}</a></h2>
              <p class="desc">{esc(item['desc'][lang])}</p>
              <p class="ship ship--fox">{BOX_ICON}{t['pickup_short']}<span class="fee">{fee}</span></p>
              <p class="prices"><span class="price">{money(lang, item['price'])}</span>{was}</p>
              <a class="btn btn--line" href="{item['mp']}" target="_blank" rel="noopener"><span class="lbl-long">{t['view']}</span><span class="lbl-short" aria-hidden="true">Marketplace</span><span class="sr-only">: {esc(item['name'][lang])}</span>{OUT_ICON}</a>
            </div>
          </article>
        </li>"""


def lego_page(lang):
    t = TEXT[lang]
    url = HOST + lego_path(lang)
    items = [i for i in ITEMS if i["key"] in LEGO["keys"]]
    low = money(lang, min(i["price"] for i in items))
    title, h1 = LEGO["title"][lang], LEGO["h1"][lang]
    description = LEGO["meta"][lang].format(low=low)
    data = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url + "#webpage", "url": url, "name": title, "description": description,
         "inLanguage": lang, "dateModified": UPDATED, "mainEntity": {"@id": url + "#items"},
         "breadcrumb": {"@id": url + "#breadcrumb"}},
        {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": t["home"], "item": HOST + home_path(lang)},
            {"@type": "ListItem", "position": 2, "name": LEGO["crumb"][lang], "item": url}]},
        {"@type": "ItemList", "@id": url + "#items", "name": h1, "numberOfItems": len(items), "itemListElement": [
            {"@type": "ListItem", "position": n, "url": HOST + item_path(i, lang), "name": i["name"][lang]}
            for n, i in enumerate(items, 1)]}]}
    cards = "\n".join(card(i, lang) for i in items)
    notes = "\n".join(f"            <li>{esc(note)}</li>" for note in LEGO["notes"][lang])
    body = f"""    <main>
      <section class="hero hero--long">
        <div>
          <p class="kicker">{LEGO['crumb'][lang]}</p>
          <h1>{esc(h1)}</h1>
          <p class="lead">{esc(LEGO['lead'][lang].format(low=low))}</p>
        </div>
      </section>

      <ul class="grid" id="items">
{cards}
      </ul>

      <section class="how">
        <div>
          <h2>{LEGO['notes_h'][lang]}</h2>
          <ul class="opts">
{notes}
          </ul>
        </div>
        <a class="btn btn--solid" href="{home_path(lang)}">{LEGO['all'][lang]}</a>
      </section>
    </main>
"""
    return page(lang, paths={code: lego_path(code) for code in LANGS}, title=title, description=description,
                og_image=BASE + "img/og.jpg", og_size=(1200, 630), og_alt="LEGO Mindstorms NXT 2.0", data=data,
                styles=("style.css",), main_id="items", body=body)


def sitemap():
    pairs = [{code: home_path(code) for code in LANGS}, {code: lego_path(code) for code in LANGS}]
    pairs += [{code: item_path(i, code) for code in LANGS} for i in ITEMS]
    entries = []
    for pair in pairs:
        for lang in LANGS:
            links = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{code}" href="{HOST + pair[source]}"/>'
                            for code, source in (("en", "en"), ("hu", "hu"), ("x-default", "en")))
            entries.append(f"  <url>\n    <loc>{HOST + pair[lang]}</loc>\n    <lastmod>{UPDATED}</lastmod>{links}\n  </url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(entries) + "\n</urlset>\n")


def write(path, text):
    target = OUT / path.removeprefix(BASE)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(text.encode("utf-8"))


def update_listing(lang):
    """Refresh date and stylesheet version, and stop if a card no longer matches items.json."""
    path = OUT / ("index.html" if lang == "en" else "hu/index.html")
    text = path.read_bytes().decode("utf-8")
    cards = re.findall(r'<li class="card".*?</li>', text, flags=re.S)
    for item in ITEMS:
        link = f'href="{item["slug"][lang]}/"'
        price = f'<span class="price">{money(lang, item["price"])}</span>'
        if not any(link in c and price in c for c in cards):
            raise SystemExit(f"{path}: card for {item['key']} is missing or has another price than items.json")
    text, dates = re.subn(r'datetime="[0-9-]{10}">[0-9-]{10}', f'datetime="{UPDATED}">{UPDATED}', text)
    text, modified = re.subn(r'"dateModified": "[0-9-]{10}"', f'"dateModified": "{UPDATED}"', text)
    text, sheets = re.subn(r'style\.css\?v=[0-9a-f]+', "style.css?v=" + version("style.css"), text)
    if not (dates and modified and sheets):
        raise SystemExit(f"{path}: date or stylesheet link not found")
    path.write_bytes(text.encode("utf-8"))


def main():
    for lang in LANGS:
        update_listing(lang)
        for item in ITEMS:
            write(item_path(item, lang) + "index.html", item_page(item, lang))
        write(lego_path(lang) + "index.html", lego_page(lang))
    write(BASE + "sitemap.xml", sitemap())
    print(f"wrote {len(LANGS) * (len(ITEMS) + 1)} pages and sitemap.xml")


if __name__ == "__main__":
    main()
