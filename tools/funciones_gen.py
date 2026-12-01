# -*- coding: utf-8 -*-
"""funciones.html, the page with every feature, from funciones_data.py (the texts, in es, en and pt) and
funciones_tpl.html (the head, the styles, the bar, the footer and the script):

    python3 tools/funciones_gen.py

Change the texts in funciones_data.py, never in funciones.html, and run it again: it rewrites the whole page. When a
version reaches the stores, take soon=True off what it brings; when an app gains something, add it to its group."""
import html
import os
import sys

sys.dont_write_bytecode = True  # no __pycache__ in the site
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from funciones_data import SECTIONS  # noqa: E402

LANGS = ("es", "en", "pt")
ALT = {
    "aw-pronostico": ("Pronóstico de surf hora por hora en el Apple Watch", "Hour-by-hour surf forecast on the Apple Watch", "Previsão de surf hora a hora no Apple Watch"),
    "iphone-pronostico": ("Pronóstico de surf de los picos cercanos en Surf Dawn para iPhone", "Surf forecast for nearby spots in Surf Dawn for iPhone", "Previsão de surf dos picos próximos no Surf Dawn para iPhone"),
    "wear-pronostico": ("Pronóstico de surf hora por hora en un reloj Wear OS", "Hour-by-hour surf forecast on a Wear OS watch", "Previsão de surf hora a hora num relógio Wear OS"),
    "aw-aviso": ("Aviso de la mañana con el mejor pico, en el Apple Watch", "Morning alert with the best spot, on the Apple Watch", "Alerta da manhã com o melhor pico, no Apple Watch"),
    "g-aviso": ("Aviso de la mañana con el mejor pico, en un Garmin", "Morning alert with the best spot, on a Garmin", "Alerta da manhã com o melhor pico, num Garmin"),
    "wear-hoy": ("Los mejores picos de hoy en un reloj Wear OS", "Today's best spots on a Wear OS watch", "Os melhores picos de hoje num relógio Wear OS"),
    "g-inicio": ("Sesión lista para entrar al agua, en un Garmin", "Session ready to paddle out, on a Garmin", "Sessão pronta para entrar na água, num Garmin"),
    "aw-inicio": ("Sesión lista para entrar al agua, en el Apple Watch", "Session ready to paddle out, on the Apple Watch", "Sessão pronta para entrar na água, no Apple Watch"),
    "wear-inicio": ("Sesión lista para entrar al agua, en un reloj Wear OS", "Session ready to paddle out, on a Wear OS watch", "Sessão pronta para entrar na água, num relógio Wear OS"),
    "g-sesion": ("La app Sesión en un Garmin, contando las olas en el agua", "The Session app on a Garmin, counting the waves in the water", "O app Sessão num Garmin, contando as ondas na água"),
    "g-takeoff": ("La brújula de Take-off en un Garmin: la zona de take-off y la entrada", "The Take-off compass on a Garmin: the take-off zone and the entry", "A bússola de Take-off num Garmin: a zona de take-off e a entrada"),
    "aw-sesion": ("Sesión de surf en el Apple Watch, contando las olas", "Surf session on the Apple Watch, counting the waves", "Sessão de surf no Apple Watch, contando as ondas"),
    "g-resumen": ("Resumen de una sesión de surf en un Garmin", "Summary of a surf session on a Garmin", "Resumo de uma sessão de surf num Garmin"),
    "aw-resumen": ("Resumen de una sesión de surf en el Apple Watch", "Summary of a surf session on the Apple Watch", "Resumo de uma sessão de surf no Apple Watch"),
    "wear-olas": ("Las olas de una sesión de surf en un reloj Wear OS", "The waves of a surf session on a Wear OS watch", "As ondas de uma sessão de surf num relógio Wear OS"),
    "iphone-sesion": ("Una sesión de surf con cada ola en el mapa, en el iPhone", "A surf session with every wave on the map, on the iPhone", "Uma sessão de surf com cada onda no mapa, no iPhone"),
    "android-sesion": ("Una sesión de surf con cada ola en el mapa, en Android", "A surf session with every wave on the map, on Android", "Uma sessão de surf com cada onda no mapa, no Android"),
    "fotos-albumes": ("Los álbumes del día en Surf Dawn, cada uno con las fotos que pueden ser tuyas", "The day's albums in Surf Dawn, each with the photos that may be yours", "Os álbuns do dia no Surf Dawn, cada um com as fotos que podem ser suas"),
    "fotos-ficha": ("La ficha de @vistaleste en Surf Dawn: su foto, su logo, su Instagram y sus álbumes", "@vistaleste's page in Surf Dawn: his photo, his logo, his Instagram and his albums", "A página de @vistaleste no Surf Dawn: a foto, o logo, o Instagram e os álbuns dele"),
    "iphone-records": ("Tus récords en el iPhone, cada uno con tu normal", "Your records on the iPhone, each with your usual", "Seus recordes no iPhone, cada um com o seu normal"),
    "iphone-outlook": ("Cómo viene: los próximos 16 días contra lo normal, en el iPhone", "What's coming: the next 16 days against usual, on the iPhone", "O que vem aí: os próximos 16 dias contra o normal, no iPhone"),
    "g-pre": ("Rutina de calentamiento pre-surf en un Garmin", "Pre-surf warm-up routine on a Garmin", "Rotina de aquecimento pré-surf num Garmin"),
    "aw-post": ("Rutina de estiramiento post-surf en el Apple Watch", "Post-surf stretching routine on the Apple Watch", "Rotina de alongamento pós-surf no Apple Watch"),
    "g-apnea": ("Entrenamiento de apnea en un Garmin", "Breath-hold training on a Garmin", "Treino de apneia num Garmin"),
    "g-esfera": ("Esfera de surf de Surf Dawn en un Garmin, con las olas, el viento y la marea", "Surf Dawn's surf watch face on a Garmin, with the waves, the wind and the tide", "Mostrador de surf do Surf Dawn num Garmin, com as ondas, o vento e a maré"),
    "aw-widgets": ("Complicaciones de Surf Dawn en una esfera del Apple Watch", "Surf Dawn complications on an Apple Watch face", "Complicações do Surf Dawn num mostrador do Apple Watch"),
    "g-olas": ("Campo de datos Olas y viento en un Garmin", "Waves and wind data field on a Garmin", "Campo de dados Ondas e vento num Garmin"),
}
PL = {"G": "Garmin", "A": "Apple Watch", "W": "Wear OS", "I": "iPhone", "D": "Android"}
ORDER = "GAWID"

TX = {
    "es": {"eye": "Todo lo que hace", "h1": "Surf Dawn, <em>función por función.</em>",
           "lead": "Todo lo que puedes hacer y ver en las apps, ordenado por lo que quieres hacer: elegir cuándo y dónde entrar, surfear, volver a ver tus olas y tus fotos, entrenar. Cada función dice en qué relojes y teléfonos está.",
           "legend": "Dónde está cada función:", "beta": "Android y Wear OS están en prueba antes de salir en Google Play (<a href=\"testers.html#es\">súmate</a>).",
           "soon": "Muy pronto", "soonL": "ya en prueba; sale con las próximas versiones de las apps.",
           "toc": "En esta página", "open": "Abrir todo", "close": "Cerrar todo", "n": "funciones",
           "endH": "¿Lo pruebas?", "endP": "Gratis, sin publicidad y sin cuentas, en Garmin, Apple Watch, Wear OS, iPhone y Android. Cada app, en detalle, en el manual.",
           "inst": "Instalar gratis", "man": "El manual en PDF", "pdf": "https://scgm11.github.io/surf-dawn-data/manual/Surf-Dawn-manual.pdf"},
    "en": {"eye": "Everything it does", "h1": "Surf Dawn, <em>feature by feature.</em>",
           "lead": "Everything you can do and see in the apps, grouped by what you want to do: choose when and where to paddle out, surf, look back at your waves and photos, train. Each feature says which watches and phones have it.",
           "legend": "Where each feature is:", "beta": "Android and Wear OS are in testing before they reach Google Play (<a href=\"testers.html#en\">join</a>).",
           "soon": "Coming soon", "soonL": "already in testing; it comes with the apps' next versions.",
           "toc": "On this page", "open": "Open all", "close": "Close all", "n": "features",
           "endH": "Want to try it?", "endP": "Free, no ads and no accounts, on Garmin, Apple Watch, Wear OS, iPhone and Android. Every app, in detail, in the manual.",
           "inst": "Install for free", "man": "The manual (PDF)", "pdf": "https://scgm11.github.io/surf-dawn-data/manual/Surf-Dawn-manual-en.pdf"},
    "pt": {"eye": "Tudo o que faz", "h1": "Surf Dawn, <em>função por função.</em>",
           "lead": "Tudo o que você pode fazer e ver nos apps, organizado pelo que você quer fazer: escolher quando e onde entrar, surfar, rever as suas ondas e as suas fotos, treinar. Cada função diz em quais relógios e celulares está.",
           "legend": "Onde está cada função:", "beta": "Android e Wear OS estão em teste antes de chegar ao Google Play (<a href=\"testers.html#pt\">participe</a>).",
           "soon": "Em breve", "soonL": "já em teste; chega com as próximas versões dos apps.",
           "toc": "Nesta página", "open": "Abrir tudo", "close": "Fechar tudo", "n": "funções",
           "endH": "Vamos testar?", "endP": "Grátis, sem anúncios e sem conta, no Garmin, Apple Watch, Wear OS, iPhone e Android. Cada app, em detalhe, no manual.",
           "inst": "Instalar grátis", "man": "O manual em PDF", "pdf": "https://scgm11.github.io/surf-dawn-data/manual/Surf-Dawn-manual-pt.pdf"},
}

GLYPH = {  # the web's own glyphs (index.html), not the brands' logos
    "G": '<svg class="gl" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="6"/><path d="M9 6.2V3h6v3.2M9 17.8V21h6v-3.2M18.3 9.6l1.4-.7M18.3 14.4l1.4.7M5.7 9.6l-1.4-.7M5.6 12H4.1M5.7 14.4l-1.4.7"/></svg>',
    "A": '<svg class="gl" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6.5" y="6" width="11" height="12" rx="3.2"/><path d="M9 6V3h6v3M9 18v3h6v-3M17.5 10.3h1.4"/></svg>',
    "W": '<svg class="gl" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="6"/><path d="M9 6.2V3h6v3.2M9 17.8V21h6v-3.2M18 12h1.7"/></svg>',
    "I": '<svg class="gl" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="7" y="2.5" width="10" height="19" rx="2.8"/><path d="M10.6 5.4h2.8"/></svg>',
    "D": '<svg class="gl" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2.5 18.5a9.5 9.5 0 0 1 19 0z"/><path d="M7.8 10.4 5.9 6.6M16.2 10.4l1.9-3.8"/><circle cx="8.6" cy="14.8" r="1.25" fill="currentColor" stroke="none"/><circle cx="15.4" cy="14.8" r="1.25" fill="currentColor" stroke="none"/></svg>',
}


def chip(c):
    """A platform's chip: its glyph from the page's sprite (SPRITE, once at the top) and its name."""
    beta = "<i>beta</i>" if c in "WD" else ""
    return '<span class="pl"><svg class="gl" aria-hidden="true"><use href="#gl-%s"/></svg>%s%s</span>' % (c, PL[c], beta)


def sprite():
    """The five glyphs as symbols, so each chip uses them instead of repeating the drawing."""
    out = ['<svg width="0" height="0" style="position:absolute" aria-hidden="true">']
    for c in ORDER:
        g = GLYPH[c]
        inner = g[g.index(">") + 1:g.rindex("</svg>")]
        out.append('<symbol id="gl-%s" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">%s</symbol>' % (c, inner))
    out.append('</svg>')
    return "".join(out)


def chips(p):
    return '<div class="pls">%s</div>' % "".join(chip(c) for c in ORDER if c in p)


def esc(s):
    return html.escape(s, quote=False)


def block(l):
    t = TX[l]
    o = []
    o.append('<div data-l="%s">' % l)
    # the index
    o.append('<nav class="toc" aria-label="%s"><div class="tochead"><span class="eyebrow">%s</span>'
             '<span class="ctl"><button type="button" data-all="1">%s</button><button type="button" data-all="0">%s</button></span></div><ol>' % (esc(t["toc"]), esc(t["toc"]), esc(t["open"]), esc(t["close"])))
    for sec in SECTIONS:
        o.append('<li><a href="#%s-%s"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="%s"/></svg><span>%s</span><small>%d</small></a></li>'
                 % (l, sec["id"], sec["icon"], esc(sec["t"][l]), len(sec["items"])))
    o.append('</ol></nav>')
    for sec in SECTIONS:
        o.append('<details class="grp" id="%s-%s" open>' % (l, sec["id"]))
        o.append('<summary><span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="%s"/></svg></span>'
                 '<span class="st"><h2>%s</h2><span class="sl">%s</span></span><span class="cnt">%d %s</span></summary>'
                 % (sec["icon"], esc(sec["t"][l]), esc(sec["lead"][l]), len(sec["items"]), t["n"]))
        o.append('<div class="body">')
        if sec["imgs"]:
            o.append('<div class="shots">')
            for src, w, h, key in sec["imgs"]:
                o.append('<img src="%s" width="%d" height="%d" alt="%s" loading="lazy">' % (src.replace("{l}", l), w, h, html.escape(ALT[key][LANGS.index(l)])))
            o.append('</div>')
        o.append('<ul class="items">')
        for item in sec["items"]:
            title, desc = item[l]
            soon = '<span class="soon">%s</span>' % esc(t["soon"]) if item["soon"] else ""
            o.append('<li%s><h3>%s%s</h3><p>%s</p>%s</li>' % (' class="later"' if item["soon"] else "", esc(title), soon, esc(desc), chips(item["p"])))
        o.append('</ul></div></details>')
    o.append('<section class="end"><h2>%s</h2><p>%s</p><div class="actions"><a class="btn" href="./?lang=%s#instalar">%s</a>'
             '<a class="btn ghost" href="%s">%s</a></div></section>' % (esc(t["endH"]), esc(t["endP"]), l, esc(t["inst"]), t["pdf"], esc(t["man"])))
    o.append('</div>')
    return "\n".join(o)


def hero(l):
    t = TX[l]
    leg = "".join(chip(c) for c in ORDER)
    return ('<div data-l="%s"><span class="eyebrow">%s</span><h1>%s</h1><p class="lead">%s</p>'
            '<div class="legend"><span>%s</span><div class="pls">%s</div>'
            '<p><span class="soon">%s</span> %s</p><p class="b"><i>beta</i> %s</p></div></div>'
            % (l, esc(t["eye"]), t["h1"], esc(t["lead"]), esc(t["legend"]), leg, esc(t["soon"]), esc(t["soonL"]), t["beta"]))


def main():
    page = os.path.join(os.path.dirname(HERE), "funciones.html")
    tpl = open(os.path.join(HERE, "funciones_tpl.html"), encoding="utf-8").read()
    out = tpl.replace("<!--SPRITE-->", sprite()).replace("<!--HERO-->", "\n".join(hero(l) for l in LANGS)).replace(
        "<!--BODY-->", "\n".join(block(l) for l in LANGS))
    open(page, "w", encoding="utf-8").write(out)
    n = sum(len(s["items"]) for s in SECTIONS)
    print("%s: %d groups, %d features (%d coming soon), %d KB" % (page, len(SECTIONS), n,
          sum(1 for s in SECTIONS for i in s["items"] if i["soon"]), len(out) // 1024))


if __name__ == "__main__":
    main()
