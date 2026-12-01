# -*- coding: utf-8 -*-
"""funciones.html, everything Surf Dawn does, from funciones_data.py (the texts in es, en and pt, the screens and their
numbered spots) and funciones_tpl.html (the head, the styles, the bar, the footer and the script):

    python3 tools/funciones_gen.py

Change the texts in funciones_data.py, never in funciones.html, and run it again: it rewrites the whole page. When a
version reaches the stores, take soon=True off what it brings; when an app gains something, add it to its moment.

The page, phone first: a surf day in seven moments (a strip that slides sideways), one moment at a time; in it, its
screens (tabs that slide), each with its device (Apple Watch, Garmin, Wear OS; iPhone, Android), the picture with
numbered spots and the numbered explanations (under the picture on a phone, at both sides on a wide screen); then small
cards for what has no screen; and the previous and next moment. Without the script everything shows, one after the
other. The three languages are three blocks (data-l)."""
import html
import os
import sys

sys.dont_write_bytecode = True  # no __pycache__ in the site
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from funciones_data import MOMENTS  # noqa: E402

LANGS = ("es", "en", "pt")
PL = {"G": "Garmin", "A": "Apple Watch", "W": "Wear OS", "I": "iPhone", "D": "Android"}
ORDER = "GAWID"
PHONES = "ID"

TX = {
    "es": {"eye": "Qué hace", "h1": "Un día de surf, <em>paso a paso.</em>",
           "lead": "Siete momentos, de la noche antes a tu casa. Elige uno y mira qué hace Surf Dawn ahí, sobre la pantalla.",
           "soon": "Muy pronto", "soonL": "ya en prueba, llega con las próximas versiones.",
           "beta": "Android y Wear OS están en prueba antes de salir en Google Play (<a href=\"testers.html#es\">súmate</a>).",
           "step": "Paso %d de 7", "moments": "Los siete momentos", "screens": "Pantallas", "device": "Aparato",
           "more": "Además", "only": "Solo en", "usual": "Salvo que diga otra cosa:", "prev": "Antes", "next": "Después",
           "endH": "¿Lo pruebas?", "endP": "Gratis, sin publicidad y sin cuentas, en Garmin, Apple Watch, Wear OS, iPhone y Android. Cada app, en detalle, en el manual.",
           "inst": "Instalar gratis", "man": "El manual en PDF", "pdf": "https://scgm11.github.io/surf-dawn-data/manual/Surf-Dawn-manual.pdf"},
    "en": {"eye": "What it does", "h1": "A surf day, <em>step by step.</em>",
           "lead": "Seven moments, from the night before to back home. Pick one and see what Surf Dawn does there, on the screen.",
           "soon": "Coming soon", "soonL": "already in testing, it comes with the next versions.",
           "beta": "Android and Wear OS are in testing before they reach Google Play (<a href=\"testers.html#en\">join</a>).",
           "step": "Step %d of 7", "moments": "The seven moments", "screens": "Screens", "device": "Device",
           "more": "Also", "only": "Only on", "usual": "Unless it says otherwise:", "prev": "Before", "next": "After",
           "endH": "Want to try it?", "endP": "Free, no ads and no accounts, on Garmin, Apple Watch, Wear OS, iPhone and Android. Every app, in detail, in the manual.",
           "inst": "Install for free", "man": "The manual (PDF)", "pdf": "https://scgm11.github.io/surf-dawn-data/manual/Surf-Dawn-manual-en.pdf"},
    "pt": {"eye": "O que faz", "h1": "Um dia de surf, <em>passo a passo.</em>",
           "lead": "Sete momentos, da noite anterior até em casa. Escolha um e veja o que o Surf Dawn faz ali, na tela.",
           "soon": "Em breve", "soonL": "já em teste, chega com as próximas versões.",
           "beta": "Android e Wear OS estão em teste antes de chegar ao Google Play (<a href=\"testers.html#pt\">participe</a>).",
           "step": "Passo %d de 7", "moments": "Os sete momentos", "screens": "Telas", "device": "Aparelho",
           "more": "Também", "only": "Só no", "usual": "Se não disser outra coisa:", "prev": "Antes", "next": "Depois",
           "endH": "Vamos testar?", "endP": "Grátis, sem anúncios e sem conta, no Garmin, Apple Watch, Wear OS, iPhone e Android. Cada app, em detalhe, no manual.",
           "inst": "Instalar grátis", "man": "O manual em PDF", "pdf": "https://scgm11.github.io/surf-dawn-data/manual/Surf-Dawn-manual-pt.pdf"},
}

GLYPH = {  # the web's own glyphs (index.html), not the brands' logos
    "G": '<circle cx="12" cy="12" r="6"/><path d="M9 6.2V3h6v3.2M9 17.8V21h6v-3.2M18.3 9.6l1.4-.7M18.3 14.4l1.4.7M5.7 9.6l-1.4-.7M5.6 12H4.1M5.7 14.4l-1.4.7"/>',
    "A": '<rect x="6.5" y="6" width="11" height="12" rx="3.2"/><path d="M9 6V3h6v3M9 18v3h6v-3M17.5 10.3h1.4"/>',
    "W": '<circle cx="12" cy="12" r="6"/><path d="M9 6.2V3h6v3.2M9 17.8V21h6v-3.2M18 12h1.7"/>',
    "I": '<rect x="7" y="2.5" width="10" height="19" rx="2.8"/><path d="M10.6 5.4h2.8"/>',
    "D": '<path d="M2.5 18.5a9.5 9.5 0 0 1 19 0z"/><path d="M7.8 10.4 5.9 6.6M16.2 10.4l1.9-3.8"/><circle cx="8.6" cy="14.8" r="1.25" fill="currentColor" stroke="none"/><circle cx="15.4" cy="14.8" r="1.25" fill="currentColor" stroke="none"/>',
}
ICONS = {  # the cards' icons, Tabler-like strokes
    "lupa": "M10 17a7 7 0 1 0 0-14a7 7 0 0 0 0 14M21 21l-6-6",
    "estrella": "M12 3l2.8 5.7 6.2.9-4.5 4.4 1.1 6.2L12 17.3 6.4 20.2l1.1-6.2L3 9.6l6.2-.9z",
    "regla": "M3 17L17 3l4 4L7 21zM7 13l2 2M10 10l2 2M13 7l2 2",
    "capas": "M12 3l9 5-9 5-9-5zM3 13l9 5 9-5",
    "info": "M12 21a9 9 0 1 0 0-18a9 9 0 0 0 0 18M12 8h.01M11 12h1v5h1",
    "nube": "M7 18a4.5 4.5 0 0 1-.5-9A6 6 0 0 1 18 9.5a4 4 0 0 1-1 8.5z",
    "alarma": "M12 20a7 7 0 1 0 0-14a7 7 0 0 0 0 14M12 10v3l2 2M5 4L3 6M19 4l2 2",
    "silencio": "M6 16v-5a6 6 0 0 1 9.5-4.9M18 11v5l2 2H8M10 20a2 2 0 0 0 4 0M3 3l18 18",
    "casa": "M3 11l9-7 9 7M5 10v10h14V10M10 20v-5h4v5",
    "dedo": "M9 11V5a1.5 1.5 0 0 1 3 0v5M12 10V4a1.5 1.5 0 0 1 3 0v6M15 10V6a1.5 1.5 0 0 1 3 0v8a6 6 0 0 1-6 6h-1a6 6 0 0 1-5-2.7L3.5 13a1.5 1.5 0 0 1 2.4-1.8L9 14",
    "reloj": "M12 18a6 6 0 1 0 0-12a6 6 0 0 0 0 12M9 6.2V3h6v3.2M9 17.8V21h6v-3.2M12 9.5V12l1.6 1.2",
    "pin": "M12 21s-6-5.3-6-10a6 6 0 0 1 12 0c0 4.7-6 10-6 10zM12 13a2 2 0 1 0 0-4a2 2 0 0 0 0 4",
    "ondas": "M2 12c2.5 0 2.5-2 5-2s2.5 2 5 2 2.5-2 5-2 2.5 2 5 2M2 17c2.5 0 2.5-2 5-2s2.5 2 5 2 2.5-2 5-2 2.5 2 5 2",
    "ajustes": "M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12M20 18h0M14 4v4M8 10v4M16 16v4",
    "marea": "M3 15c3-4 6-4 9 0s6 4 9 0M12 3v6M9 6l3 3 3-3",
    "trofeo": "M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0zM7 6H4a3 3 0 0 0 3 4M17 6h3a3 3 0 0 1-3 4",
    "barras": "M4 20V10M10 20V4M16 20v-8M22 20H2",
    "check": "M5 12l5 5L20 7",
    "pausa": "M9 5v14M15 5v14",
    "mano": "M8 13V5.5a1.5 1.5 0 0 1 3 0V12M11 11.5v-7a1.5 1.5 0 0 1 3 0V12M14 6.5a1.5 1.5 0 0 1 3 0V13M17 8.5a1.5 1.5 0 0 1 3 0V15a6 6 0 0 1-6 6h-2a6 6 0 0 1-5-2.7L4.2 14.5a1.5 1.5 0 0 1 2.5-1.6L8 15",
    "escudo": "M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6zM9 12l2 2 4-4",
    "telefono": "M7 2.5h10a2 2 0 0 1 2 2v15a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-15a2 2 0 0 1 2-2zM11 18h2",
    "etiqueta": "M4 4h7l9 9-7 7-9-9zM8.5 8.5h.01",
    "lista": "M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01",
    "corazon": "M19.5 12.6L12 20l-7.5-7.4A5 5 0 1 1 12 6a5 5 0 1 1 7.5 6.6",
    "tabla": "M12 2c3 3 4.5 8 4.5 11S15 20 12 22c-3-2-4.5-6-4.5-9S9 5 12 2zM12 6v14",
    "lapiz": "M4 20h4L19 9a2.8 2.8 0 0 0-4-4L4 16zM13.5 6.5l4 4",
    "persona": "M12 11a4 4 0 1 0 0-8a4 4 0 0 0 0 8M5 21v-2a5 5 0 0 1 5-5h4a5 5 0 0 1 5 5v2",
    "mensaje": "M4 20l1.3-3.9A8 8 0 1 1 8.7 19z",
    "foto": "M3 7h4l2-3h6l2 3h4v13H3zM12 17a4 4 0 1 0 0-8a4 4 0 0 0 0 8",
    "mapa": "M3 7l6-3 6 3 6-3v13l-6 3-6-3-6 3zM9 4v13M15 7v13",
    "calendario": "M4 5h16v16H4zM16 3v4M8 3v4M4 11h16",
    "mundo": "M12 21a9 9 0 1 0 0-18a9 9 0 0 0 0 18M3.6 9h16.8M3.6 15h16.8M12 3a15 15 0 0 1 0 18M12 3a15 15 0 0 0 0 18",
    "pulso": "M3 12h3l3-7 4 14 3-7h5",
    "burbuja": "M12 21a5 5 0 1 0 0-10a5 5 0 0 0 0 10M17.5 9a2.5 2.5 0 1 0 0-5a2.5 2.5 0 0 0 0 5M7.5 7a1.5 1.5 0 1 0 0-3a1.5 1.5 0 0 0 0 3",
    "alerta": "M12 3l10 18H2zM12 10v4M12 17.5v.01",
    "anillos": "M12 21a9 9 0 1 0 0-18a9 9 0 0 0 0 18M12 16a4 4 0 1 0 0-8a4 4 0 0 0 0 8",
    "enlace": "M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1",
    "idioma": "M4 5h7M7.5 3v2M5.5 11c2.5-1.5 4-4 4-6M5 9c.7 1.3 2 2.5 4 3M12 20l4-9 4 9M13.5 17h5",
    "termometro": "M10 13.5V5a2 2 0 0 1 4 0v8.5a4 4 0 1 1-4 0zM12 9v6",
    "paleta": "M12 21a9 9 0 1 1 9-9c0 2-1.5 3-3.5 3H15a2 2 0 0 0-1.5 3.3A1.6 1.6 0 0 1 12 21zM7.5 11h.01M10 7.5h.01M14.5 7.5h.01",
    "radar": "M12 21a9 9 0 1 0 0-18a9 9 0 0 0 0 18M12 16a4 4 0 1 0 0-8a4 4 0 0 0 0 8M12 12l6-6",
    "libro": "M3 19a9 9 0 0 1 9 0a9 9 0 0 1 9 0M3 6a9 9 0 0 1 9 0a9 9 0 0 1 9 0M3 6v13M12 6v13M21 6v13",
    "regalo": "M4 8h16v4H4zM5 12v9h14v-9M12 8v13M12 8C10 4 7 4 7 6s3 2 5 2c2 0 5 0 5-2s-3-2-5 2",
}


def esc(s):
    return html.escape(s, quote=False)


def attr(s):
    return html.escape(s, quote=True)


def svg(path, cls="ic"):
    return ('<svg class="%s" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true"><path d="%s"/></svg>' % (cls, path))


def chip(c):
    beta = "<i>beta</i>" if c in "WD" else ""
    return '<span class="pl"><svg class="gl" aria-hidden="true"><use href="#gl-%s"/></svg>%s%s</span>' % (c, PL[c], beta)


def chips(p):
    return '<span class="pls">%s</span>' % "".join(chip(c) for c in ORDER if c in p)


def sprite():
    out = ['<svg width="0" height="0" style="position:absolute" aria-hidden="true">']
    for c in ORDER:
        out.append('<symbol id="gl-%s" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
                   'stroke-linecap="round" stroke-linejoin="round">%s</symbol>' % (c, GLYPH[c]))
    out.append('</svg>')
    return "".join(out)


def later(device):
    """Whether a screen's picture on that device isn't in the stores yet."""
    return len(device) > 5 and device[5].get("soon")


def soon_tag(l):
    return '<span class="soon">%s</span>' % esc(TX[l]["soon"])


def screen(l, m, s, first):
    t = TX[l]
    codes = [d[0] for d in s["devices"]]
    o = ['<article class="scr" data-s="%s" id="%s-%s-%s">' % (s["id"], l, m["id"], s["id"])]
    o.append('<h3 class="sname">%s</h3>' % esc(s["name"][l]))
    if len(codes) > 1:
        o.append('<div class="devs" role="group" aria-label="%s">%s</div>' % (attr(t["device"]), "".join(
            '<button type="button" data-d="%s"><svg class="gl" aria-hidden="true"><use href="#gl-%s"/></svg>%s%s%s</button>'
            % (d[0], d[0], PL[d[0]], "<i>beta</i>" if d[0] in "WD" else "", soon_tag(l) if later(d) else "") for d in s["devices"])))
    n = len(s["spots"])
    o.append('<div class="ann" style="--rows:%d">' % ((n + 1) // 2))
    for k, (code, src, w, h, pos, *_) in enumerate(s["devices"]):
        dots = "".join('<span class="dot" style="left:%s%%;top:%s%%">%d</span>' % (xy[0], xy[1], i + 1)
                       for i, xy in enumerate(pos) if xy is not None)
        kind = "ph" if code in PHONES else ("rd" if w == h else "sq")
        eager = first and k == 0
        badge = ('<span class="fsoon">%s</span>' % soon_tag(l)) if later(s["devices"][k]) else ""
        o.append('<figure class="fig %s" data-d="%s"><div class="spots"><img src="%s" width="%d" height="%d" alt="%s"%s>%s%s</div>'
                 '<figcaption><svg class="gl" aria-hidden="true"><use href="#gl-%s"/></svg>%s</figcaption></figure>'
                 % (kind, code, src.replace("{l}", l), w, h, attr("%s · %s" % (s["name"][l], PL[code])),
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


def moment(l, idx, m):
    t = TX[l]
    o = ['<section class="mom" id="%s-%s" data-m="%s" aria-labelledby="%s-%s-h">' % (l, m["id"], m["id"], l, m["id"])]
    o.append('<div class="mhead"><span class="n">%s · %s</span><h2 id="%s-%s-h">%s</h2><p>%s</p></div>'
             % (esc(t["step"] % (idx + 1)), esc(m["when"][l]), l, m["id"], esc(m["h2"][l]), esc(m["lead"][l])))
    if len(m["screens"]) > 1:
        o.append('<div class="tabs" role="tablist" aria-label="%s">%s</div>' % (attr(t["screens"]), "".join(
            '<button type="button" role="tab" data-s="%s"><i>%d</i>%s</button>' % (s["id"], i + 1, esc(s["name"][l]))
            for i, s in enumerate(m["screens"]))))
    for i, s in enumerate(m["screens"]):
        o.append(screen(l, m, s, idx == 0 and i == 0))
    if m["cards"]:
        # the devices most cards are on, said once; a card on others says its own
        sets = [c["p"] for c in m["cards"]]
        usual = max(set(sets), key=sets.count)
        if sets.count(usual) < 3:
            usual = None
        o.append('<h3 class="more">%s</h3>' % esc(t["more"]))
        if usual:
            o.append('<p class="usual"><span>%s</span>%s</p>' % (esc(t["usual"]), chips(usual)))
        o.append('<ul class="cards">')
        for c in m["cards"]:
            title, line = c[l]
            o.append('<li class="card%s">%s<b>%s%s</b><p>%s</p>%s</li>' % (" later" if c["soon"] else "", svg(ICONS[c["icon"]]),
                     esc(title), soon_tag(l) if c["soon"] else "", esc(line), "" if c["p"] == usual else chips(c["p"])))
        o.append('</ul>')
    prev = MOMENTS[idx - 1] if idx > 0 else None
    nxt = MOMENTS[idx + 1] if idx + 1 < len(MOMENTS) else None
    o.append('<nav class="pn" aria-label="%s">' % attr(t["moments"]))
    o.append(('<a class="prev" href="#%s-%s" data-go="%s"><span>← %s</span><b>%s</b></a>' % (l, prev["id"], prev["id"], esc(t["prev"]), esc(prev["when"][l]))) if prev else '<span></span>')
    o.append(('<a class="next" href="#%s-%s" data-go="%s"><span>%s →</span><b>%s</b></a>' % (l, nxt["id"], nxt["id"], esc(t["next"]), esc(nxt["when"][l]))) if nxt else '<span></span>')
    o.append('</nav></section>')
    return "".join(o)


def block(l):
    t = TX[l]
    o = ['<div data-l="%s">' % l]
    o.append('<header class="hero"><div class="wrap"><span class="eyebrow">%s</span><h1>%s</h1><p class="lead">%s</p>'
             '<p class="legend"><span>%s %s</span><span><i class="b">beta</i> %s</span></p></div></header>'
             % (esc(t["eye"]), t["h1"], esc(t["lead"]), soon_tag(l), esc(t["soonL"]), t["beta"]))
    o.append('<nav class="tl" aria-label="%s"><ol>' % attr(t["moments"]))
    for i, m in enumerate(MOMENTS):
        o.append('<li><a href="#%s-%s" data-go="%s"><span class="ring">%s<i>%d</i></span><span class="when">%s</span><b>%s</b><small>%s</small></a></li>'
                 % (l, m["id"], m["id"], svg(m["icon"]), i + 1, esc(m["when"][l]), esc(m["title"][l]), esc(m["line"][l])))
    o.append('</ol></nav><main class="wrap">')
    for i, m in enumerate(MOMENTS):
        o.append(moment(l, i, m))
    o.append('<section class="end"><h2>%s</h2><p>%s</p><div class="actions"><a class="btn" href="./?lang=%s#instalar">%s</a>'
             '<a class="btn ghost" href="%s">%s</a></div></section></main></div>' % (esc(t["endH"]), esc(t["endP"]), l, esc(t["inst"]), t["pdf"], esc(t["man"])))
    return "\n".join(o)


def counts():
    spots = sum(len(s["spots"]) for m in MOMENTS for s in m["screens"])
    cards = sum(len(m["cards"]) for m in MOMENTS)
    soon = sum(1 for m in MOMENTS for s in m["screens"] for x in s["spots"] if x["soon"]) + sum(1 for m in MOMENTS for c in m["cards"] if c["soon"])
    return spots, cards, soon


def main():
    page = os.path.join(os.path.dirname(HERE), "funciones.html")
    tpl = open(os.path.join(HERE, "funciones_tpl.html"), encoding="utf-8").read()
    out = tpl.replace("<!--SPRITE-->", sprite()).replace("<!--BODY-->", "\n".join(block(l) for l in LANGS))
    open(page, "w", encoding="utf-8").write(out)
    spots, cards, soon = counts()
    print("%s: %d moments, %d screens, %d explained spots and %d cards (%d coming soon), %d KB"
          % (page, len(MOMENTS), sum(len(m["screens"]) for m in MOMENTS), spots, cards, soon, len(out) // 1024))


if __name__ == "__main__":
    main()
