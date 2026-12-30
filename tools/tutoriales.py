# -*- coding: utf-8 -*-
"""The step by step films on YouTube (how to join as a photographer, a school or a coach, how to stream a spot), one in
each language: <!--TUTORIAL name--> in a page is that film in the page's language (site_gen.py's write)."""
import html

CSS = (".spotvideo.tut { margin-bottom: 0; }\n"
       ".spotvideo.tut + .note { margin: 12px 0 30px; }\n")
# YouTube's ids, and how long each is
IDS = {
    "fotografo": {"es": ("EVyi0CGgQ1M", "7:12"), "en": ("61vqb6RvQsE", "6:54"), "pt": ("e6h8pF1g_ek", "7:13")},
    "escuela": {"es": ("aAUZ-Sa8nSc", "6:32"), "en": ("Tml_I5QA7_Y", "6:10"), "pt": ("kO0iozq0Rso", "6:37")},
    "coach": {"es": ("cmbfrkUvUOA", "6:43"), "en": ("P_Lw7to345I", "6:20"), "pt": ("kgQb_EXj3-I", "6:50")},
    "camara": {"es": ("jluUcx5CIrY", "8:17"), "en": ("WwgPMm_WaH8", "7:36"), "pt": ("mXdBOfYDm-E", "8:13")},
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
}
NOTE = {"es": "El paso a paso, desde cero, en %s minutos.", "en": "The step by step, from scratch, in %s minutes.", "pt": "O passo a passo, do zero, em %s minutos."}
SEE = {"es": "Verlo en YouTube", "en": "Watch it on YouTube", "pt": "Ver no YouTube"}


def film(name, l):
    vid, long = IDS[name][l]
    if not vid:
        return ""
    return ('<figure class="spotvideo tut"><iframe src="https://www.youtube-nocookie.com/embed/%s" title="%s" loading="lazy" allowfullscreen '
            'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" '
            'referrerpolicy="strict-origin-when-cross-origin"></iframe></figure>'
            '<p class="note">%s <a href="https://youtu.be/%s" target="_blank" rel="noopener">%s</a></p>'
            % (vid, html.escape(TITLE[name][l]), NOTE[l] % long, vid, SEE[l]))
