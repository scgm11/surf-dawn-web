# -*- coding: utf-8 -*-
"""The whole site, page by page, from its sources:

    python3 tools/site_gen.py

- tools/site/layout.html: what every page shares (the head, the bar with the page you are on, the menu on a phone, the
  footer and the scripts).
- tools/site/pages/<page>.html: each page's own part, in Spanish, with a comment on top (<!--page {json} -->) with its
  title and description in the three languages, the link of the bar it lights up (nav), its picture for the links
  shared (og), the words it takes (words: "site" or "fotografos") and, if any, its own styles (css), head (head) or
  schema.org data (ld: written once, a {"es", "en", "pt"} field in each language, {l} and {url} for the page's).
  A link to another page is written @<page>[#anchor] (@garmin, @como, @m/agua for a moment): this writes the relative
  address, which stays inside the page's language.
- tools/site/words.json: the English and Portuguese of every data-t / data-h / data-t-label / data-t-alt of the pages
  (each page gets only the ones it uses); tools/site/alts.json: the pictures' alt in the three languages.
- tools/picos.py: a page for every surf spot (picos/<zone>/<spot>.html), every zone's and the way in (picos/), out of
  tools/site/picos.json, which tools/picos_data.py writes out of the data repo (run it when the spots change there).
- tools/tutoriales.py: the step by step films on YouTube; <!--TUTORIAL name--> in a page is the one of its language.
- tools/como_funciona.py: «Cómo funciona», a surf day in eight moments, each its own page (como-funciona/<moment>.html)
  with its screens explained, plus the way in (como-funciona/index.html). The texts of those pages are written whole in
  each language (data-l blocks), straight from there.
- web/site.css, web/site.js (every page), web/pasos.css, web/pasos.js (the moments) are edited by hand.

Each language is a page of its own, with its words already in it: Spanish at the root (garmin.html), English in en/
(en/garmin.html) and Portuguese in pt/, each its own canonical with hreflang to the other two (x-default: the Spanish
one). Until 8/12/2026 one Spanish page switched its words in the browser (?lang=en, or the browser's language), so
Google, which reads in English, saw garmin.html in English and the three ?lang= pointing to it as their canonical:
«Duplicada: Google ha elegido una versión canónica diferente». A ?lang= or #en of an old link now goes to that
language's page (the language picked is kept for the next visit), and nothing switches by the browser's language: a
line offers the other page (web/site.js).

It writes index.html, the pages, como-funciona/, the same in en/ and pt/, and funciones.html (now a redirection to
como-funciona/, with its old #es-agua addresses). Never edit those: change the sources and run it again. Support
and Privacy are still standalone files, edited by hand (their languages after the #)."""
import hashlib
import html
import json
import os
import posixpath
import re
import sys
from string import Template

sys.dont_write_bytecode = True  # no __pycache__ in the site
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = os.path.join(HERE, "site")
sys.path.insert(0, HERE)
from como_funciona import MOMENTS, TX, ICONS, GLYPH, DAY  # noqa: E402
from clips import CLIPS  # noqa: E402
import tutoriales  # noqa: E402

LANGS = ("es", "en", "pt")
PREFIX = {"es": "", "en": "en/", "pt": "pt/"}  # where each language's pages are
LOCALE = {"es": "es_LA", "en": "en_US", "pt": "pt_BR"}
LANG_NAME = {"es": "Español", "en": "English", "pt": "Português"}
PL = {"G": "Garmin", "A": "Apple Watch", "W": "Wear OS", "I": "iPhone", "D": "Android"}
ORDER = "GAWID"
PHONES = "ID"
PAGES = ("index", "garmin", "apple", "android", "fotos", "fotografos", "entrenar", "coaches", "escuelas", "preguntas", "instalar", "contacto", "prensa", "periodistas", "ambassadors")
TARGET = {"index": "", "como": "como-funciona/", "garmin": "garmin.html", "apple": "apple.html", "android": "android.html",
          "fotos": "fotos.html", "fotografos": "fotografos.html", "entrenar": "entrenar.html", "coaches": "coaches.html", "escuelas": "escuelas.html", "ambassadors": "ambassadors.html", "preguntas": "preguntas.html",
          "instalar": "instalar.html", "contacto": "contacto.html", "prensa": "prensa.html", "periodistas": "periodistas.html", "picos": "picos/", "camaras": "camaras.html"}
TARGET.update({"m/" + m["id"]: "como-funciona/%s.html" % m["id"] for m in MOMENTS})
MANUAL = "https://scgm11.github.io/surf-dawn-data/manual/Surf-Dawn-manual.pdf"
# The bar in four groups (the A of the layout's mockups, chosen 15/12/2026 after «no me convence el layout de la web para
# encontrar algunas cosas y volver atrás»; Picos only inside La app, «no repitas picos que ya está en app»): on a wide
# screen each group opens its pages, each with a line of what is there; on a phone the menu has the same four, without
# the lines (one markup for both); the footer, the same map. Each page: (page, name word, Spanish name, line word,
# Spanish line, icon in web/nav.svg). manual and soporte are not pages of the site (the PDF, support.html).
GROUPS = [
    ("gApp", "La app", [
        ("como", "lDay", "Cómo funciona", "dDay", "Un día de surf, de la noche antes a tu casa", "dia"),
        ("fotos", "lFotos", "Fotos", "dFotos", "Las fotos que te sacaron, en tus olas", "foto"),
        ("entrenar", "lTrain", "Entrenar", "dTrain", "Rutinas, apnea, el coach y Tu técnica", "entrenar"),
        ("picos", "lSpots", "Picos", "dSpots", "Cómo es cada pico y cuándo da", "pin"),
        ("camaras", "lCams", "Cámaras", "dCams", "El mar en vivo, pico por pico", "camara")]),
    ("gDev", "Relojes y teléfonos", [
        ("garmin", None, "Garmin", "nodeG", "Siete apps: la esfera, Pronóstico, Sesión y los campos de datos", "G"),
        ("apple", "lApple", "iPhone y Apple Watch", "dApple", "Una sola app, con el Apple Watch adentro", "A"),
        ("android", "lAndroid", "Android y Wear OS", "dAndroid", "El teléfono y el reloj Wear OS, en Google Play", "D")]),
    ("gJoin", "Súmate", [
        ("fotografos", "lPhot", "Fotógrafos", "dPhot", "Tus fotos, al lado de la ola de cada surfista", "lente"),
        ("coaches", "lCoach", "Coaches", "dCoach", "El video de tus alumnos, cuadro por cuadro", "video"),
        ("escuelas", "lSchool", "Escuelas", "dSchool", "Las clases de tus alumnos, en su teléfono", "escuela"),
        ("ambassadors", "lAmb", "Ambassadors", "dAmb", "Los embajadores de Surf Dawn", "olas")]),
    ("gHelp", "Ayuda", [
        ("preguntas", "lFaq", "Preguntas", "dFaq", "Lo que te estás preguntando", "pregunta"),
        ("manual", "lMan", "Manual", "dMan", "Cómo se usa, en PDF", "libro"),
        ("contacto", "lContact", "Contacto", "dContact", "Por mail o por Instagram", "mensaje"),
        ("prensa", "lPress", "Prensa", "dPress", "Las notas sobre Surf Dawn y el kit de prensa", "prensa"),
        ("soporte", "sup", "Soporte", "dSup", "Si algo no anda", "boya")]),
]
ITEM = {p[0]: p for _, _, pages in GROUPS for p in pages}
ITEM["instalar"] = ("instalar", "lInst", "Instalar", "dInst", "Connect IQ, App Store y Google Play", "instalar")
ITEM["periodistas"] = ("periodistas", "lKit", "Kit de prensa", "dKit", "Datos, imágenes y contacto para tu nota", "instalar")
ITEM["index"] = ("index", "lHome", "Inicio", None, "", "")
# one step back (the crumbs on top of each page: Inicio › … › the page); any other page hangs from Inicio
UP = {"fotografos": "fotos", "coaches": "entrenar", "escuelas": "coaches", "periodistas": "prensa"}
# «Sigue con» at the end of a page, so none ends without a way on (the moments have before and after; the spots, theirs)
NEXT = {"garmin": ["como", "apple", "android"], "apple": ["como", "garmin", "fotos"], "android": ["como", "garmin", "fotos"],
        "fotos": ["entrenar", "fotografos", "instalar"], "fotografos": ["fotos", "preguntas", "contacto"],
        "entrenar": ["coaches", "fotos", "instalar"], "coaches": ["escuelas", "entrenar", "preguntas"],
        "escuelas": ["coaches", "preguntas", "contacto"], "preguntas": ["como", "instalar", "contacto"],
        "instalar": ["como", "preguntas", "contacto"], "contacto": ["preguntas", "como", "instalar"],
        "prensa": ["como", "picos", "contacto"], "periodistas": ["prensa", "como", "contacto"],
        "ambassadors": ["picos", "fotos", "instalar"],
        "como": ["garmin", "apple", "android"]}


def esc(s):
    return html.escape(s, quote=False)


def attr(s):
    return html.escape(s, quote=True)


def rel(target, cur):
    """target (from the site's root, "" for the home page, ending in / for a folder) as seen from the page cur"""
    d = posixpath.dirname(cur) or "."
    folder = target == "" or target.endswith("/")
    r = posixpath.relpath(target.rstrip("/") or ".", d)
    if folder:
        r = "./" if r == "." else r + "/"
    return r


def links(s, cur):
    """@page[#anchor] → the relative address, marked data-in (web/site.js adds the language)"""
    def one(m):
        name, frag = m.group(1), m.group(2) or ""
        if name not in TARGET:
            raise SystemExit("%s: no page @%s" % (cur, name))
        return 'href="%s%s" data-in' % (rel(TARGET[name], cur), frag)
    s = re.sub(r'href="@([a-z/]+)(#[\w-]+)?"', one, s)
    s = manual_tab(s)
    # Support and Privacy take the language after the #
    return re.sub(r'(href="(?:\.\./)?(?:support|privacy)\.html#es")(?! data-lh)', r"\1 data-lh", s)


def manual_tab(s):
    """the manual (its PDFs) opens in a tab of its own, wherever a link leads to it"""
    def one(m):
        tag = m.group(0)
        if "target=" in tag:
            return tag
        return tag[:-1] + ' target="_blank"' + ("" if "rel=" in tag else ' rel="noopener"') + ">"
    return re.sub(r'<a\b[^>]*href="https://scgm11\.github\.io/surf-dawn-data/manual/[^"]*"[^>]*>', one, s)


def svg(path, cls="ic"):
    return ('<svg class="%s" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true"><path d="%s"/></svg>' % (cls, path))


def sprite():
    out = ['<svg width="0" height="0" style="position:absolute" aria-hidden="true">']
    for c in ORDER:
        out.append('<symbol id="gl-%s" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
                   'stroke-linecap="round" stroke-linejoin="round">%s</symbol>' % (c, GLYPH[c]))
    out.append('</svg>')
    return "".join(out)


def read_page(name):
    s = open(os.path.join(SITE, "pages", name + ".html"), encoding="utf-8").read()
    m = re.match(r"<!--page\n(.*?)\n-->\n", s, re.S)
    meta = json.loads(m.group(1)) if m else {}
    return meta, s[m.end():] if m else s


# ---- the words ----

WORDS = json.load(open(os.path.join(SITE, "words.json"), encoding="utf-8"))
ALTS = json.load(open(os.path.join(SITE, "alts.json"), encoding="utf-8"))


def page_words(body, space, extra):
    keys = set(re.findall(r'data-(?:t|h|t-label|t-alt)="([\w-]+)"', body))
    out = {"en": {}, "pt": {}}
    for k in sorted(keys):
        w = extra.get(k) or WORDS.get(space, {}).get(k) or WORDS["site"].get(k)
        if not w:
            raise SystemExit("no English and Portuguese for the word %r (tools/site/words.json)" % k)
        out["en"][k], out["pt"][k] = w["en"], w["pt"]
    return out


def page_alts(body):
    names = set(re.findall(r'web/([a-z0-9-]+?)(?:-(?:es|en|pt|\{l\}))?\.webp', body))
    return {n: ALTS[n] for n in sorted(names) if n in ALTS}


# ---- the shared parts ----

LAYOUT = Template(open(os.path.join(SITE, "layout.html"), encoding="utf-8").read())
# the wait of a film is Surf Dawn's wave breaking (web/ola.svg) over its poster, not the browser's controls, until it plays;
# here and not in web/site.css and site.js, whose change is a new version of every page (the 8,600 of the spots too)
DIALOG = ('<dialog id="video" aria-label="Video">\n  <button class="x" type="button" aria-label="Cerrar" data-t-label="close"><svg viewBox="0 0 24 24" fill="none" '
          'stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button>\n'
          '  <video controls playsinline preload="none"></video>\n</dialog>\n'
          '<style>dialog#video.wait::after { content: ""; position: absolute; inset: 0; border-radius: 18px; pointer-events: none; '
          'background: rgba(2, 8, 10, .7) url(web/ola.svg) center / min(44%, 260px) no-repeat; }</style>\n'
          '<script>(() => {\n'
          '  const d = document.getElementById("video"), v = d.querySelector("video");\n'
          '  const wait = on => { d.classList.toggle("wait", on); v.controls = !on; };\n'
          '  v.addEventListener("loadstart", () => { wait(true); setTimeout(() => { if (v.paused) wait(false); }, 500); });\n'
          '  for (const e of ["playing", "error", "emptied"]) v.addEventListener(e, () => wait(false));\n'
          '})();</script>\n')


def version():
    h = hashlib.sha1()
    for f in ("site.css", "site.js", "pasos.css", "pasos.js"):
        h.update(open(os.path.join(ROOT, "web", f), "rb").read())
    return h.hexdigest()[:8]


V = version()

# Each image or clip of the pages carries its content's hash (?v=), as the CSS and the JS carry V: without it a
# browser kept the old picture of a screen for a while after the site changed (1/12/2026, the weather map in
# Cómo funciona). A name with {l} (data-img, filled by site.js) gets the hash of its three languages together.
MEDIA = re.compile(r'((?:\.\./)*)((?:web|video)/[A-Za-z0-9_{}./-]+\.(?:webp|jpg|jpeg|png|gif|svg|mp4))(?![?\w])')
_stamps = {}


def stamp(name):
    if name not in _stamps:
        h = hashlib.sha1()
        files = [name.replace("{l}", l) for l in ("es", "en", "pt")] if "{l}" in name else [name]
        for f in files:
            full = os.path.join(ROOT, f)
            if os.path.exists(full):
                h.update(open(full, "rb").read())
        _stamps[name] = h.hexdigest()[:8]
    return _stamps[name]


def stamped(lay):
    """Every web/ and video/ file the page names, with ?v= its hash."""
    return MEDIA.sub(lambda m: m.group(1) + m.group(2) + "?v=" + stamp(m.group(2)), lay)


# ---- the bar, the menu, the footer, the crumbs and «Sigue con» ----

# web/nav.svg: the icons of the menu, «Sigue con» and the home page's parts, in one file the browser keeps, so the
# spots' 8.580 pages don't each carry them; the moments' and the devices' icons from tools/como_funciona.py, and these
NAV_ICONS = {
    "lente": "M12 21a9 9 0 1 0 0-18a9 9 0 0 0 0 18M12 3l3.5 6M21 12h-6.9M16.5 19.8L13 13.7M7.5 19.8l3.5-6.1M3 12h6.9M7.5 4.2L11 10.3",
    "video": "M5 5h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2zM10 9.5v5l4.5-2.5z",
    "escuela": "M3 9l9-5 9 5-9 5zM7 11v5c3 2 7 2 10 0v-5M21 9v5",
    "pregunta": "M12 21a9 9 0 1 0 0-18a9 9 0 0 0 0 18M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.6V14M12 17.5v.01",
    "boya": "M12 21a9 9 0 1 0 0-18a9 9 0 0 0 0 18M12 16a4 4 0 1 0 0-8a4 4 0 0 0 0 8M5.6 5.6l3.6 3.6M14.8 14.8l3.6 3.6M18.4 5.6l-3.6 3.6M9.2 14.8l-3.6 3.6",
    "instalar": "M12 4v11M7 10l5 5 5-5M5 20h14",
    "camara": "M4 7h11a1 1 0 0 1 1 1v8a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V8a1 1 0 0 1 1-1zM16 10.5l5-3v9l-5-3",
    "prensa": "M16 6h3a1 1 0 0 1 1 1v11a2 2 0 0 1-4 0V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v12a3 3 0 0 0 3 3h11M8 8h4M8 12h4M8 16h4",
}


def nav_svg():
    """web/nav.svg, written before any page (their ?v= is its hash)"""
    mom = {m["id"]: ICONS.get(m["icon"], m["icon"]) for m in MOMENTS}
    paths = dict(NAV_ICONS, dia=mom["playa"], entrenar=mom["entrenar"], olas=mom["agua"],
                 **{k: ICONS[k] for k in ("foto", "pin", "libro", "mensaje", "barras")})
    o = ['<svg xmlns="http://www.w3.org/2000/svg">\n<!-- Written by tools/site_gen.py (nav_svg): the menu\'s icons. -->']
    for k in sorted(paths):
        o.append('<symbol id="%s" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
                 'stroke-linejoin="round"><path d="%s"/></symbol>' % (k, paths[k]))
    for c in "GAD":
        o.append('<symbol id="%s" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
                 'stroke-linejoin="round">%s</symbol>' % (c, GLYPH[c]))
    s = "\n".join(o) + "\n</svg>\n"
    f = os.path.join(ROOT, "web", "nav.svg")
    if not os.path.exists(f) or open(f, encoding="utf-8").read() != s:
        open(f, "w", encoding="utf-8").write(s)


def icon(name, root):
    return '<svg class="mi" aria-hidden="true"><use href="%sweb/nav.svg#%s"/></svg>' % (root, name)


def href(page):
    if page == "manual":
        return 'class="pdf-link" href="%s"' % MANUAL
    if page == "soporte":
        return 'href="support.html#es"'
    return 'href="@%s"' % page


def name_tag(tag, page):
    """a page's name, in its word"""
    _, word, es, *_ = ITEM[page]
    return '<%s%s>%s</%s>' % (tag, ' data-t="%s"' % word if word else "", esc(es), tag)


def nav_links(here, root):
    """the four groups: in the bar from a wide screen on, in the menu on a phone (web/site.css), the page you are on
    and its group marked"""
    o = ['<a class="home" href="@index"%s data-t="lHome">Inicio</a>' % (' aria-current="page"' if here == "home" else "")]
    for gword, ges, pages in GROUPS:
        cur = any(p[0] == here for p in pages)
        o.append('<div class="grp %s%s"><button type="button" class="gbt" aria-expanded="false"><span data-t="%s">%s</span></button><div class="dd">'
                 % (gword.lower(), " cur" if cur else "", gword, esc(ges)))
        for page, word, es, dword, des, ic in pages:
            o.append('<a %s%s>%s<span>%s<small data-t="%s">%s</small></span></a>'
                     % (href(page), ' aria-current="page"' if page == here else "", icon(ic, root), name_tag("b", page), dword, esc(des)))
        o.append('</div></div>')
    o.append('<a class="cta" href="@instalar" data-t="install">Instalar gratis</a>')
    return "".join(o)


def foot_links(here):
    """the footer: the same map, in columns (and Instalar, which the bar has as its button)"""
    o = []
    for gword, ges, pages in GROUPS:
        names = [p[0] for p in pages] + (["instalar"] if gword == "gDev" else [])
        o.append('<div><span class="fh" data-t="%s">%s</span>%s</div>' % (gword, esc(ges), "".join(
            '<a %s%s>%s</a>' % (href(p), ' aria-current="page"' if p == here else "", name_tag("span", p)) for p in names)))
    return "".join(o)


def crumbs(page, last=None):
    """Inicio › … › the page, on top of each page (as the spots' pages, tools/picos.py): the steps up from UP, and
    last for a page under page (a moment's name, already in its language)"""
    steps, p = [], page
    while p != "index":
        steps.insert(0, p)
        p = UP.get(p, "index")
    if last:
        steps.append(None)
    o = ['<nav class="crumbs" aria-label="Estás en" data-t-label="crumbs"><a href="@index" data-t="lHome">Inicio</a>']
    for i, p in enumerate(steps):
        o.append('<span class="sep" aria-hidden="true">›</span>')
        if i == len(steps) - 1:
            o.append('<span aria-current="page">%s</span>' % esc(last) if last else name_tag("span", p).replace("<span", '<span aria-current="page"', 1))
        else:
            _, word, es, *_ = ITEM[p]
            o.append('<a href="@%s"%s>%s</a>' % (p, ' data-t="%s"' % word if word else "", esc(es)))
    o.append('</nav>')
    return "".join(o)


def next_cards(page, root=""):
    """«Sigue con»: two or three pages near this one, each with its line"""
    o = ['<section class="sigue" aria-labelledby="sigue-h"><h2 id="sigue-h" data-t="nextH">Sigue con</h2><div class="row">']
    for p in NEXT[page]:
        _, word, es, dword, des, ic = ITEM[p]
        o.append('<a %s>%s<span>%s<small data-t="%s">%s</small></span><span class="go" aria-hidden="true">→</span></a>'
                 % (href(p), icon(ic, root), name_tag("b", p), dword, esc(des)))
    o.append('</div></section>')
    return "".join(o)


def url_of(path, l):
    """a page's address in a language, from the site's root: index.html → "" or en/, como-funciona/index.html →
    como-funciona/ or en/como-funciona/, garmin.html → garmin.html or en/garmin.html"""
    return PREFIX[l] + ("" if path == "index.html" else path.replace("index.html", ""))


# An old address with ?lang= or #en (the store listings, the ads, links shared before 8/12/2026) goes to the page of that
# language, keeping the rest (?ct= of an ad, the #anchor); without one, the language picked before (the ES / EN / PT of
# the bar, kept in this browser) if it is another. Never the browser's language: that is only offered (web/site.js),
# so a search engine reads each page in its own language.
GO = ('<script>(function () { var A = %s, L = "%s", q = new URLSearchParams(location.search), h = location.hash.match(/^#(es|en|pt)(?![a-z])/),\n'
      '  w = q.get("lang") || (h && h[1]), asked = !!A[w];\n'
      '  try { if (asked) localStorage.setItem("lang", w); else w = localStorage.getItem("lang"); } catch (e) {}\n'
      '  q.delete("lang"); var r = q.toString(), rest = (r ? "?" + r : "") + (h ? "" : location.hash);\n'
      '  if (A[w] && w !== L) { window.SDGO = 1; location.replace(A[w] + rest); }\n'
      '  else if (asked || h) { try { history.replaceState(null, "", location.pathname + rest); } catch (e) {} } })();</script>')


def lang_head(path, l):
    """the parts of a page that say its language and where the others are"""
    cur = PREFIX[l] + path
    there = {m: rel(url_of(path, m), cur) for m in LANGS}
    alternates = "\n".join('<link rel="alternate" hreflang="%s" href="https://surfdawn.app/%s">' % (m, url_of(path, m)) for m in LANGS)
    alternates += '\n<link rel="alternate" hreflang="x-default" href="https://surfdawn.app/%s">' % url_of(path, "es")
    langs = "".join('<a href="%s" hreflang="%s" lang="%s" title="%s"%s>%s</a>'
                    % (there[m], m, m, LANG_NAME[m], ' aria-current="true"' if m == l else "", m.upper()) for m in LANGS)
    return {"lang": l, "locale": LOCALE[l], "path": url_of(path, l), "alternates": alternates, "langs": langs,
            "localealt": "\n".join('<meta property="og:locale:alternate" content="%s">' % LOCALE[m] for m in LANGS if m != l),
            "langgo": GO % (json.dumps(there), l)}


TAGS = re.compile(r"<(/?)([a-zA-Z][\w-]*)\b[^>]*>")


def set_inner(s, name, value):
    """every element with name="key" (data-t, data-h): what it holds becomes value(key)"""
    find = re.compile(r'<([a-zA-Z][\w-]*)\b[^>]*\s%s="([\w-]+)"[^>]*>' % name)
    out, pos = [], 0
    while True:
        m = find.search(s, pos)
        if not m:
            break
        tag, depth = m.group(1).lower(), 1
        for t in TAGS.finditer(s, m.end()):
            if t.group(2).lower() != tag:
                continue
            depth += -1 if t.group(1) else (0 if t.group(0).endswith("/>") else 1)
            if depth == 0:
                break
        else:
            raise SystemExit("no </%s> after %s" % (tag, m.group(0)))
        out += [s[pos:m.end()], value(m.group(2))]
        pos = t.start()
    return "".join(out) + s[pos:]


def set_attr(tag, name, value):
    v = attr(value)
    if re.search(r'\s%s="[^"]*"' % name, tag):
        return re.sub(r'(\s%s=")[^"]*"' % name, lambda m: m.group(1) + v + '"', tag, count=1)
    return re.sub(r"\s*/?>$", ' %s="%s">' % (name, v), tag)


# a file every language shares (web/, video/, the pages edited by hand), named from a page's attribute or its styles
SHARED = re.compile(r"""(?:(?<==")|(?<==')|(?<=\()|(?<=\(")|(?<=\(')|(?<=, ))((?:\.\./)*)(?=(?:web|video)/|(?:support|privacy)\.html)""")


def translate(s, l, words, alts):
    """the page (written in Spanish) in the language l: its words (data-t, data-h, data-t-label, data-t-alt), the pictures
    of that language (data-img, data-clip: {l}) and their alt (tools/site/alts.json), the manual, the pages edited by hand
    (their language after the #); in en/ and pt/, the shared files one folder up. What web/site.js did in the browser
    until 8/12/2026."""
    i = LANGS.index(l)
    if l != "es":
        w = words[l]
        s = set_inner(s, "data-t", lambda k: esc(w[k]))
        s = set_inner(s, "data-h", lambda k: w[k])
        s = re.sub(r'<[a-zA-Z][^>]*\sdata-t-label="([\w-]+)"[^>]*>', lambda m: set_attr(m.group(0), "aria-label", w[m.group(1)]), s)
        s = re.sub(r'<[a-zA-Z][^>]*\sdata-t-alt="([\w-]+)"[^>]*>', lambda m: set_attr(m.group(0), "alt", w[m.group(1)]), s)
        s = s.replace("/manual/Surf-Dawn-manual.pdf", "/manual/Surf-Dawn-manual-%s.pdf" % l)
        s = re.sub(r'((?:support|privacy)\.html)#es"', r'\1#%s"' % l, s)

    def img(m):
        tag = m.group(0)
        d = re.search(r'\sdata-img="([^"]*)"', tag)
        if d:
            tag = set_attr(tag, "src", d.group(1).replace("{l}", l))
        n = re.search(r'\ssrc="[^"]*?web/([a-z0-9-]+?)(?:-(?:es|en|pt))?\.webp', tag)
        if n and n.group(1) in alts and "data-t-alt=" not in tag:
            tag = set_attr(tag, "alt", alts[n.group(1)][i])
        return tag
    s = re.sub(r"<img\b[^>]*>", img, s)
    s = re.sub(r'(data-clip="[^"]*?)\{l\}', lambda m: m.group(1) + l, s)
    s = re.sub(r'(href="[^"]*?)\{l\}', lambda m: m.group(1) + l, s)  # a file in the page's language (Prensa's downloads)
    s = re.sub(r'\sdata-(?:t|h|t-label|t-alt|img)="[^"]*"', "", s)
    s = re.sub(r"\sdata-(?:in|lh)(?=[\s>])", "", s)
    if PREFIX[l]:
        s = SHARED.sub(lambda m: "../" + m.group(1), s)
    return s


def localized(v, l, url):
    """a value of the page's structured data in language l: {"es": …, "en": …, "pt": …} takes l's, and in a text {l}
    becomes l and {url} the page's address in l"""
    if isinstance(v, dict) and set(v) == set(LANGS):
        return v[l]
    if isinstance(v, dict):
        return {k: localized(x, l, url) for k, x in v.items()}
    if isinstance(v, list):
        return [localized(x, l, url) for x in v]
    if isinstance(v, str):
        return v.replace("{l}", l).replace("{url}", url)
    return v


def structured(meta, path, l):
    """the page's schema.org data (ld in its comment), in the page's language: each page with a video describes the one
    it plays, in its words (until 10/12/2026 en/ and pt/ described the Spanish one, with inLanguage es)"""
    if not meta.get("ld"):
        return ""
    data = {"@context": "https://schema.org", "@graph": localized(meta["ld"], l, "https://surfdawn.app/" + url_of(path, l))}
    return '<script type="application/ld+json">\n%s\n</script>' % json.dumps(data, indent=1, ensure_ascii=False)


def film_css():
    import picos
    return picos.VIDEOS_CSS + tutoriales.CSS


def write(path, meta, body, extra_words=None, css="", js="", head=""):
    """path: from the site's root (the Spanish page; en/ and pt/ get theirs); meta: the page's comment (title, desc, nav,
    og, words, body); body: the page's part, in Spanish with its data-t words, or already written in each language
    ({"es": …, "en": …, "pt": …}, the moments)"""
    root = rel("", path) if "/" in path else ""
    root = "" if root == "./" else root
    here = meta.get("nav", "")
    words = alts = None
    size = 0
    for l in LANGS:
        part = body[l] if isinstance(body, dict) else body
        part = re.sub(r"<!--TUTORIAL (\w+)-->", lambda m: tutoriales.film(m[1], l), part)
        films = "spotvideo tut" in part
        lay = LAYOUT.safe_substitute(
            title=esc(meta["title"][l]), desc=attr(meta["desc"][l]),
            ogtitle=attr(meta.get("ogtitle", meta["title"]["es"]) if l == "es" else meta["title"][l]),
            ogimage=meta.get("og", "web/foto-arriba.jpg"),
            root=root, v=V, head=head + meta.get("head", "") + structured(meta, path, l), css=css + (("<style>\n" + meta.get("css", "") + (film_css() if films else "") + "</style>") if meta.get("css") or films else ""),
            bodyclass=meta.get("body", "page"), sprite=sprite() if "#gl-" in part else "",
            links=nav_links(here, root), flinks=foot_links(here),
            home="@index", install="@instalar", installcur=' aria-current="page"' if here == "instalar" else "",
            body=part, dialog=DIALOG if "data-video=" in part else "", js=js, page="$page", **lang_head(path, l))
        lay = lay.replace('href="support.html', 'href="%ssupport.html' % root).replace('href="privacy.html', 'href="%sprivacy.html' % root)
        lay = links(lay, path)
        if words is None:  # from the Spanish page: the words it uses and its pictures
            words = page_words(lay, meta.get("words", "site"), extra_words or {})
            alts = page_alts(lay)
        lay = translate(lay, l, words, alts)
        page = {"root": PREFIX[l] and "../" + root or root}
        lay = lay.replace("window.PAGE = $page;", "window.PAGE = %s;" % json.dumps(page, ensure_ascii=False, separators=(",", ":")))
        lay = stamped(lay)
        out = PREFIX[l] + path
        full = os.path.join(ROOT, out)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        old = open(full, encoding="utf-8").read() if os.path.exists(full) else None
        if old != lay:
            CHANGED.add(out)
        open(full, "w", encoding="utf-8").write(lay)
        size += len(lay)
    return size


CHANGED = set()  # the pages this run changed: their lastmod in the sitemap becomes today


def sitemap(paths):
    """sitemap.xml: every page in its three languages, each with the other two (hreflang), and the day it last changed
    (kept for the ones this run left as they were, and for Support and Privacy, which are edited by hand: bump
    theirs when you change them)"""
    import datetime
    f = os.path.join(ROOT, "sitemap.xml")
    old = dict(re.findall(r"<loc>https://surfdawn\.app/([^<]*)</loc><lastmod>([^<]*)</lastmod>", open(f, encoding="utf-8").read())) if os.path.exists(f) else {}
    today = datetime.date.today().isoformat()
    rows = []
    for p in paths:
        others = "".join('<xhtml:link rel="alternate" hreflang="%s" href="https://surfdawn.app/%s"/>' % (m, url_of(p, m)) for m in LANGS)
        others += '<xhtml:link rel="alternate" hreflang="x-default" href="https://surfdawn.app/%s"/>' % url_of(p, "es")
        for l in LANGS:
            loc = url_of(p, l)
            when = today if PREFIX[l] + p in CHANGED or loc not in old else old[loc]
            rows.append("  <url><loc>https://surfdawn.app/%s</loc><lastmod>%s</lastmod>%s</url>" % (loc, when, others))
    for p in ["support.html", "privacy.html"]:
        rows.append("  <url><loc>https://surfdawn.app/%s</loc><lastmod>%s</lastmod></url>" % (p, old.get(p, today)))
    open(f, "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                                         'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(rows) + "\n</urlset>\n")


# ---- «Cómo funciona»: the moments of a surf day ----

def chip(c):
    return '<span class="pl"><svg class="gl" aria-hidden="true"><use href="#gl-%s"/></svg>%s</span>' % (c, PL[c])


def chips(p):
    return '<span class="pls">%s</span>' % "".join(chip(c) for c in ORDER if c in p)


def later(device):
    """Whether a screen's picture on that device isn't in the stores yet."""
    return len(device) > 5 and device[5].get("soon")


def soon_tag(l, soon=True):
    if soon == "D":    # longer: on its own line, under the title
        return '<span class="soon" style="display:table;margin:4px 0">%s</span>' % esc(TX[l]["soonD"])
    return '<span class="soon">%s</span>' % esc(TX[l]["soon"])


def screen(l, m, s, first, root):
    t = TX[l]
    devices = sorted(s["devices"], key=lambda d: ORDER.index(d[0]))  # Garmin first
    codes = [d[0] for d in devices]
    o = ['<article class="scr" data-s="%s" id="%s-%s">' % (s["id"], l, s["id"])]
    o.append('<h2 class="sname">%s</h2>' % esc(s["name"][l]))
    if len(codes) > 1:
        o.append('<div class="devsel" role="group" aria-label="%s">%s</div>' % (attr(t["device"]), "".join(
            '<button type="button" data-d="%s"><svg class="gl" aria-hidden="true"><use href="#gl-%s"/></svg>%s%s</button>'
            % (d[0], d[0], PL[d[0]], soon_tag(l) if later(d) else "") for d in devices)))
    n = len(s["spots"])
    o.append('<div class="ann" style="--rows:%d">' % ((n + 1) // 2))
    for k, (code, src, w, h, pos, *_) in enumerate(devices):
        dots = "".join('<span class="fdot" style="left:%s%%;top:%s%%">%d</span>' % (xy[0], xy[1], i + 1)
                       for i, xy in enumerate(pos) if xy is not None)
        kind = "ph" if code in PHONES else ("rd" if w == h else "sq")
        eager = first and k == 0
        badge = ('<span class="fsoon">%s</span>' % soon_tag(l)) if later(devices[k]) else ""
        o.append('<figure class="fig %s" data-d="%s"><div class="fspots"><img src="%s%s" width="%d" height="%d" alt="%s"%s>%s%s</div>'
                 '<figcaption><svg class="gl" aria-hidden="true"><use href="#gl-%s"/></svg>%s</figcaption></figure>'
                 % (kind, code, root, src.replace("{l}", l), w, h, attr("%s · %s" % (s["name"][l], PL[code])),
                    "" if eager else ' loading="lazy"', dots, badge, code, PL[code]))
    o.append('<ol class="calls">')
    screen_set = set(codes)
    for i, sp in enumerate(s["spots"]):
        title, line = sp[l]
        narrow = not screen_set <= set(sp["p"])
        extra = ('<span class="only">%s %s</span>' % (esc(t["only"]), ", ".join(PL[c] for c in ORDER if c in sp["p"]))) if narrow else ""
        o.append('<li%s><i>%d</i><div><b>%s%s</b>%s%s</div></li>' % (' class="later"' if sp["soon"] else "", i + 1, esc(title),
                 soon_tag(l) if sp["soon"] else "", ('<span>%s</span>' % esc(line)) if line else "", extra))
    o.append('</ol></div></article>')
    return "".join(o)


def strip(l, cur, path):
    """the moments, always in sight: the one on screen marked"""
    o = ['<nav class="tl" aria-label="%s"><ol>' % attr(TX[l]["moments"])]
    for i, m in enumerate(MOMENTS):
        o.append('<li><a href="@m/%s"%s><span class="ring">%s<i>%d</i></span><span class="when">%s</span></a></li>'
                 % (m["id"], ' aria-current="page"' if m["id"] == cur else "", svg(ICONS.get(m["icon"], m["icon"])), i + 1, esc(m["when"][l])))
    o.append('</ol></nav>')
    return "".join(o)


CHEV = '<svg class="cv" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'
FOLD = 6   # «Además» with more cards than this shows the first four on a phone, the rest behind «Ver N más»


def row(l, m, s, n, root):
    """a screen as a row on a phone («Una lista que se abre»): its number, its name, the devices it is on and its
    picture, small; it opens the screen right under it (web/pasos.js), where the tabs are on a wide screen"""
    devices = sorted(s["devices"], key=lambda d: ORDER.index(d[0]))
    soon = soon_tag(l) if all(later(d) for d in devices) else ""
    return ('<button type="button" class="crow" data-s="%s" aria-controls="%s-%s" aria-expanded="false"><i>%d</i><span class="tx"><b>%s%s</b>'
            '<small>%s</small></span><img class="th" src="%s%s" alt="" loading="lazy">%s</button>'
            % (s["id"], l, s["id"], n, esc(s["name"][l]), soon, " · ".join(PL[d[0]] for d in devices), root, devices[0][1].replace("{l}", l), CHEV))


def day_sheet(l, idx):
    """the eight moments, from the round button on a phone: each with its hour in the demo morning, its icon and what it
    answers, the one on screen marked; a <dialog> that web/pasos.js opens (without it, the button leads to the way in)"""
    t = TX[l]
    o = ['<dialog class="msheet" id="%s-ocho" aria-labelledby="%s-ocho-h"><div class="pan"><div class="grab"></div>'
         '<h2 id="%s-ocho-h">%s<small>%s</small></h2><ol class="mlist">' % (l, l, l, esc(t["day8"]), esc(t["of"] % (idx + 1, len(MOMENTS))))]
    for i, m in enumerate(MOMENTS):
        hour = DAY[m["id"]][0]
        o.append('<li><a href="@m/%s"%s><span class="ring">%s</span><span class="tx"><small>%d · %s%s</small><b>%s</b></span></a></li>'
                 % (m["id"], ' aria-current="page"' if i == idx else "", svg(ICONS.get(m["icon"], m["icon"])), i + 1,
                    (hour + " · ") if hour else "", esc(m["when"][l]), esc(m["title"][l])))
    o.append('</ol><button type="button" class="mclose">%s</button></div></dialog>' % esc(t["close"]))
    return "".join(o)


def fab(l, idx):
    """the round button at the bottom right of a phone: how far along the day (7/8, its ring filled as much), the eight
    in a sheet"""
    r = 25
    full = 2 * 3.14159 * r
    return ('<a class="cfab" href="@como" aria-haspopup="dialog" data-dia="%s-ocho" aria-label="%s"><svg viewBox="0 0 60 60" aria-hidden="true">'
            '<circle cx="30" cy="30" r="%d" class="tr"/><circle cx="30" cy="30" r="%d" class="pg" stroke-dasharray="%.1f %.1f"/></svg>'
            '<b>%d<small>/%d</small></b></a>' % (l, attr(TX[l]["moments"]), r, r, full * (idx + 1) / len(MOMENTS), full, idx + 1, len(MOMENTS)))


def moment(l, idx, m, path, root):
    t = TX[l]
    o = [strip(l, m["id"], path), '<main class="wrap"><section class="mom" data-m="%s" aria-labelledby="%s-h">' % (m["id"], l)]
    o.append('<div class="mhead">%s<span class="n">%s · %s</span><h1 id="%s-h">%s</h1><p>%s</p></div>'
             % (crumbs("como", m["when"][l]), esc(t["step"] % (idx + 1, len(MOMENTS))), esc(m["when"][l]), l, esc(m["h2"][l]), esc(m["lead"][l])))
    if len(m["screens"]) > 1:
        o.append('<div class="tabs" role="tablist" aria-label="%s">%s</div>' % (attr(t["screens"]), "".join(
            '<button type="button" role="tab" data-s="%s"><i>%d</i>%s</button>' % (s["id"], i + 1, esc(s["name"][l]))
            for i, s in enumerate(m["screens"]))))
    for i, s in enumerate(m["screens"]):
        if len(m["screens"]) > 1:
            o.append(row(l, m, s, i + 1, root))
        o.append(screen(l, m, s, i == 0, root))
    if m.get("film"):
        o.append("<!--TUTORIAL %s-->" % m["film"])
    if m["cards"]:
        # the devices most cards are on, said once; a card on others says its own
        sets = [c["p"] for c in m["cards"]]
        usual = max(set(sets), key=sets.count)
        if sets.count(usual) < 3:
            usual = None
        o.append('<h2 class="mmore">%s</h2>' % esc(t["more"]))
        if usual:
            o.append('<p class="usual"><span>%s</span>%s</p>' % (esc(t["usual"]), chips(usual)))
        fold = len(m["cards"]) > FOLD
        o.append('<ul class="mcards%s">' % (" fold" if fold else ""))
        for k, c in enumerate(m["cards"]):
            title, line = c[l]
            o.append('<li class="mcard%s%s">%s<b>%s%s</b><p>%s</p>%s</li>' % (" later" if c["soon"] is True else "", " extra" if fold and k >= 4 else "",
                     svg(ICONS[c["icon"]]), esc(title), soon_tag(l, c["soon"]) if c["soon"] else "", esc(line), "" if c["p"] == usual else chips(c["p"])))
        o.append('</ul>')
        if fold:
            o.append('<button type="button" class="cmore">%s%s</button>' % (esc(t["moreN"] % (len(m["cards"]) - 4)), CHEV))
    prev = MOMENTS[idx - 1] if idx > 0 else None
    nxt = MOMENTS[idx + 1] if idx + 1 < len(MOMENTS) else None
    o.append('<nav class="pn" aria-label="%s">' % attr(t["moments"]))
    o.append(('<a class="pv" href="@m/%s"><span>← %s</span><b>%s</b></a>' % (prev["id"], esc(t["prev"]), esc(prev["when"][l]))) if prev
             else ('<a class="pv" href="@como"><span>← %s</span><b>%s</b></a>' % (esc(t["prev"]), esc(t["eye"]))))
    # after: on a phone a big card at the end, with the next moment's icon and what it answers
    o.append(('<a class="nx" href="@m/%s"><i class="nic">%s</i><span>%s →</span><b>%s</b><small class="nt">%s</small></a>'
              % (nxt["id"], svg(ICONS.get(nxt["icon"], nxt["icon"])), esc(t["next"]), esc(nxt["when"][l]), esc(nxt["title"][l]))) if nxt
             else ('<a class="nx end" href="@instalar"><span>%s →</span><b>%s</b></a>' % (esc(t["endH"]), esc(t["inst"]))))
    o.append('</nav></section></main>')
    o.append(fab(l, idx) + day_sheet(l, idx))
    return "".join(o)


def day_line(l, root):
    """the way in (como-funciona/): the moments as a line of the day, from the night before to home, each with its hour in
    the demo morning (DAY), its icon, its real screen (Garmin first, the phone at home), its title and its line; down the
    left on a phone, down the middle on a wide screen with the moments at one side and the other"""
    t = TX[l]
    o = ['<ol class="dline">']
    for m in MOMENTS:
        hour, pic, kind = DAY[m["id"]]
        o.append('<li><a href="@m/%s"><span class="stop">%s</span><span class="t">%s%s</span><span class="card">'
                 '<span class="pic %s"><img src="%sweb/%s-%s.webp" alt="" loading="lazy"></span><span class="txt"><b>%s</b><small>%s</small>'
                 '<span class="go">%s</span></span></span></a></li>'
                 % (m["id"], svg(ICONS.get(m["icon"], m["icon"])), ('<b>%s</b>' % hour) if hour else "", esc(m["when"][l]),
                    kind, root, pic, l, esc(m["title"][l]), esc(m["line"][l]), esc(t["see"])))
    o.append('</ol>')
    return "".join(o)


def moment_words():
    """the home page's strip of the moments, in data-t words (the home page is written in Spanish, then in each language)"""
    w = {}
    for i, m in enumerate(MOMENTS):
        for k in ("when", "title", "line"):
            w["m%d%s" % (i + 1, k)] = {"en": m[k]["en"], "pt": m[k]["pt"]}
    return w


def home_strip():
    """the moments on the home page, each card with a few silent seconds of its moment (video/pasos, tools/clips.py)
    over its poster: the poster an image that loads lazily, the clip only once the card is on screen (web/site.js), never
    with reduced motion or Save-Data; a slide sideways on a phone, four columns on a wide screen. A moment the day's
    video doesn't show (Volviendo: no clip in tools/clips.py) has its real screen, still (DAY's, Garmin first)"""
    o = ['<ol class="clips7">']
    for i, m in enumerate(MOMENTS):
        mid, n = m["id"], i + 1
        if mid in CLIPS:
            media = ('<span class="media"><img src="video/pasos/%s_es.jpg" data-img="video/pasos/%s_{l}.jpg" width="360" height="450" alt="" loading="lazy">'
                     '<video muted playsinline loop preload="none" data-clip="video/pasos/%s_{l}.mp4" aria-hidden="true" tabindex="-1"></video>' % (mid, mid, mid))
        else:
            pic = DAY[mid][1]
            media = ('<span class="media still"><img src="web/%s-es.webp" data-img="web/%s-{l}.webp" width="753" height="751" alt="" loading="lazy">'
                     % (pic, pic))
        o.append('<li><a href="@m/%s">%s<span class="n">%d</span></span><span class="txt"><span class="when" data-t="m%dwhen">%s</span>'
                 '<b data-t="m%dtitle">%s</b><small data-t="m%dline">%s</small><span class="go" data-t="seeHow">Ver cómo →</span></span></a></li>'
                 % (mid, media, n, n, esc(m["when"]["es"]), n, esc(m["title"]["es"]), n, esc(m["line"]["es"])))
    o.append('</ol><p class="swipe7" data-t="swipe7">Desliza para ver los %s →</p>' % ("ocho" if len(MOMENTS) == 8 else len(MOMENTS)))
    return "".join(o)


def moments_pages():
    n = 0
    for idx, m in enumerate(MOMENTS):
        path = "como-funciona/%s.html" % m["id"]
        body = {l: links('<div data-l="%s">%s</div>' % (l, moment(l, idx, m, path, "../")), path) for l in LANGS}
        meta = {"nav": "como", "og": m.get("og", "web/foto-azul.jpg"),
                "title": {l: "%s · %s: %s" % (TX[l]["eyeT"], m["when"][l], m["title"][l]) for l in LANGS},
                "desc": {l: m["lead"][l] for l in LANGS}}
        n += write(path, meta, body, css='<link rel="stylesheet" href="../web/pasos.css?v=%s">' % V,
                   js='<script src="../web/pasos.js?v=%s"></script>' % V)
    # the way in: what it is, the moments to pick from, and how the colors read
    path = "como-funciona/index.html"
    _, sem = read_page("_semaforo")
    o = {}
    for l in LANGS:
        t = TX[l]
        o[l] = ('<div data-l="%s"><main class="wrap"><section class="intro">%s<span class="eyebrow">%s</span><h1>%s</h1><p class="lead">%s</p>%s'
                 '<div class="actions" style="margin-top:22px"><a class="btn" href="@m/%s">%s</a></div></section></main></div>'
                 % (l, crumbs("como"), esc(t["eye"]), t["h1"], esc(t["lead"]),
                    # no «Muy pronto» here (10/12/2026, «no parece ir»): nothing on this page carries it, and on a
                    # moment's page it is on the picture itself
                    day_line(l, "../"), MOMENTS[0]["id"], esc(t["start"])))
    body = {l: links(o[l] + '\n<main class="wrap">\n' + sem + "\n" + next_cards("como", "../") + "\n</main>", path) for l in LANGS}
    meta = {"nav": "como", "og": "web/foto-azul.jpg", "title": {l: TX[l]["title"] for l in LANGS}, "desc": {l: TX[l]["desc"] for l in LANGS}}
    n += write(path, meta, body, css='<link rel="stylesheet" href="../web/pasos.css?v=%s">' % V)
    return n


def redirect_funciones():
    """funciones.html (1/12/2026 and before) now lives in como-funciona/: #es-agua → como-funciona/agua.html, #en-agua →
    en/como-funciona/agua.html"""
    ids = [m["id"] for m in MOMENTS]
    s = ('<!doctype html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n<title>Surf Dawn · Cómo funciona</title>\n'
         '<meta name="robots" content="noindex">\n<link rel="canonical" href="https://surfdawn.app/como-funciona/">\n'
         '<!-- Written by tools/site_gen.py: «Qué hace» (funciones.html) is now «Cómo funciona», one page per moment. -->\n'
         '<script>(function () { var h = location.hash.match(/^#(es|en|pt)(?:-([a-z]+))?/), ids = %s, m = h && (h[2] === "cuando" ? "entrenar" : h[2]);\n'
         '  location.replace((h && h[1] !== "es" ? h[1] + "/" : "") + "como-funciona/" + (m && ids.indexOf(m) >= 0 ? m + ".html" : "")); })();</script>\n'
         '<noscript><meta http-equiv="refresh" content="0; url=como-funciona/"></noscript>\n</head>\n<body>\n'
         '<p><a href="como-funciona/">Cómo funciona</a></p>\n</body>\n</html>\n' % json.dumps(ids))
    open(os.path.join(ROOT, "funciones.html"), "w", encoding="utf-8").write(s)


# the home page's old addresses: each part of the long page now has its own
HOME_MOVED = {"dia": "como-funciona/", "funciones": "como-funciona/", "semaforo": "como-funciona/#semaforo",
              "entrenar": "entrenar.html", "fotos": "fotos.html", "garmin": "garmin.html", "apple": "apple.html",
              "android": "android.html", "preguntas": "preguntas.html", "instalar": "instalar.html"}


def clases():
    """clases/index.html is edited by hand (the link a school sends its students), but its web/ files carry ?v= as the
    pages' do: their hash, and V for the CSS, written again in place on each run."""
    f = os.path.join(ROOT, "clases", "index.html")
    s = open(f, encoding="utf-8").read()
    t = re.sub(r'((?:web|video)/[A-Za-z0-9_{}./-]+\.(?:css|webp|jpg|jpeg|png|gif|svg|mp4))\?v=[0-9a-f]+', r"\1", s)
    t = stamped(t).replace('web/site.css"', 'web/site.css?v=%s"' % V)
    if t != s:
        open(f, "w", encoding="utf-8").write(t)


def main():
    n = 0
    nav_svg()
    mw = moment_words()
    for name in PAGES:
        meta, body = read_page(name)
        path = "index.html" if name == "index" else name + ".html"
        body = body.replace("<!--CRUMBS-->", crumbs(name)).replace("<!--NEXT-->", next_cards(name) if name in NEXT else "")
        head = ""
        if name == "index":
            body = body.replace("<!--MOMENTS-->", open(os.path.join(SITE, "pages", "_dia.html"), encoding="utf-8").read().replace("<!--LIST-->", home_strip()))
            head = ('<script>(function () { var m = %s, h = location.hash.slice(1); if (m[h] && !window.SDGO) { var u = m[h].split("#");\n'
                    '  location.replace(u[0] + location.search + (u[1] ? "#" + u[1] : "")); } })();</script>\n' % json.dumps(HOME_MOVED))
        n += write(path, meta, links(body, path), extra_words=mw, head=head)
    n += moments_pages()
    redirect_funciones()
    clases()
    import picos
    spots, size = picos.build(write, links, rel, stamp)
    sitemap([("index.html" if p == "index" else p + ".html") for p in PAGES]
            + ["como-funciona/index.html"] + ["como-funciona/%s.html" % m["id"] for m in MOMENTS] + spots)
    print("%d pages + %d moments + the way in, %d KB, version %s; %d of the spots (tools/picos.py), %d KB"
          % (len(PAGES), len(MOMENTS), n // 1024, V, len(spots), size // 1024))


if __name__ == "__main__":
    main()
