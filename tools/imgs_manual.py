"""The site's Apple Watch, iPhone, Android and Wear OS pictures (web/aw-*, iphone-*, android-*, wear-*), drawn with the
apps' repo's tools/web_images.py (the same watch, phone and round case) but from the manual's captures (docs/screens,
es and en/ pt/), which are those of the versions in the stores, instead of the App Store and Play listings' captures:

    python3 tools/imgs_manual.py <the apps' repo> [out dir, web/ by default]

Run it after the manual's captures are redone for a version. Garmin's pictures, the photos and the rest still come
from tools/web_images.py itself (its README line). Nothing is written in the apps' repo."""
import os
import sys

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
if len(sys.argv) < 2:
    sys.exit(__doc__)
REPO = os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.join(REPO, "tools"))
import web_images as WI  # noqa: E402

SCREENS = os.path.join(REPO, "docs", "screens")
IPHONE = {"iphone-pronostico": "forecast", "iphone-mapa": "tiempo", "iphone-sesion": "session",
          "iphone-records": "records", "iphone-outlook": "outlook"}
ANDROID = {"android-pronostico": "forecast", "android-sesion": "session"}
WEAR = {"wear-hoy": "hoy", "wear-pronostico": "pronostico", "wear-sesion": "agua", "wear-inicio": "sesion",
        "wear-olas": "olas"}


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
        for name, src in WEAR.items():
            WI.save(WI.wear_watch(Image.open(os.path.join(folder(lang, "wear-os"), src + ".png")), 360), out,
                    "%s-%s" % (name, lang))


if __name__ == "__main__":
    main()
