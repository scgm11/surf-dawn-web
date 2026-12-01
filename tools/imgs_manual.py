"""The site's Apple Watch, iPhone, Android and Wear OS pictures (web/aw-*, iphone-*, android-*, wear-*), drawn with the
apps' repo's tools/web_images.py (the same watch, phone and round case) but from the manual's captures (docs/screens,
es and en/ pt/), which are those of the versions in the stores, instead of the App Store and Play listings' captures:

    python3 tools/imgs_manual.py <the apps' repo> [out dir, web/ by default] [--esfera <folder>]

--esfera: the Surf Dawn watch face for the Apple Watch (aw-esfera-*), from its screen alone (esfera-modular-es.png and
-en.png in that folder; Portuguese takes the Spanish one) in the same watch, until the manual has a capture of its own.

Run it after the manual's captures are redone for a version. Garmin's pictures, the photos and the rest still come
from tools/web_images.py itself (its README line). Nothing is written in the apps' repo."""
import os
import sys

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
ESFERA = None
if "--esfera" in sys.argv:
    i = sys.argv.index("--esfera")
    ESFERA = os.path.abspath(sys.argv[i + 1])
    del sys.argv[i:i + 2]
if len(sys.argv) < 2:
    sys.exit(__doc__)
REPO = os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.join(REPO, "tools"))
import web_images as WI  # noqa: E402

SCREENS = os.path.join(REPO, "docs", "screens")
IPHONE = {"iphone-pronostico": "forecast", "iphone-mapa": "tiempo", "iphone-sesion": "session",
          "iphone-records": "records", "iphone-outlook": "outlook",
          # Funciones' screens too
          "iphone-pico": "spot", "iphone-fotos": "fotos-dia", "iphone-entrenar": "train"}
ANDROID = {"android-pronostico": "forecast", "android-sesion": "session"}
# Funciones shows Android's whole screen, in a phone of its own (androidf-*: not cut like the home page's)
ANDROID_FULL = {"androidf-pronostico": "forecast", "androidf-pico": "spot", "androidf-mapa": "tiempo",
                "androidf-outlook": "outlook", "androidf-sesion": "session", "androidf-fotos": "fotos-dia",
                "androidf-records": "records", "androidf-entrenar": "train"}
WEAR = {"wear-hoy": "hoy", "wear-pronostico": "pronostico", "wear-sesion": "agua", "wear-inicio": "sesion",
        "wear-olas": "olas",
        # Funciones' screens too
        "wear-aviso": "aviso", "wear-ola": "ola", "wear-takeoff": "takeoff", "wear-avisos": "aviso-agua",
        "wear-resumen": "resumen", "wear-calificar": "calificar", "wear-entrenar": "entrenar-pre"}
# the Apple Watch's for Funciones (the rest are tools/web_images.py's APPLE_WATCH, the same names)
APPLE_WATCH_MORE = {"aw-ola": "ola", "aw-takeoff": "takeoff", "aw-avisos": "aviso-agua", "aw-calificar": "calificar"}


def folder(lang, platform):
    return os.path.join(SCREENS, "" if lang == "es" else lang, platform)


def android_phone(path):
    """A raw capture of the Android phone as the web shows it (WI.play_phone's look): its round top corners, cut at
    the same height for its width as before (440 x 741), on transparent."""
    im = Image.open(path).convert("RGB")
    w = 880
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im = im.crop((0, 0, w, round(w * 741 / 440)))
    r = round(56 * w / 900)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.width, im.height + r], r, fill=255)
    im.putalpha(mask)
    return im


def android_full(path):
    """A whole capture of the Android phone in a plain dark phone: rounded corners and a thin edge, on transparent."""
    shot = Image.open(path).convert("RGB")
    w, edge, r = 880, 14, 64
    shot = shot.resize((w, round(shot.height * w / shot.width)), Image.LANCZOS)
    out = Image.new("RGBA", (w + 2 * edge, shot.height + 2 * edge), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle([0, 0, out.width - 1, out.height - 1], r + edge, fill=(20, 26, 30, 255))
    mask = Image.new("L", shot.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, shot.width - 1, shot.height - 1], r, fill=255)
    out.paste(shot, (edge, edge), mask)
    return out


def main():
    out = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "web")
    os.makedirs(out, exist_ok=True)
    for lang in WI.LANGS:
        for name, src in WI.APPLE_WATCH.items():
            WI.save(WI.trim(WI.SC.watch_shot(os.path.join(folder(lang, "apple-watch"), src + ".png"))), out,
                    "%s-%s" % (name, lang), width=360)
        for name, src in IPHONE.items():
            WI.save(WI.SC.phone_shot(os.path.join(folder(lang, "iphone"), src + ".jpg")), out, "%s-%s" % (name, lang),
                    width=440, quality=82)
        for name, src in ANDROID.items():
            WI.save(android_phone(os.path.join(folder(lang, "android"), src + ".jpg")), out, "%s-%s" % (name, lang),
                    width=440, quality=82)
        for name, src in APPLE_WATCH_MORE.items():
            WI.save(WI.trim(WI.SC.watch_shot(os.path.join(folder(lang, "apple-watch"), src + ".png"))), out,
                    "%s-%s" % (name, lang), width=360)
        for name, src in ANDROID_FULL.items():
            WI.save(android_full(os.path.join(folder(lang, "android"), src + ".jpg")), out, "%s-%s" % (name, lang),
                    width=440, quality=82)
        if ESFERA:
            face = os.path.join(ESFERA, "esfera-modular-%s.png" % ("en" if lang == "en" else "es"))
            WI.save(WI.trim(WI.SC.watch_shot(face)), out, "aw-esfera-%s" % lang, width=360)
        for name, src in WEAR.items():
            WI.save(WI.wear_watch(Image.open(os.path.join(folder(lang, "wear-os"), src + ".png")), 360), out,
                    "%s-%s" % (name, lang))


if __name__ == "__main__":
    main()
