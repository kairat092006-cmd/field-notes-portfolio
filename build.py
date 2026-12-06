"""Generate the localized HTML pages using only Python's standard library."""
from html import escape as e
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
CONTENT = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))
IDS = ("home", "education", "learning", "interests", "projects", "future", "contact")
LANGS = {"en": ("EN", "English"), "ru": ("RU", "Русский"), "kk": ("KK", "Қазақша"), "de": ("DE", "Deutsch")}
PROFILE = "https://github.com/kairat092006-cmd"

def validate_content(content):
    if set(content) != set(LANGS):
        raise ValueError("content.json must contain exactly EN, RU, KK and DE.")
    expected = set(content["en"]) - {"details"}
    for locale, values in content.items():
        if set(values) - {"details"} != expected:
            raise ValueError(f"{locale}: translation keys differ from English.")
        for field, n in {"nav": len(IDS), "titles": len(IDS)-1, "sectionKickers": len(IDS)-1}.items():
            items = values.get(field)
            if not isinstance(items, list) or len(items) != n or any(not isinstance(item, str) or not item.strip() for item in items):
                raise ValueError(f"{locale}: {field} requires {n} nonempty labels.")
        if len(values.get("studentArtWorks", [])) != 4 or any(
            len(item) != 4 or any(not isinstance(field, str) or not field.strip() for field in item)
            for item in values["studentArtWorks"]
        ):
            raise ValueError(f"{locale}: gallery requires four titles, captions, alt texts and close readings.")
        if "details" in values:
            details = values["details"]
            if not isinstance(details, dict) or set(details) != set(IDS):
                raise ValueError(f"{locale}: details must cover exactly the seven routes.")
            for section_id, pairs in details.items():
                if (
                    not isinstance(pairs, list) or len(pairs) != 2
                    or any(
                        not isinstance(pair, list) or len(pair) != 2
                        or any(not isinstance(value, str) or not value.strip() for value in pair)
                        for pair in pairs
                    )
                ):
                    raise ValueError(f"{locale}/{section_id}: details requires two nonempty heading/prose pairs.")

def route_name(section_id):
    return ("index" if section_id == "home" else section_id) + ".html"

def locale_path(source, target, section_id):
    if source == target:
        return "./" + route_name(section_id)
    return ("../" if source != "en" else "./") + (target + "/" if target != "en" else "") + route_name(section_id)

def cards(rows, project=False):
    def card(number, row):
        title, *rest = row
        note = f'<p class="eyebrow card-kicker">{e(rest[0])}</p>' if project else ""
        return f'<article class="card"><span class="index" aria-hidden="true">{number:02}</span>{note}<h2>{e(title)}</h2><p>{e(rest[-1])}</p></article>'
    return "".join(card(number, row) for number, row in enumerate(rows, 1))

def page(lang, data, route):
    route_index = IDS.index(route)
    path_to_root = "../" if lang != "en" else "./"
    d = lambda key: e(data[key])
    current = ' aria-current="page"'
    nav = "".join(f'<a href="./{route_name(key)}"{current if key == route else ""}>{e(label)}</a>' for key, label in zip(IDS, data["nav"]))
    switches = "".join(f'<a href="{locale_path(lang, key, route)}" lang="{key}" hreflang="{key}" aria-label="{e(label)}"{current if key == lang else ""}>{short}</a>' for key, (short, label) in LANGS.items())
    alternate = "\n".join(f'<link rel="alternate" hreflang="{key}" href="{locale_path(lang, key, route)}">' for key in LANGS)
    def extra_notes(section_id):
        notes = data.get("details", {}).get(section_id, [])
        items = [f'<article class="note"><h2>{e(heading)}</h2><p>{e(prose)}</p></article>' for heading, prose in notes]
        return '<div class="notes">' + "".join(items) + '</div>' if items else ""
    education = "".join(f'<div><dt>{e(title)}</dt><dd>{e(value if value is not None else data["educationOmitted"])}</dd></div>' for title, value in data["educationDetails"])
    def section(index, material):
        section_id = IDS[index + 1]
        return f'''<section class="section" id="{section_id}" aria-labelledby="{section_id}-title">
          <div class="section-label"><span class="index">0{index + 1} /</span><p class="eyebrow">{e(data["sectionKickers"][index])}</p></div>
          <h1 class="page-title" id="{section_id}-title">{e(data["titles"][index])}</h1>{material}{extra_notes(section_id)}
        </section>'''
    art_files = ("kairat-artwork.webp","kairat-artwork-02.webp","kairat-artwork-03.webp","kairat-artwork-04.webp")
    slides = "".join(f"""<figure class="student-art" data-gallery-slide>
      <img src="{path_to_root}assets/{file}" width="1000" height="1524" loading="lazy" decoding="async" alt="{e(alt)}">
      <figcaption><span class="eyebrow">{d('studentArtTitle')}</span><strong>{e(title)}</strong><p class="art-caption">{e(caption)}</p><p class="art-reading">{e(reading)}</p></figcaption>
    </figure>""" for file,(title,caption,alt,reading) in zip(art_files,data["studentArtWorks"]))
    gallery = f"""<section class="gallery" id="gallery" aria-labelledby="gallery-title" data-gallery>
      <header class="gallery-header">
        <h2 id="gallery-title">{d('studentArtKicker')}</h2>
        <div class="gallery-controls" data-gallery-controls hidden>
          <button type="button" data-gallery-prev aria-label="{d('artPrevious')}" aria-controls="gallery-track"><span aria-hidden="true">←</span></button>
          <span class="gallery-count" data-gallery-status aria-live="polite" aria-atomic="true">1 / 4</span>
          <button type="button" data-gallery-next aria-label="{d('artNext')}" aria-controls="gallery-track"><span aria-hidden="true">→</span></button>
        </div>
      </header>
      <div class="gallery-window"><div class="gallery-track" id="gallery-track">{slides}</div></div>
    </section>"""
    pieces = [
        section(0, f'<div class="education"><div><h2>{d("schoolName")}</h2><p>{d("schoolNote")}</p></div><dl>{education}</dl></div>'),
        section(1, '<div class="cards three">' + cards(data["learning"]) + '</div>'),
        section(2, '<div class="cards two">' + cards(data["interests"]) + '</div>' + gallery),
        section(3, '<div class="cards two projects">' + cards(data["projects"], True) + '</div>'),
        section(4, f'<p class="pull">{d("future")}</p>'),
        section(5, f'<p class="pull">{d("contactText")}</p><a class="button primary" href="{PROFILE}">{d("contactCta")} <span aria-hidden="true">↗</span></a><p class="privacy">{d("privacy")}</p>')
    ]
    hero = f'''  <section class="hero" id="home" aria-labelledby="hero-title">
    <div class="hero-copy"><p class="eyebrow"><span aria-hidden="true" class="pip"></span>{d("kicker")}</p>
      <h1 id="hero-title">{d("first")}<span>{d("last")}</span></h1>
      <p class="intro">{d("intro")}</p><a class="button primary" href="./projects.html">{d("cta")} <span aria-hidden="true">→</span></a>
    </div>
    <figure class="art">
      <div class="art-top"><span>{d("artLabel")}</span><span>01—03</span></div>
      <img src="{path_to_root}assets/sketch.svg" alt="{d("artAlt")}" width="560" height="350" fetchpriority="high">
      <figcaption>{d("artNote")}</figcaption>
    </figure>
  </section>
'''
    descriptions = [data["schoolNote"], data["learning"][0][1], data["interests"][0][1],
                    data["projects"][0][-1], data["future"], data["contactText"]]
    page_title = d("name") + " · " + ((d("brand") + (" · Deutsch" if lang == "de" else "")) if route == "home" else e(data["titles"][route_index - 1]))
    if route == "home":
        description = d("description")
        material = hero + extra_notes(route)
    else:
        description = e(descriptions[route_index - 1])
        material = pieces[route_index - 1]
    def page_link(offset, arrow):
        i = route_index + offset
        if not 0 <= i < len(IDS):
            return "<span></span>"
        return f'<a href="./{route_name(IDS[i])}"><span aria-hidden="true">{arrow}</span> {e(data["nav"][i])}</a>'
    pager = f'<nav class="pager" aria-label="{d("navLabel")}">{page_link(-1, "←")}{page_link(1, "→")}</nav>'
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{page_title}</title>
<meta name="description" content="{description}">
<meta name="referrer" content="no-referrer">
{alternate}
<link rel="icon" href="{path_to_root}assets/mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="{path_to_root}assets/site.css?v=4-lang">
<script src="{path_to_root}assets/language.js" defer></script>
{f'<script src="{path_to_root}assets/gallery.js" defer></script>' if route == "interests" else ''}
</head>
<body>
<a class="skip" href="#main">{d("skip")}</a>
<header class="header shell" id="top">
  <div class="masthead"><a class="brand" href="./index.html"><img src="{path_to_root}assets/mark.svg" alt="" width="34" height="34"><span>{d("brand")}</span></a><nav class="languages" aria-label="{d("languages")}">{switches}</nav></div>
  <nav class="nav" aria-label="{d("navLabel")}">{nav}</nav>
</header>
<main id="main" tabindex="-1" class="shell">
  {material}
  {pager}
</main>
<footer class="shell footer"><span>{d("name")}</span><span>{d("edition")}</span><a href="#top">{d("back")} <span aria-hidden="true">↑</span></a></footer>
</body>
</html>
'''

if __name__ == "__main__":
    validate_content(CONTENT)
    for supported in LANGS:
        for route in IDS:
            output = SITE / (supported if supported != "en" else "") / route_name(route)
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(page(supported, CONTENT[supported], route), encoding="utf-8")
