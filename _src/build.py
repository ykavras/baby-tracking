#!/usr/bin/env python3
"""Landing page builder: _src/landing.html + _src/strings.json -> index.html (TR) and en/index.html (EN).

Each language lives at its own URL so Google indexes both (the old page switched language with JS).
Edit the template or strings, then run: python3 _src/build.py   (Jekyll skips _src/, so it is not published.)
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "_src"
STORE_IOS = "https://apps.apple.com/app/id6781867516"
STORE_PLAY = "https://play.google.com/store/apps/details?id=com.aibabytracking&referrer=utm_source%3Dwebsite"

TICK = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>')
TICK_BIG = TICK.replace('width="18" height="18"', 'width="22" height="22"').replace('stroke-width="2.4"', 'stroke-width="3"')
CHEVRON = TICK.replace('width="18" height="18"', 'width="20" height="20"').replace("M20 6 9 17l-5-5", "m9 6 6 6-6 6")

# Show rows: (strings prefix, screenshot), alternating sides.
ROWS = [("s1", "timer"), ("s2", "sleep-plan"), ("s3", "sounds"), ("s4", "solids"),
        ("s5", "allergens"), ("s6", "book", "book-section"), ("s7", "games")]


def stores(t):
    return f'''<div class="stores">
            <a class="store ios" href="{STORE_IOS}">
              <svg width="26" height="26" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.37 12.6c-.02-2.1 1.72-3.11 1.8-3.16-.98-1.43-2.5-1.63-3.04-1.65-1.29-.13-2.52.76-3.18.76-.66 0-1.67-.74-2.75-.72-1.41.02-2.72.82-3.45 2.09-1.47 2.55-.38 6.33 1.06 8.4.7 1.01 1.53 2.15 2.62 2.11 1.05-.04 1.45-.68 2.72-.68 1.27 0 1.63.68 2.74.66 1.13-.02 1.85-1.03 2.54-2.05.8-1.17 1.13-2.3 1.15-2.36-.03-.01-2.2-.85-2.21-3.37zM14.3 6.43c.58-.7.97-1.68.86-2.65-.83.03-1.84.55-2.44 1.25-.53.62-1 1.62-.88 2.57.93.07 1.88-.47 2.46-1.17z"/></svg>
              <span class="t"><small>{t["store.ios"]}</small><b>App Store</b></span>
            </a>
            <a class="store play" href="{STORE_PLAY.replace("&", "&amp;")}">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M5 2.8c-.3.2-.5.6-.5 1.1v16.2c0 .5.2.9.5 1.1L14 12 5 2.8zm10.1 10.3 2.3 2.3-10.6 6 8.3-8.3zm0-2.2L6.8 2.6l10.6 6-2.3 2.3zm3.6-1.1 2.6 1.5c.7.4.7 1.1 0 1.5l-2.6 1.5-2.5-2.5 2.5-2z"/></svg>
              <span class="t"><small>{t["store.play"]}</small><b>Google Play</b></span>
            </a>
          </div>'''


def second(t, k, back):
    """Optional second phone behind the first (e.g. a Premium book chapter next to the month page)."""
    if not back:
        return ""
    return (f'<div class="phone back"><img src="{t["base"]}assets/shots/{t["lang"]}-{back[0]}.webp" '
            f'alt="{t[f"{k}.alt2"]}" width="600" height="1304" loading="lazy" /></div>')


def rows(t):
    out = []
    for i, (k, shot, *back) in enumerate(ROWS):
        ticks = "".join(f'<li>{TICK_BIG}<span>{t[f"{k}.{x}"]}</span></li>' for x in "abc")
        more = f'<p class="more"><a href="{t["guide_href"]}">{t[f"{k}.more"]}</a></p>' if f"{k}.more" in t else ""
        out.append(f'''<div class="row{" rev" if i % 2 else ""}">
          <div class="txt">
            <p class="kicker">{t[f"{k}.k"]}</p>
            <h2>{t[f"{k}.t"]}</h2>
            <ul class="ticks">{ticks}</ul>{more}
          </div>
          <div class="shot{" duo" if back else ""}">{second(t, k, back)}<div class="phone"><img src="{t["base"]}assets/shots/{t["lang"]}-{shot}.webp" alt="{t[f"{k}.alt"]}" width="600" height="1304" loading="lazy" /></div></div>
        </div>''')
    return "\n        ".join(out)


def ask(t):
    """Assistant section: the sample questions, and one sample chat per question (home.js switches them)."""
    qs = "".join(f'<button type="button" aria-pressed="{"false" if i else "true"}">{q}{CHEVRON}</button>'
                 for i, (q, *_) in enumerate(t["ask"]))
    chats = "".join(f'''
              <div class="qa"{" hidden" if i else ""}>
                <p class="q">{q}</p>
                <div class="a">{"".join(f"<p>{p}</p>" for p in answer)}</div>
                <span class="go"><img src="{t["base"]}assets/assistant/{module}.webp" alt="" width="36" height="36" loading="lazy" />{opens}</span>
              </div>''' for i, (q, answer, module, opens) in enumerate(t["ask"]))
    return {"ask_qs": qs, "ask_chats": chats}


def faq_html(t):
    return "\n        ".join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in t["faq"])


def jsonld(t):
    app = {
        "@type": "MobileApplication",
        "name": "Bebeğim – Baby Tracker",
        "alternateName": "Bebeğim",
        "url": t["url"],
        "description": t["desc"],
        "operatingSystem": "iOS, Android",
        "applicationCategory": "HealthApplication",
        "inLanguage": ["tr", "en", "de", "az", "ru", "ar"],
        "image": "https://babytrackerdaily.com/assets/icon.png",
        "screenshot": [f"https://babytrackerdaily.com/assets/shots/{t['lang']}-{s}.webp"
                       for s in ("hub", "sleep-plan", "solids", "book", "games")],
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "downloadUrl": [STORE_IOS, "https://play.google.com/store/apps/details?id=com.aibabytracking"],
        "publisher": {"@id": "https://babytrackerdaily.com/#org"},
    }
    org = {
        "@type": "Organization",
        "@id": "https://babytrackerdaily.com/#org",
        "name": "Albert Medya Yazılım ve Dijital Yayıncılık Hizmetleri A.Ş.",
        "email": "support@albertsoftware.com",
        "sameAs": ["https://www.instagram.com/babytracker.co/", "https://www.instagram.com/babytracker_app/",
                   STORE_IOS, "https://play.google.com/store/apps/details?id=com.aibabytracking"],
    }
    faq = {
        "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                       for q, a in t["faq"]],
    }
    data = {"@context": "https://schema.org", "@graph": [org, app, faq]}
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def build(t):
    page = (SRC / "landing.html").read_text()
    extra = {
        "stores": stores(t), "tick": TICK, "rows": rows(t), "faq_html": faq_html(t), "jsonld": jsonld(t), **ask(t),
        "cur_tr": 'aria-current="page"' if t["lang"] == "tr" else "",
        "cur_en": 'aria-current="page"' if t["lang"] == "en" else "",
    }
    values = {**{k: v for k, v in t.items() if isinstance(v, str)}, **extra}
    page = re.sub(r"\{\{([\w.\-]+)\}\}", lambda m: values[m.group(1)], page)  # KeyError = missing string
    out = ROOT / ("index.html" if t["lang"] == "tr" else "en/index.html")
    out.parent.mkdir(exist_ok=True)
    out.write_text(page)
    print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    strings = json.loads((SRC / "strings.json").read_text())
    for lang in ("tr", "en"):
        build(strings[lang])
