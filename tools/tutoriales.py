# -*- coding: utf-8 -*-
"""The step by step films on YouTube (how to join as a photographer, a school or a coach, how to stream a spot; how to read
the forecast, record a session, go through your technique and your students'), one in each language: <!--TUTORIAL name-->
in a page is that film in the page's language (site_gen.py's write), and nothing where the film isn't in that language."""
import html

CSS = (".spotvideo.tut { margin-bottom: 0; }\n"
       ".spotvideo.tut + .note { margin: 12px 0 30px; }\n")
# YouTube's ids, and how long each is
IDS = {
    "fotografo": {"es": ("EVyi0CGgQ1M", "7:12"), "en": ("61vqb6RvQsE", "6:54"), "pt": ("e6h8pF1g_ek", "7:13")},
    "escuela": {"es": ("aAUZ-Sa8nSc", "6:32"), "en": ("Tml_I5QA7_Y", "6:10"), "pt": ("kO0iozq0Rso", "6:37")},
    "coach": {"es": ("cmbfrkUvUOA", "6:43"), "en": ("P_Lw7to345I", "6:20"), "pt": ("kgQb_EXj3-I", "6:50")},
    "camara": {"es": ("jluUcx5CIrY", "8:17"), "en": ("WwgPMm_WaH8", "7:36"), "pt": ("mXdBOfYDm-E", "8:13")},
    "coachia": {"es": ("JwriQT7HaZA", "4:46"), "en": ("Lzfww6JdyH8", "4:42"), "pt": ("9rPrR3QeJQs", "4:49")},
    "pronostico": {"es": ("sXeKLc2Zbh4", "4:08"), "en": ("lrAz5H0qQDg", "4:09"), "pt": ("bTRIeS1JzOM", "4:13")},
    "sesion": {"es": ("epLb-w_jBkM", "4:44"), "en": ("tosXWGSkfAo", "4:33"), "pt": ("MtDS6qj5f4s", "4:42")},
    "tecnica": {"es": ("1pZ_U0BkYiQ", "2:23"), "en": ("PZs6U0Dbp80", "2:25"), "pt": ("KRgKX4t1lqc", "2:30")},
}
TITLE = {
    "fotografo": {"es": "Cómo sumar tus fotos a Surf Dawn, paso a paso", "en": "How to add your photos to Surf Dawn, step by step",
                  "pt": "Como adicionar suas fotos ao Surf Dawn, passo a passo"},
    "escuela": {"es": "Cómo sumar tu escuela a Surf Dawn, paso a paso", "en": "How to add your school to Surf Dawn, step by step",
                "pt": "Como adicionar sua escola ao Surf Dawn, passo a passo"},
    "coach": {"es": "Cómo sumarte como coach a Surf Dawn, paso a paso", "en": "How to join Surf Dawn as a coach, step by step",
              "pt": "Como entrar no Surf Dawn como coach, passo a passo"},
    "camara": {"es": "Cómo transmitir tu pico en vivo y sumarlo a Surf Dawn, paso a paso", "en": "How to stream your spot live and add it to Surf Dawn, step by step",
               "pt": "Como transmitir seu pico ao vivo e adicionar ao Surf Dawn, passo a passo"},
    "coachia": {"es": "Analiza la técnica de tus alumnos con el teléfono, paso a paso", "en": "Analyze your students' technique with your phone, step by step",
                "pt": "Analise a técnica dos seus alunos com o celular, passo a passo"},
    "pronostico": {"es": "Cómo leer el pronóstico de olas, desde cero", "en": "How to read a surf forecast, from scratch", "pt": "Como ler a previsão das ondas, do zero"},
    "sesion": {"es": "Graba tu sesión de surf con el reloj, paso a paso", "en": "Record your surf session with your watch, step by step",
               "pt": "Grave sua sessão de surf com o relógio, passo a passo"},
    "tecnica": {"es": "Analiza tu técnica con un video y tu teléfono, paso a paso", "en": "Analyze your technique with a video and your phone, step by step",
                "pt": "Analise sua técnica com um vídeo e o celular, passo a passo"},
}
# what a film shows that isn't in the stores yet: take it off when the version ships
SOON = {"sesion": {"es": "La pantalla que se bloquea sola, en el Apple Watch y en Wear OS, llega con la versión 1.0.39.",
                   "en": "The screen that locks by itself, on Apple Watch and Wear OS, comes with version 1.0.39.",
                   "pt": "A tela que se bloqueia sozinha, no Apple Watch e no Wear OS, chega com a versão 1.0.39."}}
NOTE = {"es": "El paso a paso, desde cero, en %s minutos.", "en": "The step by step, from scratch, in %s minutes.", "pt": "O passo a passo, do zero, em %s minutos."}
SEE = {"es": "Verlo en YouTube", "en": "Watch it on YouTube", "pt": "Ver no YouTube"}


def film(name, l):
    if l not in IDS[name]:
        return ""
    vid, long = IDS[name][l]
    soon = SOON.get(name, {}).get(l, "")
    return ('<figure class="spotvideo tut"><iframe src="https://www.youtube-nocookie.com/embed/%s" title="%s" loading="lazy" allowfullscreen '
            'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" '
            'referrerpolicy="strict-origin-when-cross-origin"></iframe></figure>'
            '<p class="note">%s <a href="https://youtu.be/%s" target="_blank" rel="noopener">%s</a>%s</p>'
            % (vid, html.escape(TITLE[name][l]), NOTE[l] % long, vid, SEE[l], "<br>" + html.escape(soon) if soon else ""))
