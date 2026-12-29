"""The site's screens in their devices (web/g-*, aw-*, iphone-*, android-*, androidf-*, wear-*), drawn with the apps'
repo's tools/web_images.py (the same round Garmin, watch, phone and round case), in es, en and pt:

    python3 tools/imgs_manual.py <the apps' repo> [out dir, web/ by default] [--capturas <folder>]

The screens come from the manual's captures (docs/screens of the apps' repo, es and en/ pt/; Garmin's only in Spanish)
or, with --capturas, from a folder of fresh ones laid out <folder>/<es|en|pt>/<garmin|apple-watch|iphone|android|wear-os>/
with the same names (the simulators' and emulators' -screenshots / demo captures of the apps' main: the 1/12/2026 ones
were taken at EL EMIR, the demo morning, see the README). Garmin's are 454 x 454 PNG cut round, the Apple Watch's
PNG 400 px tall, the iPhone's and Android's JPEG 900 px tall, Wear OS's PNG.

The Fotos screens are the real ones of @vistaleste (the app without -demo: his Drive folder), not the demo's drawn
photos. «¿Eres tú?» only the demo can show: its capture carries a sample of his album (BIKINI, 27/11/2026, FGR1633, a
right like the demo's wave) where the demo draws its photo, with the time and «Usar de portada» drawn again over it.

The photos still come from tools/web_images.py itself. Nothing is written in the apps' repo."""
import os
import sys

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
CAPS = None
if "--capturas" in sys.argv:
    i = sys.argv.index("--capturas")
    CAPS = os.path.abspath(sys.argv[i + 1])
    del sys.argv[i:i + 2]
if len(sys.argv) < 2:
    sys.exit(__doc__)
REPO = os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.join(REPO, "tools"))
import web_images as WI  # noqa: E402

SCREENS = os.path.join(REPO, "docs", "screens")
# web name: the screen's file (without its extension)
GARMIN = {"g-esfera": "esfera", "g-esfera-digital": "esfera_digital", "g-pronostico": "pronostico", "g-hoy": "hoy",
          "g-aviso": "aviso_dia", "g-inicio": "inicio", "g-sesion": "sesion_auto",
          "g-ola": "ola", "g-takeoff": "takeoff", "g-avisos": "aviso", "g-calificar": "calificar", "g-resumen": "resumen_auto",
          "g-historial": "historial", "g-pre": "rutina_pre", "g-apnea": "apnea_resultado",
          # a past session on the watch (its page, its waves, their map) and a goal met in the water
          "g-hsesion": "historial_sesion", "g-holas": "historial_olas", "g-hmapa": "historial_mapa", "g-metas": "objetivo_aviso",
          # En el agua, the page after Olas (14/12/2026): the time in the water, its ring and the three times
          "g-enagua": "en_el_agua"}
# the data fields and the Anillos face, a little smaller on the page (radius 110), from the simulator too: the fields at a
# spot with the activity's position given (a temporary build), Anillos with a day of activity typed in
GARMIN_SMALL = {"g-marea": "marea", "g-olas": "olas_viento", "g-agua": "agua", "g-anillos": "anillos"}
APPLE_WATCH = {"aw-pronostico": "pronostico", "aw-hoy": "hoy", "aw-sesion": "agua", "aw-post": "entrenar-post-lado",
               "aw-aviso": "aviso", "aw-inicio": "sesion", "aw-resumen": "resumen", "aw-ola": "ola", "aw-takeoff": "takeoff",
               "aw-avisos": "aviso-agua", "aw-calificar": "calificar", "aw-historial": "historial", "aw-esfera": "esfera",
               "aw-hsesion": "historial-sesion", "aw-holas": "historial-olas", "aw-enagua": "en-el-agua"}
IPHONE = {"iphone-pronostico": "forecast", "iphone-mapa": "tiempo", "iphone-sesion": "session", "iphone-records": "records",
          "iphone-outlook": "outlook", "iphone-pico": "spot", "iphone-entrenar": "train", "iphone-sesiones": "sessions", "iphone-pocomar": "spot-poco-mar",
          "iphone-anio": "anio-mes", "iphone-mispicos": "profile-spots",
          # Fotos: @vistaleste's real ones; «¿Eres tú?» from the demo (-page foto-album) with a sample of his album
          # in place of the drawn photo
          "iphone-fotos": "fotos-vistaleste", "iphone-fotodia": "foto-dia-vistaleste", "iphone-fotografo": "fotografo-vistaleste",
          "iphone-album": "album-vistaleste", "iphone-erestu": "foto-album",
          # «Suma tus fotos» with its four steps done (-page sumarse-listo), on Fotógrafos
          "iphone-sumarse": "sumarse-listo",
          # «Suma tu cámara» with its three steps done (-page camara-lista), on Cámaras (20/12/2026)
          "iphone-camara": "camara-lista",
          # «El video del pico», the invitation of a spot without one (-page spot-sumar-video), on Fotógrafos (21/12/2026)
          "iphone-video": "spot-sumar-video",
          # Tus picos with the demo's trips around the world (-screenshots -demo -mundo): the world (-page spots), Bali
          # (-page spots-zona -zona ID-BAL-BUK: the spots you're missing)
          "iphone-viajes": "mundo", "iphone-porconocer": "bali",
          # Escuelas (15/12/2026, the demo's school, -screenshots -demo -page X): its page (escuela), Tus alumnos
          # (alumnos), the student's invitation (invitacion), Tus clases (clases) and Suma tu escuela (escuela-alta)
          "iphone-escuela": "escuela", "iphone-alumnos": "alumnos", "iphone-invitacion": "invitacion",
          "iphone-clases": "clases", "iphone-escuela-alta": "escuela-alta",
          # the weather map at La Plage, the real forecast (no -demo): -page tiempo -capa waves|wind -quieto, and «El swell
          # que viene» (-page tiempo-swell -quieto)
          "iphone-viento": "tiempo-viento", "iphone-swell": "tiempo-swell",
          # the sheet the «como tu ★★★★ del 7 feb» chip opens, in the demo (-page gemela)
          "iphone-gemela": "gemela",
          # Comparar (28/12/2026, 1.0.37): EL EMIR, EL MARTILLO and LA BOYA (-page comparar, watchos/tools/manual_shots.sh)
          "iphone-comparar": "comparar",
          # the coach with AI (-screenshots -demo -coach-ai phone: the phone's own model answers, with the coach's words):
          # a session's Coach page (-page session-coach), its conversation with the focus's question asked (-page
          # coach-chat, then the first question touched), Tu foco (train-foco, the page the Entrenar card opens) and Ajustes → Coach
          "iphone-coach": "session-coach", "iphone-chat": "coach-chat", "iphone-foco": "train-foco", "iphone-ia": "coach-ajustes",
          # Tu técnica on real surfers (Entrenar and coaches.html): six analyses of @vistaleste's album samples (25 and
          # 26/11/2026; the video, a burst of one ride at 4 frames a second) made on the Mac by the app's own
          # TechniqueEye.swift (the simulator has no body pose), put where the app keeps them (Application
          # Support/technique) and shown without -demo: a video's (-page tecnica-uno), a photo with the back knee out
          # (-page tecnica-rodilla), Antes y ahora (-page tecnica-antes); and Esta ola, para ti (-demo -page wave)
          "iphone-tecnica": "tecnica-uno", "iphone-rodilla": "tecnica-rodilla", "iphone-antes": "tecnica-antes", "iphone-ola": "wave"}
ANDROID = {"android-pronostico": "forecast"}
# the whole screen, in a phone of its own (androidf-*: not cut like the home page's)
ANDROID_FULL = {"androidf-pronostico": "forecast", "androidf-gemela": "gemela", "androidf-comparar": "comparar", "androidf-pico": "spot", "androidf-mapa": "tiempo",
                "androidf-outlook": "outlook", "androidf-sesion": "session", "androidf-fotos": "fotos-dia",
                "androidf-records": "records", "androidf-entrenar": "train", "androidf-sesiones": "sessions", "androidf-pocomar": "spot-poco-mar",
                "androidf-anio": "anio-mes", "androidf-mispicos": "profile",
                "androidf-viajes": "mundo", "androidf-porconocer": "bali",
                "androidf-viento": "tiempo-viento", "androidf-swell": "tiempo-swell",
                # the coach, as the iPhone's (--es coach-ai phone: Gemini Nano answers, with the coach's words)
                "androidf-coach": "session-coach", "androidf-chat": "coach-chat", "androidf-foco": "train-foco", "androidf-ia": "coach-ajustes"}
WEAR = {"wear-hoy": "hoy", "wear-pronostico": "pronostico", "wear-sesion": "agua", "wear-inicio": "sesion", "wear-aviso": "aviso", "wear-ola": "ola", "wear-takeoff": "takeoff", "wear-avisos": "aviso-agua",
        "wear-resumen": "resumen", "wear-calificar": "calificar", "wear-entrenar": "entrenar-pre", "wear-historial": "historial",
        "wear-enagua": "en-el-agua"}


def folder(lang, platform):
    if CAPS:
        return os.path.join(CAPS, lang, platform)
    if platform == "garmin":
        return SCREENS
    return os.path.join(SCREENS, "" if lang == "es" else lang, platform)


def find(lang, platform, name, ext):
    p = os.path.join(folder(lang, platform), name + ext)
    return p if os.path.exists(p) else None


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
    missing = []
    for lang in WI.LANGS:
        def each(table, platform, ext, draw, **kw):
            for name, src in table.items():
                p = find(lang, platform, src, ext)
                if not p:
                    missing.append("%s/%s/%s%s" % (lang, platform, src, ext))
                    continue
                WI.save(draw(p), out, "%s-%s" % (name, lang), **kw)
        each(GARMIN, "garmin", ".png", lambda p: WI.trim(WI.SI.garmin_watch(Image.open(p), 130)))
        each(GARMIN_SMALL, "garmin", ".png", lambda p: WI.trim(WI.SI.garmin_watch(Image.open(p), 110)))
        each(APPLE_WATCH, "apple-watch", ".png", lambda p: WI.trim(WI.SC.watch_shot(p)), width=360)
        each(IPHONE, "iphone", ".jpg", WI.SC.phone_shot, width=440, quality=82)
        each(ANDROID, "android", ".jpg", android_phone, width=440, quality=82)
        each(ANDROID_FULL, "android", ".jpg", android_full, width=440, quality=82)
        each(WEAR, "wear-os", ".png", lambda p: WI.wear_watch(Image.open(p), 360))
    if missing:
        print("missing:", " ".join(missing))


if __name__ == "__main__":
    main()
