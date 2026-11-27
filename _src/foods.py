#!/usr/bin/env python3
"""Solids guide pages from the app's free food content (TR: ek-gida/, EN: en/solids/).

Source: ai-baby-tracker/lib/solids/content (core.json + <lang>.json + sources.json) and the app's own labels
(lib/i18n/locales/<lang>/solids.json). Only free in-app content is published: food pages, never Premium
recipes/plan/shopping list. Run: python3 _src/foods.py  (then python3 _src/build.py for the landing).
"""
import html
import json
import re
import shutil

from build import stores  # same store buttons as the landing page
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT.parent / "ai-baby-tracker"
CONTENT = APP / "lib/solids/content"
SITE = "https://ykavras.github.io/baby-tracking/"
STORE_IOS = "https://apps.apple.com/app/id6781867516"
TODAY = date.today().isoformat()
BANDS = ["6-8", "9-11", "12+"]
CATS = ["vegetable", "fruit", "grain", "protein", "legume", "dairy", "fish", "nut_seed", "spice_herb", "other"]
E = html.escape

L = {
    "tr": {
        "dir": "ek-gida", "locale": "tr_TR",
        "title": lambda n: f"Bebeklere {n} ne zaman verilir? Nasıl hazırlanır?",
        "title_no": lambda n: f"Bebeklere {n} verilir mi?",
        "from": "{}. aydan itibaren", "age": "Kaçıncı aydan", "no": "Bebeklik ve küçük çocuklukta önerilmez",
        "answer": lambda n, m: f"{n}, bebeklere {m}. aydan itibaren verilebilir.",
        "prep": "Yaşa göre nasıl hazırlanır?", "safety": "Güvenlik", "choke": "Boğulma riski",
        "high": "Yüksek", "cut": "Kesime bağlı", "low": "Düşük", "allergen": "Alerjen", "iron": "Demir kaynağı",
        "nutrients": "Ne kazandırır?", "storage": "Saklama", "store_line": "Buzdolabında {} gün, dondurucuda {} ay saklanır.", "fridge_line": "Buzdolabında {} gün saklanır.",
        "warnings": "Dikkat", "sources": "Kaynaklar", "related": "Aynı gruptan besinler",
        "crumb_home": "Bebeğim", "crumb_guide": "Ek gıda rehberi",
        "cta_t": "Ek gıdayı Bebeğim'de takip edin", "cta_d": "Denediği besinleri, sevip sevmediğini, tepkileri ve 9 alerjeni tek yerde görün. 240'tan fazla besin rehberi uygulamada ücretsiz.",
        "store_ios": "App Store'dan", "store_play": "Google Play'den",
        "disclaimer": "Bu sayfa bilgilendirme amaçlıdır ve tıbbi tavsiye yerine geçmez. Bebeğinizin beslenmesiyle ilgili kararları doktorunuzla birlikte verin.",
        "updated": "Güncelleme", "theme": ["Tema", "Sistem", "Açık", "Koyu"],
        "idx_title": "Ek gıda rehberi: Bebeklere hangi besin ne zaman verilir?",
        "idx_h1": "Ek gıda rehberi",
        "idx_lead": "Bebeklere {} besin ne zaman ve nasıl verilir? Her besin için kaçıncı aydan verilebileceği, yaşa göre hazırlama şekli, boğulma riski ve alerjen bilgisi. İçerik Bebeğim uygulamasındaki ek gıda rehberinden alınmıştır.",
        "idx_desc": "Bebeklere {} besin ne zaman ve nasıl verilir: yaşa göre hazırlama, boğulma riski ve alerjen bilgisi. Muzdan yumurtaya, bamyadan mercimeğe ek gıda rehberi.",
        "search": "Besin ara", "search_ph": "Örneğin muz, yumurta, bamya", "none": "Bulunamadı",
        "month_short": "{} ay+", "no_short": "Önerilmez",
    },
    "en": {
        "dir": "en/solids", "locale": "en_US",
        "title": lambda n: f"When can babies eat {n}? How to serve it by age",
        "title_no": lambda n: f"Can babies eat {n}?",
        "from": "From {} months", "age": "From what age", "no": "Not advised in infancy and early childhood",
        "answer": lambda n, m: f"{n} can be offered to babies from {m} months.",
        "prep": "How to prepare it by age", "safety": "Safety", "choke": "Choking risk",
        "high": "High", "cut": "Depends on the cut", "low": "Low", "allergen": "Allergen", "iron": "Iron source",
        "nutrients": "What it brings", "storage": "Storage", "store_line": "Keeps {} days in the fridge, {} months in the freezer.", "fridge_line": "Keeps {} days in the fridge.",
        "warnings": "Watch out", "sources": "Sources", "related": "More foods from this group",
        "crumb_home": "Bebeğim", "crumb_guide": "Starting solids guide",
        "cta_t": "Track starting solids in Bebeğim", "cta_d": "See tried foods, likes, reactions and the 9 common allergens in one place. The 240+ food guide is free in the app.",
        "store_ios": "Download on the", "store_play": "Get it on",
        "disclaimer": "This page is for information only and is not medical advice. Make decisions about your baby's feeding together with your doctor.",
        "updated": "Updated", "theme": ["Theme", "System", "Light", "Dark"],
        "idx_title": "Starting solids guide: when can babies eat each food?",
        "idx_h1": "Starting solids guide",
        "idx_lead": "When and how can babies eat {} foods? For each food: the earliest age, how to prepare it by age, choking risk and allergens. The content comes from the solids guide in the Bebeğim app.",
        "idx_desc": "When and how to give babies {} foods: preparation by age, choking risk and allergen notes. A starting solids guide from banana and egg to okra and lentils.",
        "search": "Search foods", "search_ph": "e.g. banana, egg, okra", "none": "No match",
        "month_short": "{} mo+", "no_short": "Not advised",
    },
}

TR_MAP = str.maketrans("çğıöşüÇĞİÖŞÜâîû", "cgiosucgiosuaiu")


def slugify(s):
    s = s.translate(TR_MAP).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def lower(s, lang):
    """Sentence-internal food name: lower-case the first letter only (keeps proper parts), Turkish-aware."""
    if not s:
        return s
    first = s[0]
    if lang == "tr":
        first = {"I": "ı", "İ": "i"}.get(first, first.lower())
    else:
        first = first.lower()
    return first + s[1:]


def fold(s, lang):
    """Lower-case for the index search, Turkish-aware (İ→i, I→ı) to match JS toLocaleLowerCase('tr')."""
    if lang == "tr":
        s = s.replace("İ", "i").replace("I", "ı")
    return s.lower()


def load(lang):
    core = json.loads((CONTENT / "core.json").read_text())
    text = json.loads((CONTENT / f"{lang}.json").read_text())["foods"]
    labels = json.loads((APP / f"lib/i18n/locales/{lang}/solids.json").read_text())
    foods = []
    for c in core:
        t = text.get(c["id"])
        if not t:
            continue
        early = c["earliestMonths"]
        if early is not None:
            early = max(early, (c.get("localEarliest") or {}).get(lang, 0))
        foods.append({**c, **t, "from": early})
    return foods, labels


def assign_slugs(foods):
    seen = {}
    for f in foods:
        s = slugify(f["name"]) or f["id"].replace("_", "-")
        if s in seen:
            s = f"{s}-{f['id'].replace('_', '-')}"
        seen[s] = True
        f["slug"] = s


def head(lang, title, desc, url, alt_url, og_image, jsonld, base):
    ld = json.dumps(jsonld, ensure_ascii=False).replace("</", "<\\/")
    return f'''<!doctype html>
<html lang="{lang}" data-theme="system">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{E(title)}</title>
  <meta name="description" content="{E(desc)}" />
  <meta name="theme-color" content="#16181D" />
  <link rel="canonical" href="{url}" />
  <link rel="alternate" hreflang="{lang}" href="{url}" />
  <link rel="alternate" hreflang="{'en' if lang == 'tr' else 'tr'}" href="{alt_url}" />
  <link rel="alternate" hreflang="x-default" href="{url if lang == 'en' else alt_url}" />
  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="Bebeğim – Baby Tracker" />
  <meta property="og:url" content="{url}" />
  <meta property="og:title" content="{E(title)}" />
  <meta property="og:description" content="{E(desc)}" />
  <meta property="og:image" content="{og_image}" />
  <meta property="og:locale" content="{L[lang]['locale']}" />
  <meta name="twitter:card" content="summary" />
  <meta name="apple-itunes-app" content="app-id=6781867516" />
  <link rel="icon" href="{base}assets/icon.png" />
  <script>(function(){{var d=document.documentElement,t;try{{t=localStorage.getItem('theme')}}catch(e){{}}d.dataset.theme=t==='light'||t==='dark'?t:'system'}})();</script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Red+Hat+Display:wght@400;600;700;800&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="{base}assets/home.css" />
  <link rel="stylesheet" href="{base}assets/guide.css" />
  <script type="application/ld+json">{ld}</script>
</head>'''


def topbar(lang, base, home, tr_url, en_url):
    t = L[lang]["theme"]
    cur = lambda x: ' aria-current="page"' if x == lang else ""
    return f'''<body>
  <header class="top">
    <div class="wrap">
      <a class="brand" href="{home}"><img src="{base}assets/icon.png" alt="" width="38" height="38" /><span>Bebeğim</span></a>
      <div class="controls">
        <div class="seg" role="group" aria-label="Language / Dil">
          <a href="{tr_url}" hreflang="tr" lang="tr"{cur("tr")}>TR</a>
          <a href="{en_url}" hreflang="en" lang="en"{cur("en")}>EN</a>
        </div>
        <div class="seg" role="group" aria-label="{t[0]}">
          <button type="button" data-theme-set="system" aria-label="{t[1]}"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/></svg></button>
          <button type="button" data-theme-set="light" aria-label="{t[2]}"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>
          <button type="button" data-theme-set="dark" aria-label="{t[3]}"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button>
        </div>
      </div>
    </div>
  </header>'''


def cta(lang):
    x = L[lang]
    return f'''<aside class="g-cta">
          <div><h2>{x["cta_t"]}</h2><p>{x["cta_d"]}</p></div>
          {stores({"store.ios": x["store_ios"], "store.play": x["store_play"]})}
        </aside>'''


def footer(lang, base):
    x = L[lang]
    return f'''  <footer>
    <div class="wrap">
      <p>{x["disclaimer"]}</p>
      <nav class="links" aria-label="Legal">
        <a href="{base}privacy.html">{"Gizlilik Politikası" if lang == "tr" else "Privacy Policy"}</a>
        <a href="{base}terms.html">{"Kullanım Koşulları" if lang == "tr" else "Terms of Use"}</a>
      </nav>
    </div>
  </footer>
  <script src="{base}assets/theme.js"></script>
</body>
</html>
'''


def food_page(lang, f, other, foods, labels, sources):
    x = L[lang]
    sol = labels
    name, lname = f["name"], lower(f["name"], lang)
    base = "../../" if lang == "tr" else "../../../"
    url = f"{SITE}{x['dir']}/{f['slug']}/"
    alt_url = f"{SITE}{L['en' if lang == 'tr' else 'tr']['dir']}/{other['slug']}/"
    title = (x["title"] if f["from"] is not None else x["title_no"])(lname)
    answer = x["answer"](name, f["from"]) if f["from"] is not None else (f.get("notRecommendedText") or x["no"])
    desc = (answer + " " + f["summary"])[:300]
    desc = desc if len(desc) <= 158 else desc[:155].rsplit(" ", 1)[0] + "…"
    img = f"{SITE}assets/foods/{f['id']}.webp"
    guide_url = f"{SITE}{x['dir']}/"
    home_url = SITE if lang == "tr" else SITE + "en/"
    allergens = [sol["common"]["allergen"][a] for a in f["allergens"] if a in sol["common"]["allergen"]]
    nutrients = [sol["foods"]["nutrient"].get(n) for n in f["nutrients"] if sol["foods"]["nutrient"].get(n)]
    warns = [sol["foods"]["warning"].get(w) for w in f["warnings"] if sol["foods"]["warning"].get(w)]
    # Sources a TR/EN reader can use (WHO, US, UK, EU, TR); other countries' guides only if nothing else is left.
    keep = ("WHO", "US-", "UK-", "EU-", "EMA", "RCH") + (("TR-",) if lang == "tr" else ())
    ids = [s for s in f["sources"] if s in sources]
    srcs = [sources[s] for s in ids if s.startswith(keep)] or [sources[s] for s in ids]

    facts = [(x["age"], x["from"].format(f["from"]) if f["from"] is not None else x["no_short"])]
    facts.append((x["choke"], {"high": x["high"], "medium": x["cut"]}.get(f["choking"], x["low"])))
    if allergens:
        facts.append((x["allergen"], ", ".join(allergens)))
    if f["ironRich"]:
        facts.append((x["iron"], "✓"))
    facts_html = "".join(f"<div><dt>{E(k)}</dt><dd>{E(v)}</dd></div>" for k, v in facts)

    prep = []
    for b in BANDS:
        rows = [(sol["common"]["format"][fmt], f["serving"][b][fmt]) for fmt in ("puree", "finger") if f["serving"][b].get(fmt)]
        if rows:
            items = "".join(f"<li><b>{E(k)}:</b> {E(v)}</li>" for k, v in rows)
            prep.append(f'<div class="g-band"><h3>{E(sol["common"]["band"][b])}</h3><ul>{items}</ul></div>')
    prep_html = f'<section><h2>{x["prep"]}</h2>{"".join(prep)}</section>' if prep and f["from"] is not None else ""

    safety = [f"<p>{E(f['safety'])}</p>"]
    if f["choking"] != "low":
        safety.append(f"<p>{E(sol['food2']['chokingLine'])}</p>")
    for extra in (f.get("allergenTip"), f.get("localNote"), f.get("notRecommendedText") if f["from"] is not None else None):
        if extra:
            safety.append(f"<p>{E(extra)}</p>")
    if warns:
        safety.append(f'<p class="g-chips"><b>{x["warnings"]}:</b> ' + "".join(f"<span>{E(w)}</span>" for w in warns) + "</p>")

    extra_sections = ""
    if nutrients:
        extra_sections += f'<section><h2>{x["nutrients"]}</h2><p class="g-chips">' + "".join(f"<span>{E(n)}</span>" for n in nutrients) + "</p></section>"
    st = f.get("storage") or {}
    if st.get("fridgeDays"):
        line = x["store_line"].format(st["fridgeDays"], st["freezerMonths"]) if st.get("freezerMonths") else x["fridge_line"].format(st["fridgeDays"])
        extra_sections += f'<section><h2>{x["storage"]}</h2><p>{E(line)}</p></section>'
    if srcs:
        extra_sections += f'<section class="g-src"><h2>{x["sources"]}</h2><ul>' + "".join(
            f'<li><a href="{E(s["url"])}" rel="noopener" target="_blank">{E(s["title"])}</a> · {E(s["publisher"])}</li>' for s in srcs) + "</ul></section>"

    related = [r for r in foods if r["category"] == f["category"] and r["id"] != f["id"]][:8]
    rel_html = "".join(
        f'<li><a href="../{r["slug"]}/"><img src="{base}assets/foods/{r["id"]}.webp" alt="" width="48" height="48" loading="lazy" /><span>{E(r["name"])}</span></a></li>'
        for r in related)

    jsonld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": title, "description": desc, "inLanguage": lang, "image": img,
         "dateModified": TODAY, "mainEntityOfPage": url,
         "author": {"@type": "Organization", "name": "Bebeğim – Baby Tracker", "url": home_url},
         "publisher": {"@type": "Organization", "name": "Albert Medya Yazılım ve Dijital Yayıncılık Hizmetleri A.Ş.",
                       "logo": {"@type": "ImageObject", "url": SITE + "assets/icon.png"}},
         "citation": [s["url"] for s in srcs]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": x["crumb_home"], "item": home_url},
            {"@type": "ListItem", "position": 2, "name": x["crumb_guide"], "item": guide_url},
            {"@type": "ListItem", "position": 3, "name": name, "item": url}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": title.split("?")[0] + "?",
                                             "acceptedAnswer": {"@type": "Answer", "text": answer}}]},
    ]}
    tr_url = "./" if lang == "tr" else f"{base}{L['tr']['dir']}/{other['slug']}/"
    en_url = "./" if lang == "en" else f"{base}{L['en']['dir']}/{other['slug']}/"
    return head(lang, f"{title} | Bebeğim", desc, url, alt_url, img, jsonld, base) + topbar(lang, base, home_url, tr_url, en_url) + f'''
  <main class="guide">
    <div class="wrap">
      <nav class="crumbs" aria-label="Breadcrumb"><a href="{home_url}">{x["crumb_home"]}</a> › <a href="../">{x["crumb_guide"]}</a> › <span>{E(name)}</span></nav>
      <article>
        <header class="g-head">
          <img src="{base}assets/foods/{f["id"]}.webp" alt="{E(name)}" width="160" height="160" />
          <div>
            <p class="kicker">{E(sol["foods2"]["cat"][f["category"]])}</p>
            <h1>{E(title)}</h1>
            <p class="g-answer">{E(answer)}</p>
          </div>
        </header>
        <dl class="g-facts">{facts_html}</dl>
        <p class="g-lead">{E(f["summary"])}</p>
        {prep_html}
        <section><h2>{x["safety"]}</h2>{"".join(safety)}</section>
        {extra_sections}
        {cta(lang)}
        <section><h2>{x["related"]}</h2><ul class="g-rel">{rel_html}</ul></section>
        <p class="g-upd">{x["updated"]}: {TODAY}</p>
      </article>
    </div>
  </main>
''' + footer(lang, base)


def index_page(lang, foods, labels):
    x = L[lang]
    base = "../" if lang == "tr" else "../../"
    url = f"{SITE}{x['dir']}/"
    alt_url = f"{SITE}{L['en' if lang == 'tr' else 'tr']['dir']}/"
    home_url = SITE if lang == "tr" else SITE + "en/"
    n = len(foods)
    groups = []
    for c in CATS:
        items = sorted([f for f in foods if f["category"] == c], key=lambda f: (f["from"] is None, slugify(f["name"])))
        if not items:
            continue
        lis = "".join(
            f'<li data-q="{E(fold(" ".join([f["name"], *f["aliases"]]), lang))}"><a href="{f["slug"]}/"><img src="{base}assets/foods/{f["id"]}.webp" alt="" width="48" height="48" loading="lazy" />'
            f'<span>{E(f["name"])}<small>{x["month_short"].format(f["from"]) if f["from"] is not None else x["no_short"]}</small></span></a></li>'
            for f in items)
        groups.append(f'<section class="g-cat"><h2>{E(labels["foods2"]["cat"][c])}</h2><ul class="g-rel">{lis}</ul></section>')
    jsonld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": x["idx_title"], "url": url, "inLanguage": lang,
         "description": x["idx_desc"].format(n)},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": x["crumb_home"], "item": home_url},
            {"@type": "ListItem", "position": 2, "name": x["crumb_guide"], "item": url}]},
    ]}
    tr_url = "./" if lang == "tr" else f"{base}{L['tr']['dir']}/"
    en_url = "./" if lang == "en" else f"{base}{L['en']['dir']}/"
    og = SITE + f"assets/og-{lang}.jpg"
    return head(lang, f"{x['idx_title']} | Bebeğim", x["idx_desc"].format(n), url, alt_url, og, jsonld, base).replace(
        'content="article"', 'content="website"') + topbar(lang, base, home_url, tr_url, en_url) + f'''
  <main class="guide">
    <div class="wrap">
      <nav class="crumbs" aria-label="Breadcrumb"><a href="{home_url}">{x["crumb_home"]}</a> › <span>{x["crumb_guide"]}</span></nav>
      <h1>{x["idx_h1"]}</h1>
      <p class="g-lead">{x["idx_lead"].format(n)}</p>
      <label class="g-search"><span class="sr">{x["search"]}</span><input type="search" placeholder="{x["search_ph"]}" autocomplete="off" /></label>
      <p class="g-none" hidden>{x["none"]}</p>
      {"".join(groups)}
      {cta(lang)}
    </div>
  </main>
  <script>
    (function () {{
      var input = document.querySelector('.g-search input'), none = document.querySelector('.g-none');
      input.addEventListener('input', function () {{
        var q = input.value.trim().toLocaleLowerCase('{lang}'), any = false;
        document.querySelectorAll('.g-cat').forEach(function (s) {{
          var shown = 0;
          s.querySelectorAll('li').forEach(function (li) {{ var ok = !q || li.dataset.q.indexOf(q) > -1; li.hidden = !ok; if (ok) shown++; }});
          s.hidden = !shown; any = any || shown > 0;
        }});
        none.hidden = any;
      }});
    }})();
  </script>
''' + footer(lang, base)


def main():
    sources = json.loads((CONTENT / "sources.json").read_text())
    data = {lang: load(lang) for lang in ("tr", "en")}
    for lang in data:
        assign_slugs(data[lang][0])
    by_id = {lang: {f["id"]: f for f in data[lang][0]} for lang in data}

    img_dir = ROOT / "assets/foods"
    img_dir.mkdir(parents=True, exist_ok=True)
    for f in data["tr"][0]:
        src = APP / "assets/images/foods" / f"{f['id']}.webp"
        if src.exists():
            shutil.copyfile(src, img_dir / src.name)

    urls = []
    for lang, (foods, labels) in data.items():
        other_lang = "en" if lang == "tr" else "tr"
        out_root = ROOT / L[lang]["dir"]
        if out_root.exists():
            shutil.rmtree(out_root)  # generated output only; a renamed food must not leave an old page behind
        for f in foods:
            other = by_id[other_lang][f["id"]]
            page = food_page(lang, f, other, foods, labels, sources)
            p = out_root / f["slug"] / "index.html"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(page)
            urls.append((lang, f["id"], f"{SITE}{L[lang]['dir']}/{f['slug']}/"))
        (out_root / "index.html").write_text(index_page(lang, foods, labels))
        print(lang, len(foods), "pages")

    # sitemap: landing + guide indexes + every food, with hreflang pairs.
    pairs = {}
    for lang, fid, u in urls:
        pairs.setdefault(fid, {})[lang] = u
    groups = [{"tr": SITE, "en": SITE + "en/"},
              {"tr": f"{SITE}{L['tr']['dir']}/", "en": f"{SITE}{L['en']['dir']}/"}] + list(pairs.values())
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for g in groups:
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{u}" />' for l, u in g.items())
        alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{g["en"]}" />'
        for u in g.values():
            out.append(f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod>{alts}</url>")
    for page in ("privacy.html", "terms.html"):
        out.append(f"  <url><loc>{SITE}{page}</loc></url>")
    out.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(out) + "\n")
    print("sitemap", len(out) - 3, "urls")


if __name__ == "__main__":
    main()
