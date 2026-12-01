"""The home page's clips (video/pasos/<moment>_<es|en|pt>.mp4, with their poster .jpg): a few silent seconds
of each moment, cut from the day's video of that language (video/dia_9x16_<lang>.mp4: its screens and words are in
that language), in a 4:5 crop below the video's titles, light (360 x 450, 24 fps, no sound):

    python3 tools/clips.py

Run it again when the day's video changes (tienda-video/ in the apps' repo writes video/dia_*): check that each
moment's seconds still show it (the scenes are at the same second in the three languages), and that CROP_Y leaves the
watch or the phone whole. The poster is the clip's middle frame: the card reads the same with the clip still (reduced
motion, Save-Data, before it comes into view). Needs ffmpeg."""
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIDEO = os.path.join(ROOT, "video")
OUT = os.path.join(VIDEO, "pasos")
LANGS = ("es", "en", "pt")
# moment: (start second, length) in the day's video (120 s, the same cut in the three languages). A moment the video
# doesn't show (volviendo: the history on the watch) has none, and its card on the home page has its screen, still
CLIPS = {"noche": (15.5, 4.0),        # the phone's forecast: every spot, ranked
         "despertar": (4.6, 4.0),     # the morning alert on the watch
         "playa": (37.4, 4.0),        # Inicio on the beach, one button
         "agua": (45.8, 4.5),         # a wave counted
         "salir": (67.6, 4.0),        # the summary on the watch
         "casa": (87.5, 4.5),         # the session and its photos on the phone
         "entrenar": (27.0, 4.0)}     # the guided routine
W, H = 1080, 1350                     # 4:5 out of the video's 1080 x 1920
CROP_Y = 420                          # below the titles the video writes at its top
SIZE = (360, 450)


def ff(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y"] + list(args), check=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    crop = "crop=%d:%d:0:%d,scale=%d:%d" % (W, H, CROP_Y, SIZE[0], SIZE[1])
    total = 0
    for lang in LANGS:
        src = os.path.join(VIDEO, "dia_9x16_%s.mp4" % lang)
        for mid, (t0, d) in CLIPS.items():
            mp4 = os.path.join(OUT, "%s_%s.mp4" % (mid, lang))
            jpg = os.path.join(OUT, "%s_%s.jpg" % (mid, lang))
            ff("-ss", str(t0), "-t", str(d), "-i", src, "-an", "-vf", crop + ",fps=24", "-c:v", "libx264", "-preset", "slow",
               "-crf", "30", "-profile:v", "main", "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4)
            ff("-ss", str(t0 + d / 2), "-i", src, "-frames:v", "1", "-vf", crop, "-q:v", "6", jpg)
            kb = (os.path.getsize(mp4) + os.path.getsize(jpg)) // 1024
            total += kb
            print("%-10s %s  %4d KB clip + poster" % (mid, lang, kb))
    print("all: %d KB" % total)


if __name__ == "__main__":
    main()
