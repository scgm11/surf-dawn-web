# -*- coding: utf-8 -*-
"""A page for every surf spot (issue #109, 8, the A of docs/mockups/web/picos/ in surf-dawn, chosen on 15/12/2026):
for searches such as «olas El Emir», each spot's page says which way it faces, the swell and the wind that suit it,
the days it gives each month and the water with its wetsuit, and leads to the app for today. Nothing of today: the
pages change only when tools/site/picos.json does (tools/picos_data.py, out of the data repo).

    picos/index.html                 every zone, by continent and country
    picos/<zone>/index.html          a zone's spots (picos/uy-mal/)
    picos/<zone>/<spot>.html         a spot (picos/uy-mal/el-emir.html)
    camaras.html                     the spots with a live cam on the world, each to its owner's page (cams())

and the same in en/ and pt/. Written by tools/site_gen.py (build()), with its layout and its sitemap.

What it says is the apps' own: the swell that comes in straight, 35° each side of the spot's swell window (Score.
swellClass: «de frente»); the offshore wind, 45° each side of the land (Score.windClass: «terral»); the days that give,
each month's median of the zone's «lo normal» (Normals, Cómo viene), or of the spot's own where it only works with a big
sea (its least energy, Score.Scale.least); the wetsuit, Weather.suit with the month's water
and morning air and no wind, as Cómo viene's usual one, named as Suit.name (the hood goes unsaid, as there)."""
import html
import json
import math
import os
import re
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "site", "picos.json")
LANGS = ("es", "en", "pt")
CSS = "web/picos.css"

T = {
 "es": {
  "spots": "Picos", "all": "Todos los picos",
  "title": "Olas en {name} ({zone}, {country}) · Surf Dawn",
  "desc": "El pico {name}, en {zone} ({country}): hacia dónde mira, qué swell y qué viento le sirven, cuántos días da cada mes y el traje para el agua.",
  "eye": "Pico de surf en {zone}, {country}",
  "lead": "Hacia dónde mira, qué swell y qué viento le sirven, cuántos días da cada mes y el traje para el agua.",
  "today": "El pronóstico de hoy, en la app",
  "howE": "Cómo es", "howH": "Mira al {dir}.",
  "swellT": "El swell que le entra de frente", "swell": "{From}, de {a}° a {b}°.",
  "windT": "El viento terral, el bueno", "seaT": "Con viento del mar", "sea": "{From}: se desarma.",
  "bigT": "El mar que pide", "big": "Grande: desde {h} m de 9 s. Con menos, no anda.", "some": "Desde {h} m de 9 s. Con menos, no anda.",
  "whenE": "Cuándo hay olas",
  "run": "De {a} a {b}, más de la mitad de los días.", "year": "Todo el año, más de la mitad de los días.",
  "one": "En {a}, más de la mitad de los días.", "best1": "Lo mejor, {a}: {n} días de cada 30.",
  "whenP": "Los días que da, de cada 30, en algún pico de {zone}. Lo mejor: {best}.",
  "ownP": "Los días que da, de cada 30, en {name}. Lo mejor: {best}.", "ownN": "Con 3 estrellas o más, de {y0} a {y1}.",
  "rare": "Muy pocos días al año.", "ownR": "Los días que da, de cada 30, en {name}: casi ninguno.",
  "whenN": "Con 3 estrellas o más, de {y0} a {y1}: lo normal de Cómo viene, en la app del teléfono.",
  "waterE": "El agua", "waterH": "De {lo} °C en {mlo} a {hi} °C en {mhi}.",
  "waterN": "El agua de cada mes de {y0} a {y1}, y el traje que recomienda la app con el aire de la mañana.",
  "nearE": "Cerca", "nearH": "Otros picos de {zone}.", "nearN": "{n} picos en {zone}",
  "appH": "Hoy en {name}, hora por hora",
  "appP": "Surf Dawn te dice cuándo entrar, en tu reloj y tu teléfono. Gratis, sin cuenta ni anuncios.",
  "install": "Instalar gratis", "what": "Qué es Surf Dawn",
  "zTitle": "Picos de surf en {zone} ({country}) · Surf Dawn",
  "zDesc": "Los {n} picos de surf de {zone} ({country}): hacia dónde mira cada uno, qué swell y qué viento le sirven, cuántos días da cada mes y el agua.",
  "zEye": "Picos de surf en {country}", "zLead": "{n} picos. Toca uno: hacia dónde mira, qué swell y qué viento le sirven, cuántos días da cada mes y el agua.",
  "faces": "Mira al {dir}",
  "iTitle": "Picos de surf: {n} en {c} países · Surf Dawn",
  "iDesc": "Los picos de surf de Surf Dawn, cada uno con su página: hacia dónde mira, qué swell y qué viento le sirven, cuántos días da cada mes y el agua.",
  "iEye": "Picos de surf", "iH": "{n} picos, cada uno con su página.",
  "mapE": "El mapa", "mapH": "Los picos en el mapa del mundo.",
  "mapN": "Lo que se pisaría va junto. Toca un número para ir a su país.",
  "more": " y {n} más",
  "swipe": "Desliza el mapa para ver el mundo entero.",
  "nSpots": ("{n} pico", "{n} picos"), "nCountries": ("{n} país", "{n} países"), "nZones": ("{n} zona", "{n} zonas"),
  "credit": "Uruguay · foto @vistaleste",
  "band": "Elige el pico. <em>La app te dice cuándo.</em>",
  "iLead": "Hacia dónde mira cada uno, qué swell y qué viento le sirven, cuántos días da cada mes y el agua. Lo de hoy, en la app.",
  "and": " y ", "km": "km",
  "dir16": ["norte", "nornoreste", "noreste", "estenoreste", "este", "estesureste", "sureste", "sursureste", "sur",
            "sursuroeste", "suroeste", "oestesuroeste", "oeste", "oestenoroeste", "noroeste", "nornoroeste"],
  "from8": ["del norte", "del noreste", "del este", "del sureste", "del sur", "del suroeste", "del oeste", "del noroeste"],
  "months": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
  # Los picos, en video (21/12/2026), on the way in
  "vEye": "Los picos, en video", "vH": "Mira cómo es antes de ir.", "vSoon": "En Android, muy pronto",
  "vP": "En la app del teléfono, el botón ▶ de la página del pico abre su video: el lugar, lo que hay alrededor y sus olas en varios días. El primero, LA POSTA, en Uruguay.",
  "vAsk": "Haz el video de tu pico", "vAlt": "El video de LA POSTA, con la playa y las rocas desde el aire",
  "vSee": "Mira el de {name}",
  # a spot's own film, on its page (21/12/2026, «a los picos con video también ponerles desde YouTube»)
  "vidE": "El video del pico", "vidH": "Así es {name}.", "vidT": "{name}, el video",
  "vidBy": "Video de {by}, en el canal de Surf Dawn.", "vidYT": "Ábrelo en YouTube",
  "cams": "Cámaras", "cEye": "Cámaras en vivo", "cH": "El mar ahora, en {n} picos.",
  "cTitle": "Cámaras de surf en vivo: {n} picos en {c} países · Surf Dawn",
  "cDesc": "Las cámaras en vivo de {n} picos de surf, por país. Cada una se abre en la página de su dueño.",
  "cLead": "Toca un punto o abre un país: cada cámara se abre en la página de su dueño, en otra pestaña. En la app del teléfono están en la página de cada pico.",
  "cMapN": "Cada punto es un pico con cámara: tócalo.", "cGo": "Cómo es {name} y cuándo da", "close": "Cerrar",
  "cNote": "Las cámaras son de sus dueños: Surf Dawn solo te lleva a su página. ¿Una no anda o conoces otra?", "cWrite": "Escríbenos",
  # Suma tu cámara (20/12/2026), under the countries: the app's three steps and its Tu directo en YouTube
  "jEye": "Suma tu cámara", "jH": "¿Tienes una cámara que mira el mar?", "jSoon": "En Android, muy pronto",
  "jWhere": "Desde una casa, un parador o una escuela de surf frente al mar, con una cámara, una computadora o hasta un teléfono. Súmala desde la app: en Ajustes, «Suma tu cámara», o en el menú ⋯ de su pico. Solo YouTube.",
  "jSteps": [("Tu directo", "Pegas el enlace de tu canal o de tu video en vivo. La app mira que esté en vivo y que se pueda ver dentro de la app; si no, te dice qué cambiar en YouTube."),
             ("El pico", "El que mira tu cámara: la app te muestra los más cerca, o lo buscas."),
             ("Tú", "Cómo la nombramos y, si quieres, cómo escribirte. Aceptas que Surf Dawn la muestre en la página del pico y mandas el pedido por mail.")],
  "jNote": "La revisamos y, si entra, se ve en la app y en esta página sin esperar una versión nueva de la app.",
  "jAlt": "Suma tu cámara en Surf Dawn: el directo arriba y los tres pasos listos (tu directo, el pico y tú)",
  "jRules": [("En vivo en YouTube", "Y que deje verse fuera de YouTube: «Permitir incorporación» marcado."),
             ("Que mire el mar", "No una calle ni a la gente."), ("Tuya", "O con el permiso de su dueño.")],
  "yEye": "Desde cero", "yH": "Tu directo en YouTube, en seis pasos.", "yStudio": "Abrir YouTube Studio",
  "ySteps": [("La cámara", "Una cámara IP que transmita por RTMP (lo dice su ficha), una computadora con OBS, que es gratis, o un teléfono, con la app de YouTube (pide 50 suscriptores) o con una que transmita por RTMP, como Larix. Que mire el mar, con corriente y buen internet: unos 5 Mbps de subida para 1080p."),
             ("Prende el vivo en tu canal", "En YouTube Studio, Crear → Transmitir en vivo. La primera vez YouTube pide verificar tu cuenta con tu teléfono y tarda hasta 24 horas en habilitarlo."),
             ("Conecta la cámara", "En Transmitir en vivo → Transmitir, copia la URL de la transmisión y la clave, y pégalas en la cámara, en OBS o en Larix. La clave predeterminada no cambia de un directo al otro."),
             ("Que transmita todo el día", "En la configuración del directo, prende el inicio automático y apaga la detención automática: si se corta la luz o internet, vuelve solo, sin que toques nada."),
             ("Que se vea fuera de YouTube", "Visibilidad: Pública. En los detalles del directo, toca «Mostrar más» y, en Licencia, deja marcado «Permitir incorporación»: sin eso, ninguna app puede mostrarlo."),
             ("Pega el enlace", "El de tu canal terminado en /live (youtube.com/@tucanal/live): lleva siempre a tu directo de ahora, aunque se corte y vuelva.")],
  "nCams": ("{n} cámara", "{n} cámaras"), "open": "{name}, en otra pestaña",
  "m1": "EFMAMJJASOND", "lycra": "lycra", "boots": "botas", "bootsGloves": "botas y guantes", "to": "{a} a {b}", "allYear": "todo el año",
 },
 "en": {
  "spots": "Spots", "all": "All the spots",
  "title": "Surf at {name} ({zone}, {country}) · Surf Dawn",
  "desc": "{name}, a surf spot in {zone} ({country}): which way it faces, the swell and wind that suit it, how many days it works each month and the wetsuit for the water.",
  "eye": "Surf spot in {zone}, {country}",
  "lead": "Which way it faces, the swell and wind that suit it, how many days it works each month and the wetsuit for the water.",
  "today": "Today's forecast, in the app",
  "howE": "What it's like", "howH": "Faces {dir}.",
  "swellT": "The swell that hits it head-on", "swell": "{From}, {a}° to {b}°.",
  "windT": "The offshore wind, the good one", "seaT": "With onshore wind", "sea": "{From}: it gets messy.",
  "bigT": "The sea it needs", "big": "Big: from {h} m at 9 s. With less, it doesn't work.", "some": "From {h} m at 9 s. With less, it doesn't work.",
  "whenE": "When there are waves",
  "run": "From {a} to {b}, more than half the days.", "year": "All year, more than half the days.",
  "one": "In {a}, more than half the days.", "best1": "Best in {a}: {n} days out of 30.",
  "whenP": "The days it works, out of every 30, at some spot in {zone}. Best: {best}.",
  "ownP": "The days it works, out of every 30, at {name}. Best: {best}.", "ownN": "With 3 stars or more, {y0} to {y1}.",
  "rare": "Very few days a year.", "ownR": "The days it works, out of every 30, at {name}: hardly any.",
  "whenN": "With 3 stars or more, {y0} to {y1}: your normal in What's coming, in the phone app.",
  "waterE": "The water", "waterH": "From {lo} °C in {mlo} to {hi} °C in {mhi}.",
  "waterN": "Each month's water, {y0} to {y1}, and the wetsuit the app recommends with the morning air.",
  "nearE": "Nearby", "nearH": "Other spots in {zone}.", "nearN": "{n} spots in {zone}",
  "appH": "Today at {name}, hour by hour",
  "appP": "Surf Dawn tells you when to paddle out, on your watch and your phone. Free, no account, no ads.",
  "install": "Install free", "what": "What Surf Dawn is",
  "zTitle": "Surf spots in {zone} ({country}) · Surf Dawn",
  "zDesc": "The {n} surf spots of {zone} ({country}): which way each one faces, the swell and wind that suit it, how many days it works each month and the water.",
  "zEye": "Surf spots in {country}", "zLead": "{n} spots. Tap one: which way it faces, the swell and wind that suit it, how many days it works each month and the water.",
  "faces": "Faces {dir}",
  "iTitle": "Surf spots: {n} in {c} countries · Surf Dawn",
  "iDesc": "Surf Dawn's surf spots, each with its page: which way it faces, the swell and wind that suit it, how many days it works each month and the water.",
  "iEye": "Surf spots", "iH": "{n} spots, each with its page.",
  "mapE": "The map", "mapH": "The spots on the world map.",
  "mapN": "What would overlap goes together. Tap a number to go to its country.",
  "more": " and {n} more",
  "swipe": "Swipe the map to see the whole world.",
  "nSpots": ("{n} spot", "{n} spots"), "nCountries": ("{n} country", "{n} countries"), "nZones": ("{n} zone", "{n} zones"),
  "credit": "Uruguay · photo @vistaleste",
  "band": "Pick the spot. <em>The app tells you when.</em>",
  "iLead": "Which way each one faces, the swell and wind that suit it, how many days it works each month and the water. Today's, in the app.",
  "and": " and ", "km": "km",
  "dir16": ["north", "north-northeast", "northeast", "east-northeast", "east", "east-southeast", "southeast", "south-southeast",
            "south", "south-southwest", "southwest", "west-southwest", "west", "west-northwest", "northwest", "north-northwest"],
  "from8": ["from the north", "from the northeast", "from the east", "from the southeast", "from the south", "from the southwest",
            "from the west", "from the northwest"],
  "months": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
  # Los picos, en video (21/12/2026), on the way in
  "vEye": "The spots, on video", "vH": "See what it's like before you go.", "vSoon": "Coming soon to Android",
  "vP": "In the phone app, the ▶ button on the spot's page opens its video: the place, what's around and its waves on several days. The first one, LA POSTA, in Uruguay.",
  "vAsk": "Make your spot's video", "vAlt": "The video of LA POSTA, with the beach and the rocks from the air",
  "vSee": "Watch {name}",
  "vidE": "The spot's video", "vidH": "This is {name}.", "vidT": "{name}, the video",
  "vidBy": "Video by {by}, on Surf Dawn's channel.", "vidYT": "Open it on YouTube",
  "cams": "Cameras", "cEye": "Live cams", "cH": "The sea right now, at {n} spots.",
  "cTitle": "Live surf cams: {n} spots in {c} countries · Surf Dawn",
  "cDesc": "Live cams at {n} surf spots, by country. Each one opens on its owner's page.",
  "cLead": "Tap a dot or open a country: each cam opens on its owner's page, in a new tab. In the phone app they're on each spot's page.",
  "cMapN": "Each dot is a spot with a cam: tap it.", "cGo": "What {name} is like and when it works", "close": "Close",
  "cNote": "The cams belong to their owners: Surf Dawn only takes you to their page. One doesn't work, or you know another?", "cWrite": "Write to us",
  "jEye": "Add your cam", "jH": "Got a cam looking at the sea?", "jSoon": "Coming soon to Android",
  "jWhere": "From a house, a beach bar or a surf school facing the sea, with a camera, a computer or even a phone. Add it from the app: in Settings, «Add your cam», or in its spot's ⋯ menu. YouTube only.",
  "jSteps": [("Your live", "You paste the link to your channel or your live video. The app checks that it's live and that it can play inside the app; if not, it tells you what to change on YouTube."),
             ("The spot", "The one your cam looks at: the app shows you the nearest ones, or you search for it."),
             ("You", "What we call it and, if you like, how to reach you. You agree that Surf Dawn shows it on the spot's page, and you send the request by email.")],
  "jNote": "We check it and, if it goes in, it shows in the app and on this page without waiting for a new version of the app.",
  "jAlt": "Add your cam in Surf Dawn: the live on top and the three steps done (your live, the spot and you)",
  "jRules": [("Live on YouTube", "And allowed to play outside YouTube: «Allow embedding» checked."),
             ("Looking at the sea", "Not at a street or at people."), ("Yours", "Or with its owner's permission.")],
  "yEye": "From scratch", "yH": "Your live on YouTube, in six steps.", "yStudio": "Open YouTube Studio",
  "ySteps": [("The camera", "An IP camera that streams over RTMP (its specs say so), a computer running OBS, which is free, or a phone, with the YouTube app (it asks for 50 subscribers) or with one that streams over RTMP, like Larix. Looking at the sea, with power and good internet: about 5 Mbps of upload for 1080p."),
             ("Turn on live streaming on your channel", "In YouTube Studio, Create → Go live. The first time, YouTube asks you to verify your account with your phone and takes up to 24 hours to turn it on."),
             ("Connect the camera", "In Go live → Stream, copy the stream URL and the stream key, and paste them in the camera, in OBS or in Larix. The default key stays the same from one live to the next."),
             ("Streaming all day", "In the live's settings, turn auto-start on and auto-stop off: if the power or the internet goes out, it comes back by itself, without you touching anything."),
             ("Playing outside YouTube", "Visibility: Public. In the live's details, open «Show more» and, under License, leave «Allow embedding» checked: without it, no app can show it."),
             ("Paste the link", "Your channel's, ending in /live (youtube.com/@yourchannel/live): it always takes you to your live of the moment, even if it drops and comes back.")],
  "nCams": ("{n} cam", "{n} cams"), "open": "{name}, in a new tab",
  "m1": "JFMAMJJASOND", "lycra": "rash guard", "boots": "boots", "bootsGloves": "boots and gloves", "to": "{a} to {b}", "allYear": "all year",
 },
 "pt": {
  "spots": "Picos", "all": "Todos os picos",
  "title": "Ondas em {name} ({zone}, {country}) · Surf Dawn",
  "desc": "O pico {name}, em {zone} ({country}): para onde está voltado, que swell e que vento funcionam, quantos dias dá por mês e a roupa para a água.",
  "eye": "Pico de surf em {zone}, {country}",
  "lead": "Para onde está voltado, que swell e que vento funcionam, quantos dias dá por mês e a roupa para a água.",
  "today": "A previsão de hoje, no app",
  "howE": "Como é", "howH": "Voltado para o {dir}.",
  "swellT": "O swell que entra de frente", "swell": "{From}, de {a}° a {b}°.",
  "windT": "O vento terral, o bom", "seaT": "Com vento maral", "sea": "{From}: fica mexido.",
  "bigT": "O mar que pede", "big": "Grande: a partir de {h} m de 9 s. Com menos, não funciona.", "some": "A partir de {h} m de 9 s. Com menos, não funciona.",
  "whenE": "Quando tem onda",
  "run": "De {a} a {b}, mais da metade dos dias.", "year": "O ano todo, mais da metade dos dias.",
  "one": "Em {a}, mais da metade dos dias.", "best1": "O melhor, {a}: {n} dias de cada 30.",
  "whenP": "Os dias que dá, de cada 30, em algum pico de {zone}. O melhor: {best}.",
  "ownP": "Os dias que dá, de cada 30, em {name}. O melhor: {best}.", "ownN": "Com 3 estrelas ou mais, de {y0} a {y1}.",
  "rare": "Muito poucos dias no ano.", "ownR": "Os dias que dá, de cada 30, em {name}: quase nenhum.",
  "whenN": "Com 3 estrelas ou mais, de {y0} a {y1}: o normal de O que vem aí, no app do celular.",
  "waterE": "A água", "waterH": "De {lo} °C em {mlo} a {hi} °C em {mhi}.",
  "waterN": "A água de cada mês de {y0} a {y1}, e a roupa que o app recomenda com o ar da manhã.",
  "nearE": "Perto", "nearH": "Outros picos de {zone}.", "nearN": "{n} picos em {zone}",
  "appH": "Hoje em {name}, hora a hora",
  "appP": "O Surf Dawn diz quando entrar, no seu relógio e no seu celular. Grátis, sem conta nem anúncios.",
  "install": "Instalar grátis", "what": "O que é o Surf Dawn",
  "zTitle": "Picos de surf em {zone} ({country}) · Surf Dawn",
  "zDesc": "Os {n} picos de surf de {zone} ({country}): para onde cada um está voltado, que swell e que vento funcionam, quantos dias dá por mês e a água.",
  "zEye": "Picos de surf em {country}", "zLead": "{n} picos. Toque em um: para onde está voltado, que swell e que vento funcionam, quantos dias dá por mês e a água.",
  "faces": "Voltado para o {dir}",
  "iTitle": "Picos de surf: {n} em {c} países · Surf Dawn",
  "iDesc": "Os picos de surf do Surf Dawn, cada um com sua página: para onde está voltado, que swell e que vento funcionam, quantos dias dá por mês e a água.",
  "iEye": "Picos de surf", "iH": "{n} picos, cada um com sua página.",
  "mapE": "O mapa", "mapH": "Os picos no mapa do mundo.",
  "mapN": "O que se sobreporia vai junto. Toque num número para ir ao país.",
  "more": " e mais {n}",
  "swipe": "Deslize o mapa para ver o mundo todo.",
  "nSpots": ("{n} pico", "{n} picos"), "nCountries": ("{n} país", "{n} países"), "nZones": ("{n} zona", "{n} zonas"),
  "credit": "Uruguai · foto @vistaleste",
  "band": "Escolha o pico. <em>O app diz quando.</em>",
  "iLead": "Para onde cada um está voltado, que swell e que vento funcionam, quantos dias dá por mês e a água. O de hoje, no app.",
  "and": " e ", "km": "km",
  "dir16": ["norte", "nor-nordeste", "nordeste", "lés-nordeste", "leste", "lés-sudeste", "sudeste", "su-sudeste", "sul",
            "su-sudoeste", "sudoeste", "oés-sudoeste", "oeste", "oés-noroeste", "noroeste", "nor-noroeste"],
  "from8": ["do norte", "do nordeste", "do leste", "do sudeste", "do sul", "do sudoeste", "do oeste", "do noroeste"],
  "months": ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"],
  # Los picos, en video (21/12/2026), on the way in
  "vEye": "Os picos, em vídeo", "vH": "Veja como é antes de ir.", "vSoon": "No Android, em breve",
  "vP": "No app do celular, o botão ▶ da página do pico abre o vídeo dele: o lugar, o que há em volta e as ondas em vários dias. O primeiro, LA POSTA, no Uruguai.",
  "vAsk": "Faça o vídeo do seu pico", "vAlt": "O vídeo de LA POSTA, com a praia e as pedras vistas do alto",
  "vSee": "Veja o de {name}",
  "vidE": "O vídeo do pico", "vidH": "Assim é {name}.", "vidT": "{name}, o vídeo",
  "vidBy": "Vídeo de {by}, no canal do Surf Dawn.", "vidYT": "Abra no YouTube",
  "cams": "Câmeras", "cEye": "Câmeras ao vivo", "cH": "O mar agora, em {n} picos.",
  "cTitle": "Câmeras de surf ao vivo: {n} picos em {c} países · Surf Dawn",
  "cDesc": "As câmeras ao vivo de {n} picos de surf, por país. Cada uma abre na página do seu dono.",
  "cLead": "Toque em um ponto ou abra um país: cada câmera abre na página do seu dono, em outra aba. No app do celular, elas estão na página de cada pico.",
  "cMapN": "Cada ponto é um pico com câmera: toque nele.", "cGo": "Como é {name} e quando funciona", "close": "Fechar",
  "cNote": "As câmeras são dos seus donos: o Surf Dawn só leva você até a página delas. Uma não funciona ou você conhece outra?", "cWrite": "Escreva para nós",
  "jEye": "Adicione sua câmera", "jH": "Tem uma câmera olhando para o mar?", "jSoon": "No Android, em breve",
  "jWhere": "De uma casa, um quiosque ou uma escola de surf de frente para o mar, com uma câmera, um computador ou até um celular. Adicione pelo app: em Ajustes, «Adicione sua câmera», ou no menu ⋯ do pico dela. Só YouTube.",
  "jSteps": [("Sua transmissão", "Você cola o link do seu canal ou do seu vídeo ao vivo. O app confere se está ao vivo e se dá para ver dentro do app; se não, diz o que mudar no YouTube."),
             ("O pico", "O que a sua câmera olha: o app mostra os mais perto, ou você procura."),
             ("Você", "Como vamos chamá-la e, se quiser, como falar com você. Você aceita que o Surf Dawn a mostre na página do pico e manda o pedido por e-mail.")],
  "jNote": "A gente confere e, se entrar, ela aparece no app e nesta página sem esperar uma versão nova do app.",
  "jAlt": "Adicione sua câmera no Surf Dawn: a transmissão em cima e os três passos prontos (sua transmissão, o pico e você)",
  "jRules": [("Ao vivo no YouTube", "E liberada para aparecer fora do YouTube: «Permitir incorporação» marcado."),
             ("Olhando para o mar", "Não para uma rua nem para as pessoas."), ("Sua", "Ou com a permissão do dono.")],
  "yEye": "Do zero", "yH": "Sua transmissão no YouTube, em seis passos.", "yStudio": "Abrir o YouTube Studio",
  "ySteps": [("A câmera", "Uma câmera IP que transmita por RTMP (está na ficha dela), um computador com o OBS, que é grátis, ou um celular, com o app do YouTube (pede 50 inscritos) ou com um que transmita por RTMP, como o Larix. Olhando para o mar, com energia e boa internet: uns 5 Mbps de upload para 1080p."),
             ("Ative as transmissões no seu canal", "No YouTube Studio, Criar → Transmitir ao vivo. Na primeira vez, o YouTube pede para verificar sua conta com seu telefone e leva até 24 horas para liberar."),
             ("Conecte a câmera", "Em Transmitir ao vivo → Transmissão, copie o URL da transmissão e a chave, e cole na câmera, no OBS ou no Larix. A chave padrão não muda de uma transmissão para outra."),
             ("Transmitindo o dia todo", "Nas configurações da transmissão, ative o início automático e desative a interrupção automática: se cair a luz ou a internet, ela volta sozinha, sem você mexer em nada."),
             ("Aparecendo fora do YouTube", "Visibilidade: Pública. Nos detalhes da transmissão, toque em «Mostrar mais» e, em Licença, deixe marcado «Permitir incorporação»: sem isso, nenhum app consegue mostrá-la."),
             ("Cole o link", "O do seu canal terminado em /live (youtube.com/@seucanal/live): leva sempre à sua transmissão do momento, mesmo se cair e voltar.")],
  "nCams": ("{n} câmera", "{n} câmeras"), "open": "{name}, em outra aba",
  "m1": "JFMAMJJASOND", "lycra": "lycra", "boots": "botas", "bootsGloves": "botas e luvas", "to": "{a} a {b}", "allYear": "o ano todo",
 },
}
SMALL = {"de", "del", "la", "las", "los", "el", "y", "da", "das", "do", "dos", "e", "of", "the", "and", "du", "des", "le",
         "les", "en", "di", "von", "van", "der", "al", "à", "aux", "au", "on", "at", "aan", "op", "ter", "sur", "dei", "della"}


def esc(s):
    return html.escape(s, quote=False)


def pretty(name):
    """A spot's name as the data repo writes it (EL EMIR, PRAIA DO ROSA) for a page: El Emir, Praia do Rosa."""
    out = []
    for i, w in enumerate(name.lower().split(" ")):
        if i and w in SMALL:
            out.append(w)
            continue
        # a capital after a hyphen, a bracket or a dot (Pehuén-Có, T-Street), and after an apostrophe only past one
        # letter (O'Neill, L'Anse): Swami's, Ho'okipa
        w = re.sub(r"(^|[-(/.])([^\W\d_])", lambda m: m.group(1) + m.group(2).upper(), w)
        out.append(re.sub(r"(^[^\W\d_]['’])([^\W\d_])", lambda m: m.group(1) + m.group(2).upper(), w))
    return " ".join(out)


def slug(name):
    s = unicodedata.normalize("NFKD", name.replace("'", "").replace("’", "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "pico"


def num(n, l):
    s = "{:,}".format(n)
    return s if l == "en" else s.replace(",", ".")


def said(xs, l):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + T[l]["and"] + xs[-1]


def off(a, b):
    d = abs(a - b) % 360
    return 360 - d if d > 180 else d


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[1], a[2], b[1], b[2]))
    return 6371 * math.acos(min(1, math.sin(la1) * math.sin(la2) + math.cos(la1) * math.cos(la2) * math.cos(lo1 - lo2)))


def dir16(deg, l):
    return T[l]["dir16"][int((deg % 360) / 22.5 + 0.5) % 16]


def from8(mid, half, l):
    """The eight winds within half (°) of mid, «del oeste y del noroeste»; the nearest when none is."""
    i8 = [i for i in range(8) if off(i * 45, mid) < half] or [int((mid % 360) / 45 + 0.5) % 8]
    if l == "en":   # from the west and northwest
        return "from the " + said([T[l]["from8"][i][len("from the "):] for i in i8], l)
    return said([T[l]["from8"][i] for i in i8], l)


def cap(s):
    return s[:1].upper() + s[1:]


def suit(water, air):
    """Weather.suit with no wind (the air as it is), named as Suit.name: (thickness, 0 / 1 boots / 2 boots and gloves)."""
    t = water + max(-3, min(0, (air - water) / 3))
    thick = "lycra" if t >= 24 else "shorty" if t >= 21 else "3/2" if t >= 17 else "4/3" if t >= 13 else "5/4" if t >= 10 else "6/5"
    return thick, 2 if water < 13 else 1 if water < 15 else 0


def months(ms, l):
    """Months in a row (3 or more, round the year), «noviembre a marzo»; the others one by one."""
    names, runs = T[l]["months"], []
    if len(ms) == 12:
        return T[l]["allYear"]
    for i in ms:
        if (i - 1) % 12 in ms:
            continue
        n = 1
        while (i + n) % 12 in ms and n < len(ms):
            n += 1
        runs.append((i, n))
    out = []
    for i, n in runs:
        if n > 2:
            out.append(T[l]["to"].format(a=names[i], b=names[(i + n - 1) % 12]))
        else:
            out += [names[(i + k) % 12] for k in range(n)]
    return said(out, l)


def best_run(days):
    """The longest run of months in a row, round the year, with more than half the days that give: (first, length)."""
    good = [d > 15 for d in days]
    if all(good):
        return 0, 12
    best = (0, 0)
    for s in range(12):
        if good[s] and not good[s - 1]:
            n = 0
            while good[(s + n) % 12]:
                n += 1
            best = max(best, (n, -s))
    return -best[1], best[0]


# ---- the parts of a spot's page ----

def compass(facing, window):
    """The beach from above: the land behind it, the swell that comes in straight (35° each side of its window) in
    violet, the offshore wind (45° each side of the land) in teal, where it faces and the north."""
    c = 66
    pt = lambda b, r: (c + r * math.sin(math.radians(b)), c - r * math.cos(math.radians(b)))

    def wedge(mid, half, r, color):
        (x1, y1), (x2, y2) = pt(mid - half, r), pt(mid + half, r)
        return '<path d="M66 66L%.1f %.1fA%d %d 0 0 1 %.1f %.1fZ" fill="%s"/>' % (x1, y1, r, r, x2, y2, color)
    (lx1, ly1), (lx2, ly2) = pt(facing - 90, 60), pt(facing + 90, 60)
    nx, ny = pt(0, 51)
    fx, fy = pt(facing, 34)
    return ('<svg viewBox="0 0 132 132" aria-hidden="true"><circle cx="66" cy="66" r="60" fill="rgba(61,123,255,.22)"/>'
            + wedge(facing + 180, 90, 60, "rgba(196,168,120,.38)") + wedge(window, 35, 56, "rgba(138,85,255,.7)")
            + wedge(facing + 180, 45, 56, "rgba(61,214,208,.6)")
            + '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#C4A878" stroke-width="3" stroke-linecap="round"/>' % (lx1, ly1, lx2, ly2)
            + '<defs><marker id="ah" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
              '<path d="M0 0L10 5L0 10z" fill="#F2F5F7"/></marker></defs>'
            + '<line x1="66" y1="66" x2="%.1f" y2="%.1f" stroke="#F2F5F7" stroke-width="2.5" marker-end="url(#ah)"/>' % (fx, fy)
            + '<text x="%.1f" y="%.1f" text-anchor="middle" dominant-baseline="middle" fill="#A3B3B9" font-size="11" font-weight="600">N</text>' % (nx, ny)
            + '<circle cx="66" cy="66" r="60" fill="none" stroke="rgba(154,171,178,.3)"/></svg>')


def face(spot, l, least=None):
    """least: the energy in kJ a spot that only works with a big sea starts at (the zone's "mn"), said as the height of
    9 s waves that have it (1.962 × (m × s)², Score.energy); under 1 m, without calling it big."""
    t = T[l]
    facing, window = spot[3], spot[4]
    a, b = (window - 35) % 360, (window + 35) % 360
    high = 0 if least is None else round(math.sqrt(least / 1.962) / 9, 1)
    return ('<section id="como"><span class="eyebrow">%s</span><h2>%s</h2><div class="box face">%s<dl>'
            '<div class="sw"><dt>%s</dt><dd>%s</dd></div><div class="wd"><dt>%s</dt><dd>%s.</dd></div>'
            '<div class="lk"><dt>%s</dt><dd>%s</dd></div>%s</dl></div></section>'
            % (esc(t["howE"]), esc(t["howH"].format(dir=dir16(facing, l))), compass(facing, window),
               esc(t["swellT"]), esc(t["swell"].format(From=cap(from8(window, 35, l)), a=a, b=b)),
               esc(t["windT"]), esc(cap(from8(facing + 180, 45, l))),
               esc(t["seaT"]), esc(t["sea"].format(From=cap(from8(facing, 45, l)))),
               "" if least is None else '<div class="lk"><dt>%s</dt><dd>%s</dd></div>'
               % (esc(t["bigT"]), esc(t["big" if high >= 1 else "some"].format(h=("%.1f" % high).replace(".0", ""))))))


def when(zone, l, name=None, own=None):
    """own: the days of spot name alone, where it only works with a big sea; the zone's are of any of its spots."""
    t = T[l]
    days, names = [math.floor(d + .5) for d in own] if own else zone["m"], t["months"]   # few days: whole, bar and number alike
    first, n = best_run(days)
    top = max(range(12), key=lambda i: days[i])
    if n == 12:
        h = t["year"]
    elif n > 1:
        h = t["run"].format(a=names[first], b=names[(first + n - 1) % 12])
    elif n == 1:
        h = t["one"].format(a=names[first])
    else:
        h = t["rare"] if own and max(days) <= 1 else t["best1"].format(a=names[top], n=round(days[top]))
    most = max(days) or 1
    bars = "".join('<div><b>%d</b><i style="height:%d%%"></i></div>' % (round(d), max(2, round(84 * d / most))) for d in days)
    best = sorted(sorted(range(12), key=lambda i: -days[i])[:3])
    if own:                                      # few days: a month that only ties with the fourth is not one of the best
        best = [i for i in best if days[i] > sorted(days)[-4]] or best
    y0, y1 = zone["y"].split("-")
    return ('<section id="cuando"><span class="eyebrow">%s</span><h2>%s</h2><div class="box"><p class="say">%s</p>'
            '<div class="months">%s</div><div class="mnames">%s</div><p class="note">%s</p></div></section>'
            % (esc(t["whenE"]), esc(h), esc(t[("ownP" if max(days) else "ownR") if own else "whenP"].format(name=name, zone=zone["name"][l], best=said([names[i] for i in best], l))),
               bars, "".join("<span>%s</span>" % m for m in t["m1"]), esc(t["ownN" if own else "whenN"].format(y0=y0, y1=y1))))


def water(zone, l):
    t = T[l]
    w, air, names = zone["tw"], zone["tn"], t["months"]
    lo, hi = min(range(12), key=lambda i: w[i]), max(range(12), key=lambda i: w[i])
    warm = lambda x: "#FF9240" if x >= 21 else "#FFD60A" if x >= 17 else "#3DD6D0" if x >= 13 else "#6CC4FF"
    cells = "".join('<div style="background:%s26;color:%s">%d°<small>%s</small></div>' % (warm(x), warm(x), round(x), t["m1"][i])
                    for i, x in enumerate(w))
    groups = {}
    for i in range(12):
        groups.setdefault(suit(w[i], air[i]), []).append(i)
    rows = "".join('<div><b>%s</b><span>%s</span></div>'
                   % (esc((t["lycra"] if thick == "lycra" else thick) + ("" if not k else " + " + (t["boots"] if k == 1 else t["bootsGloves"]))),
                      esc(cap(months(ms, l)))) for (thick, k), ms in groups.items())
    y0, y1 = zone["yw"].split("-")
    return ('<section id="agua"><span class="eyebrow">%s</span><h2>%s</h2><div class="box"><div class="water">%s</div>'
            '<div class="suits">%s</div><p class="note">%s</p></div></section>'
            % (esc(t["waterE"]), esc(t["waterH"].format(lo=round(w[lo]), mlo=names[lo], hi=round(w[hi]), mhi=names[hi])),
               cells, rows, esc(t["waterN"].format(y0=y0, y1=y1))))


def app_box(name, l):
    """The app, at the end: today at the spot (name; None: the way in, today's forecast)."""
    t = T[l]
    return ('<section id="app"><div class="app"><h3>%s</h3><p>%s</p><div class="actions"><a class="btn" href="@instalar">%s</a>'
            '<a class="btn ghost" href="@index">%s</a></div></div></section>'
            % (esc(t["appH"].format(name=name) if name else t["today"]), esc(t["appP"]), esc(t["install"]), esc(t["what"])))


def crumbs(items, cur):
    """Inicio › the steps up › the page, as on every page of the site (site_gen.crumbs; its words: lHome, crumbs)"""
    sep = '<span class="sep" aria-hidden="true">›</span>'
    return ('<nav class="crumbs" aria-label="Estás en" data-t-label="crumbs"><a href="@index" data-t="lHome">Inicio</a>%s%s'
            '<span aria-current="page">%s</span></nav>' % (sep, "".join('<a href="%s">%s</a>%s' % (h, esc(n), sep) for n, h in items), esc(cur)))


# ---- the way in: the world ----

PIN = ('<span class="pin"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
       '<path d="M9 11a3 3 0 1 0 6 0a3 3 0 0 0 -6 0"/><path d="M17.66 16.66l-4.24 4.24a2 2 0 0 1 -2.83 0l-4.25 -4.24a8 8 0 1 1 '
       '11.32 0z"/></svg><span>%s</span></span>')
# the map in degrees, as web/mundo.svg (tools/web_images.py in surf-dawn: the apps' land in dots): x the longitude, y the
# latitude down, from 80° N to 60° S
VIEW = (-180, -80, 360, 140)
# how the bubbles are drawn on a wide screen and on a phone: the map's width in px there, a bubble's radius in px (the
# least, how much it grows with the root of its spots, the most), the number's size and how many groups get a name; on
# a phone the map is twice its width, and slides
WIDE = dict(cls="wide", px=1000, r=(11, 1.6, 26), font=13, names=10)
NARROW = dict(cls="narrow", px=680, r=(10, 1.1, 20), font=11, names=7)   # on a phone it scrolls sideways


def pin(t):
    return PIN % esc(t["credit"])


def plural(forms, n, l):
    return forms[0 if n == 1 else 1].format(n=num(n, l))


def flag(code):
    return "".join(chr(0x1F1E6 + ord(ch) - 65) for ch in code)


def groups(d, how):
    """The zones as bubbles on the map, those that would overlap together (as in the phones' Tus picos): each
    [x, y, spots, zones], x and y the middle of its spots."""
    k = 360 / how["px"]                                          # degrees a px
    rad = lambda n: min(how["r"][2], how["r"][0] + how["r"][1] * math.sqrt(n)) * k
    gs = []
    for z in d["regions"].values():
        if z["s"]:
            lat = sum(s[1] for s in z["s"]) / len(z["s"])
            lon = math.degrees(math.atan2(sum(math.sin(math.radians(s[2])) for s in z["s"]),
                                          sum(math.cos(math.radians(s[2])) for s in z["s"])))
            gs.append([lon, -lat, len(z["s"]), [z]])
    while True:
        best = None
        for i in range(len(gs)):
            for j in range(i + 1, len(gs)):
                a, b = gs[i], gs[j]
                over = (rad(a[2]) + rad(b[2])) * 1.1 - math.hypot(a[0] - b[0], a[1] - b[1])
                if over > 0 and (best is None or over > best[0]):
                    best = (over, i, j)
        if best is None:
            return gs, rad
        _, i, j = best
        a, b = gs[i], gs[j]
        n = a[2] + b[2]
        gs[i] = [(a[0] * a[2] + b[0] * b[2]) / n, (a[1] * a[2] + b[1] * b[2]) / n, n, a[3] + b[3]]
        del gs[j]


def world(d, l, path, how):
    """The bubbles over the world in dots for one screen: each with its spots and a link to its country (to its
    continent when it has more than one), and a name on the biggest ones where it fits, as in the post of the world."""
    gs, rad = groups(d, how)
    k = 360 / how["px"]
    font = how["font"] * k
    out, boxes = [], [(g[0] - rad(g[2]), g[1] - rad(g[2]), g[0] + rad(g[2]), g[1] + rad(g[2])) for g in gs]
    names = []
    for g in sorted(gs, key=lambda g: -g[2]):
        cs = []
        for z in g[3]:
            if z["c"] not in cs:
                cs.append(z["c"])
        conts = []
        for c in sorted(cs, key=lambda c: -sum(len(z["s"]) for z in g[3] if z["c"] == c)):
            code = d["countries"][c][3]
            if code not in conts:
                conts.append(code)
        cn = {c[0]: c[1 + LANGS.index(l)] for c in d["continents"]}
        # one country, by its name; up to three, the biggest «y 2 más»; more, the continents and how many countries
        top = max(cs, key=lambda c: sum(len(z["s"]) for z in g[3] if z["c"] == c))
        href = "#" + top.lower() if len(cs) <= 3 else "#c-" + conts[0].lower()
        name = "%s %s" % (flag(top), d["countries"][top][LANGS.index(l)])
        if 1 < len(cs) <= 3:
            name += T[l]["more"].format(n=len(cs) - 1)
        elif len(cs) > 3:
            name = "%s · %s" % (said([cn[c] for c in conts], l), plural(T[l]["nCountries"], len(cs), l))
        title = "%s: %s" % (name, plural(T[l]["nSpots"], g[2], l))
        r = rad(g[2])
        out.append('<a href="%s"><title>%s</title><circle cx="%.1f" cy="%.1f" r="%.2f"/><text x="%.1f" y="%.1f" font-size="%.1f">%d</text></a>'
                   % (href, esc(title), g[0], g[1], r, g[0], g[1] + font * 0.36, font, g[2]))
        if len(names) < how["names"]:
            w, h = (len(name) * 0.56 + 1.6) * font, font * 1.9
            for x, y in ((g[0] + r + font * 0.4, g[1] - h / 2), (g[0] - r - font * 0.4 - w, g[1] - h / 2),
                         (g[0] - w / 2, g[1] - r - font * 0.3 - h), (g[0] - w / 2, g[1] + r + font * 0.3)):
                box = (x, y, x + w, y + h)
                inside = VIEW[0] <= x and x + w <= VIEW[0] + VIEW[2] and VIEW[1] <= y and y + h <= VIEW[1] + VIEW[3]
                if inside and not any(box[0] < b[2] and b[0] < box[2] and box[1] < b[3] and b[1] < box[3] for b in boxes):
                    boxes.append(box)
                    names.append('<a href="%s" class="name"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f"/>'
                                 '<text x="%.1f" y="%.1f" font-size="%.1f">%s</text></a>'
                                 % (href, x, y, w, h, h / 2, x + font * 0.8, y + h / 2 + font * 0.36, font, esc(name)))
                    break
    return ('<svg class="pins %s" viewBox="%d %d %d %d" aria-label="%s">%s%s</svg>'
            % (how["cls"], VIEW[0], VIEW[1], VIEW[2], VIEW[3], esc(T[l]["mapH"]), "".join(out), "".join(names)))


# ---- the pages ----

def promise(text, zone):
    """A page's lead or description; a zone with no normals yet (new: they take the next day's ERA5) promises neither the
    days of each month nor the wetsuit."""
    return text if zone["m"] else re.sub(r", (cuántos días|how many days|quantos dias) .*\.$", ".", text)


def load():
    d = json.load(open(DATA, encoding="utf-8"))
    for rid, z in d["regions"].items():
        z["id"] = rid
        z["name"] = dict(zip(LANGS, z["n"]))
        z["country"] = dict(zip(LANGS, d["countries"][z["c"]][:3]))
        seen = {}
        z["pages"] = []
        for s in z["s"]:
            k = slug(s[0])
            seen[k] = seen.get(k, 0) + 1
            z["pages"].append(k if seen[k] == 1 else "%s-%d" % (k, seen[k]))
    return d


OUT = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" '
       'aria-hidden="true"><path d="M7 17L17 7M9 7h8v8"/></svg>')
CHEV = ('<svg class="chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>')
CAMS_JS = "web/camaras.js"


def cam_dots(rows, cls, px, path, rel):
    """The spots with a cam as dots over the world (the way in's map and its degrees): each a link to its spot's page,
    which web/camaras.js turns into its card; the dot 4 px and its halo 6 px on a map px wide."""
    k = 360 / px
    return ('<svg class="dots %s" viewBox="%d %d %d %d">%s</svg>' % (cls, VIEW[0], VIEW[1], VIEW[2], VIEW[3], "".join(
        '<a href="%s" data-k="%d"><title>%s</title><circle class="halo" cx="%.2f" cy="%.2f" r="%.2f"/><circle class="dot" cx="%.2f" '
        'cy="%.2f" r="%.2f"/></a>' % (rel(page, path), i, esc(pretty(sp[0])), sp[2], -sp[1], 6 * k, sp[2], -sp[1], 4 * k)
        for i, (z, sp, page, cs) in enumerate(rows))))


# the three rules' icons: a live video, the sea, a person
RULE_ICONS = ['<rect x="3" y="5" width="18" height="14" rx="4"/><path d="M10 9.5v5l4.5-2.5z"/>',
              '<path d="M3 10c2.5-3 5.5-3 8 0s5.5 3 8 0"/><path d="M3 16c2.5-3 5.5-3 8 0s5.5 3 8 0"/>',
              '<circle cx="12" cy="7" r="3"/><path d="M6 21v-3a6 6 0 0 1 12 0v3"/>']
STUDIO = "https://studio.youtube.com/"


def cam_join(l):
    """Suma tu cámara (20/12/2026, «en la web esta la info de agregar cam?»): what the phones' Suma tu cámara asks (its
    three steps, the iPhone's capture with them done: imgs_manual.py's iphone-camara), which cams go in, and Tu directo
    en YouTube, the app's six steps to go live from nothing. The pill: not on Google
    Play yet."""
    t = T[l]
    step = lambda n, b: '<li><div><b>%s</b><p>%s</p></div></li>' % (esc(n), esc(b))
    return ('<section id="suma" class="camjoin"><span class="eyebrow">%s</span><h2>%s</h2>'
            '<p class="next" style="flex-wrap:wrap"><span class="soon">%s</span><span>%s</span></p>'
            '<!--TUTORIAL camara--><article class="feature"><img class="phone" src="web/iphone-camara-%s.webp" width="440" height="930" alt="%s" loading="lazy">'
            '<div><ol class="keys">%s</ol><p class="note">%s</p></div></article><div class="rules">%s</div></section>'
            '<section id="youtube" class="camjoin"><span class="eyebrow">%s</span><h2>%s</h2><ol class="keys two">%s</ol>'
            '<div class="actions"><a class="btn ghost" href="%s" target="_blank" rel="noopener">%s%s</a></div></section>'
            % (esc(t["jEye"]), esc(t["jH"]), esc(t["jSoon"]), esc(t["jWhere"]), l, html.escape(t["jAlt"]),
               "".join(step(n, b) for n, b in t["jSteps"]), esc(t["jNote"]),
               "".join('<div class="rule"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
                       'stroke-linejoin="round" aria-hidden="true">%s</svg><div><b>%s</b><p>%s</p></div></div>' % (i, esc(n), esc(b))
                       for i, (n, b) in zip(RULE_ICONS, t["jRules"])),
               esc(t["yEye"]), esc(t["yH"]), "".join(step(n, b) for n, b in t["ySteps"]), STUDIO, esc(t["yStudio"]), OUT))


def cams(d, write, links, rel, css, stamp, paths):
    """camaras.html, next to Picos in the bar (the C of docs/mockups/web/camaras/ in surf-dawn, chosen on 20/12/2026):
    the world big under the title with every spot with a live cam (the data repo's camaras/camaras.json, the phones'
    Cámara en vivo) as a dot that breathes; one touched, its card with its cams, each to its owner's page in a new tab
    (the phones play YouTube's inside the app; the site only leads to them), and its page (web/camaras.js). Under it,
    each continent's countries as rows that open in their place, closed at first. The size written."""
    path = "camaras.html"
    root = ""  # at the site's root: write() and translate() give en/ and pt/ their way up
    by = {}
    for spot, owner, url in d.get("cams", []):
        by.setdefault(spot, []).append((owner, url))
    rows = [(z, sp, "picos/%s/%s.html" % (z["id"].lower(), pg), by[z["id"] + "/" + sp[0]])
            for z in d["regions"].values() for sp, pg in zip(z["s"], z["pages"]) if z["id"] + "/" + sp[0] in by]
    n_countries = len({r[0]["c"] for r in rows})
    live = '<i class="live" aria-hidden="true"></i>'
    body = {}
    for l in LANGS:
        t = T[l]
        li = LANGS.index(l)
        parts = []
        for code, *cn in d["continents"]:
            here = [r for r in rows if d["countries"][r[0]["c"]][3] == code]
            if not here:
                continue
            countries = {}
            for r in here:
                countries.setdefault(r[0]["c"], []).append(r)
            cards = []
            for c, rs in countries.items():
                names = [pretty(r[1][0]) for r in rs]
                n = sum(len(r[3]) for r in rs)
                items = "".join('<li><a class="sp" href="%s"><b>%s</b><small>%s</small></a><span class="by">%s</span></li>'
                                % (rel(page, path), esc(pretty(sp[0])), esc(z["name"][l]),
                                   "".join('<a href="%s" target="_blank" rel="noopener" aria-label="%s">%s%s</a>'
                                           % (html.escape(url), html.escape(t["open"].format(name=owner)), esc(owner), OUT) for owner, url in cs))
                                for z, sp, page, cs in rs)
                cards.append('<details class="country" id="%s"><summary class="krow"><span class="flag">%s</span><span class="kt"><b>%s</b>'
                             '<small>%s</small></span><span class="kn" title="%s">%s%d</span>%s</summary><ul class="cams">%s</ul></details>'
                             % (c.lower(), flag(c), esc(d["countries"][c][li]),
                                esc(", ".join(names[:3]) + (t["more"].format(n=len(names) - 3) if len(names) > 3 else "")),
                                html.escape(plural(t["nCams"], n, l)), live, n, CHEV, items))
            parts.append('<section class="cont" id="c-%s"><span class="eyebrow">%s · %s</span><h2>%s</h2><div class="countries">%s</div></section>'
                         % (code.lower(), esc(plural(t["nSpots"], len(here), l)), esc(plural(t["nCountries"], len(countries), l)), esc(cn[li]),
                            "".join(cards)))
        data = {"s": [{"n": pretty(sp[0]), "z": z["name"][l], "c": d["countries"][z["c"]][li], "f": flag(z["c"]), "p": rel(page, path),
                       "k": [list(c) for c in cs]} for z, sp, page, cs in rows],
                "w": {"one": t["nCams"][0], "many": t["nCams"][1], "go": t["cGo"], "close": t["close"], "open": t["open"]}}
        body[l] = links('<header class="hero camh"><div class="wrap"><div>%s<span class="eyebrow">%s%s</span><h1>%s</h1><p class="lead">%s</p>'
                        '<div class="kmap"><div class="mapscroll"><div class="mapa"><img src="%sweb/mundo.svg" alt="" width="360" height="140">%s%s</div></div>'
                        '<p class="note"><span class="swipe">%s </span>%s <a href="https://www.openstreetmap.org/copyright">© OpenStreetMap</a></p></div>'
                        '</div></div></header><main class="wrap">%s<p class="note camsnote">%s <a href="@contacto">%s</a></p>%s%s</main>'
                        '<div class="ksheet" role="dialog" aria-labelledby="ksheet-h"><div class="pan"></div></div>'
                        '<script type="application/json" id="camsdata">%s</script>'
                        % (crumbs([], t["cams"]), live, esc(t["cEye"]), esc(t["cH"].format(n=num(len(rows), l))), esc(t["cLead"]),
                           root, cam_dots(rows, "wide", 1000, path, rel), cam_dots(rows, "narrow", 820, path, rel), esc(t["swipe"]), esc(t["cMapN"]),
                           "".join(parts), esc(t["cNote"]), esc(t["cWrite"]), cam_join(l), app_box(None, l),
                           json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")), path)
    meta = {"nav": "camaras", "body": "fot", "og": "web/foto-ola.jpg",
            "title": {l: T[l]["cTitle"].format(n=num(len(rows), l), c=n_countries) for l in LANGS},
            "desc": {l: T[l]["cDesc"].format(n=num(len(rows), l)) for l in LANGS}}
    paths.append(path)
    return write(path, meta, body, css=css(path), js='<script src="%s%s?v=%s"></script>' % (root, CAMS_JS, stamp(CAMS_JS)))


# its style goes in the way in's own <style>: in web/picos.css it would change the version of every spot's page
VIDEOS_CSS = (".spotvideo { margin: 26px 0 22px; max-width: 860px; border-radius: 26px; overflow: hidden; border: 1px solid var(--hair); }\n"
              ".spotvideo img { display: block; width: 100%; height: auto; }\n"
              ".spotvideo:has(iframe) { background: #0B2530 url(/web/ola.svg) center / min(40%, 240px) no-repeat; }\n"   # until YouTube's player paints over it
              # (light, as its page: a frame of another colour scheme than its document is painted white while it loads)
              ".spotvideo iframe { display: block; width: 100%; aspect-ratio: 16 / 9; height: auto; border: 0; color-scheme: light; }\n"
              )


def spot_videos(l, root, films):
    """Los picos, en video (21/12/2026, «agregar lo que falte a la web que es esto de los videos de los picos»): what the
    phones' ▶ on a spot's page opens, with LA POSTA's, the first; how to send one, on Fotógrafos (#video). The pill:
    not on Google Play yet. films: [(name, its page from here)] of the spots with a film, played on
    their page (spot_film): LA POSTA's picture and a button to each."""
    t = T[l]
    first = films[0][1] if films else None
    pic = '<img src="%sweb/pico-laposta.webp" width="1200" height="675" alt="%s" loading="lazy">' % (root, html.escape(t["vAlt"]))
    see = "".join('<a class="btn" href="%s">%s</a>' % (page, esc(t["vSee"].format(name=name))) for name, page in films)
    return ('<section id="videos" class="camjoin"><span class="eyebrow">%s</span><h2>%s</h2>'
            '<p class="next" style="flex-wrap:wrap"><span class="soon">%s</span><span>%s</span></p>'
            '<figure class="spotvideo">%s</figure>'
            '<div class="actions">%s<a class="btn ghost" href="@fotografos#video">%s</a></div></section>'
            % (esc(t["vEye"]), esc(t["vH"]), esc(t["vSoon"]), esc(t["vP"]),
               '<a href="%s">%s</a>' % (first, pic) if first else pic, see, esc(t["vAsk"])))


def spot_film(name, film, l):
    """The spot's film from YouTube (videos/videos.json of the data repo: who made it, its id and address), first on its
    page. youtube-nocookie and lazy: nothing of YouTube loads before the film is near or played."""
    t = T[l]
    who, vid, url = film
    by = who.split("·")[-1].strip()
    return ('<section id="video"><span class="eyebrow">%s</span><h2>%s</h2><figure class="spotvideo">'
            '<iframe src="https://www.youtube-nocookie.com/embed/%s" title="%s" loading="lazy" allowfullscreen '
            'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" '
            'referrerpolicy="strict-origin-when-cross-origin"></iframe></figure>'
            '<p class="note">%s <a href="%s" rel="noopener">%s</a></p></section>'
            % (esc(t["vidE"]), esc(t["vidH"].format(name=name)), vid, html.escape(t["vidT"].format(name=name)),
               esc(t["vidBy"].format(by=by)), html.escape(url), esc(t["vidYT"])))


def build(write, links, rel, stamp):
    """Every spot's page, every zone's and the way in, with site_gen's write (its layout, its languages); the paths,
    for the sitemap. links, rel and stamp are site_gen's too."""
    d = load()
    films = {spot: (who, vid, url) for spot, who, vid, url in d.get("videos", [])}
    css = lambda path: '<link rel="stylesheet" href="%s%s?v=%s">' % (rel("", path) if "/" in path else "", CSS, stamp(CSS))
    total, n_countries = sum(len(z["s"]) for z in d["regions"].values()), len({z["c"] for z in d["regions"].values()})
    paths, size = [], 0
    # the way in: the world in dots with the spots on it, then every country of each continent with its zones
    path = "picos/index.html"
    root = rel("", path)
    body = {}
    for l in LANGS:
        t = T[l]
        li = LANGS.index(l)
        parts = []
        for code, *cn in d["continents"]:
            zs = [z for z in d["regions"].values() if d["countries"][z["c"]][3] == code]
            if not zs:
                continue
            by = {}
            for z in zs:
                by.setdefault(z["c"], []).append(z)
            cards = "".join('<div class="country" id="%s"><h3><span class="flag">%s</span>%s<small>%s</small></h3><div class="near">%s</div></div>'
                            % (c.lower(), flag(c), esc(d["countries"][c][li]), esc(plural(t["nSpots"], sum(len(z["s"]) for z in zz), l)),
                               "".join('<a href="%s">%s<small>%d</small></a>' % (rel("picos/%s/" % z["id"].lower(), path), esc(z["name"][l]), len(z["s"]))
                                       for z in zz)) for c, zz in by.items())
            parts.append('<section class="cont" id="c-%s"><span class="eyebrow">%s · %s</span><h2>%s</h2><div class="countries">%s</div></section>'
                         % (code.lower(), esc(plural(t["nSpots"], sum(len(z["s"]) for z in zs), l)), esc(plural(t["nCountries"], len(by), l)),
                            esc(cn[li]), cards))
        body[l] = links('<header class="hero ola"><div class="wrap"><div>%s<span class="eyebrow">%s</span><h1>%s</h1>'
                        '<p class="lead">%s</p>%s</div></div></header>'
                        '<main class="wrap"><section id="mapa"><span class="eyebrow">%s</span><h2>%s</h2><div class="box mapbox">'
                        '<div class="mapscroll"><div class="mapa"><img src="%sweb/mundo.svg" alt="" width="360" height="140">%s%s</div></div>'
                        '<p class="note"><span class="swipe">%s </span>%s <a href="https://www.openstreetmap.org/copyright">© OpenStreetMap</a></p></div></section>'
                        '%s%s<div class="photoband" style="background-image:url(\'%sweb/foto-espera.jpg\')">'
                        '<p>%s</p>%s</div>%s</main>'
                        % (crumbs([], t["spots"]), esc(t["iEye"]), esc(t["iH"].format(n=num(total, l))), esc(t["iLead"]), pin(t),
                           esc(t["mapE"]), esc(t["mapH"]), root, world(d, l, path, WIDE), world(d, l, path, NARROW), esc(t["swipe"]), esc(t["mapN"]),
                           "".join(parts), spot_videos(l, root, [(pretty(s[0]), rel("picos/%s/%s.html" % (z["id"].lower(), p), path))
                                                                 for z in d["regions"].values() for s, p in zip(z["s"], z["pages"])
                                                                 if "%s/%s" % (z["id"], s[0]) in films]),
                           root, t["band"], pin(t), app_box(None, l)), path)
    meta = {"nav": "picos", "body": "fot", "og": "web/foto-ola.jpg", "css": VIDEOS_CSS,
            "title": {l: T[l]["iTitle"].format(n=num(total, l), c=n_countries) for l in LANGS}, "desc": {l: T[l]["iDesc"] for l in LANGS}}
    size += write(path, meta, body, css=css(path))
    paths.append(path)
    size += cams(d, write, links, rel, css, stamp, paths)
    for z in d["regions"].values():
        zdir = "picos/%s/" % z["id"].lower()
        if not z["s"]:
            continue
        # the zone
        path = zdir + "index.html"
        body = {}
        for l in LANGS:
            t = T[l]
            rows = "".join('<a href="%s"><b>%s</b><span>%s</span></a>' % (p + ".html", esc(pretty(s[0])), esc(t["faces"].format(dir=dir16(s[3], l))))
                           for s, p in sorted(zip(z["s"], z["pages"]), key=lambda x: pretty(x[0][0])))
            body[l] = links('<header class="hero"><div class="wrap"><div>%s<span class="eyebrow">%s</span><h1>%s</h1><p class="lead">%s</p></div></div></header>'
                            '<main class="wrap"><div class="list">%s</div>%s</main>'
                            % (crumbs([(t["spots"], "../"), (z["country"][l], "../#" + z["c"].lower())], z["name"][l]), esc(t["zEye"].format(country=z["country"][l])),
                               esc(z["name"][l]), esc(promise(t["zLead"], z).format(n=num(len(z["s"]), l))), rows, app_box(z["name"][l], l)), path)
        meta = {"nav": "picos", "body": "fot", "og": "web/foto-azul.jpg",
                "title": {l: T[l]["zTitle"].format(zone=z["name"][l], country=z["country"][l]) for l in LANGS},
                "desc": {l: promise(T[l]["zDesc"], z).format(n=num(len(z["s"]), l), zone=z["name"][l], country=z["country"][l]) for l in LANGS}}
        size += write(path, meta, body, css=css(path))
        paths.append(path)
        # its spots
        for i, (s, p) in enumerate(zip(z["s"], z["pages"])):
            path = zdir + p + ".html"
            name = pretty(s[0])
            near = sorted((j for j in range(len(z["s"])) if j != i), key=lambda j: km(s, z["s"][j]))[:8]
            film = films.get("%s/%s" % (z["id"], s[0]))
            body = {}
            for l in LANGS:
                t = T[l]
                chips = "".join('<a href="%s.html">%s<small>%.1f %s</small></a>' % (z["pages"][j], esc(pretty(z["s"][j][0])), km(s, z["s"][j]), t["km"])
                                for j in near)
                parts = ([spot_film(name, film, l)] if film else []) + [face(s, l, z.get("mn", {}).get(s[0]))]
                if z["m"]:
                    parts.append(when(z, l, name, z.get("own", {}).get(s[0])))
                if z["tw"] and z["tn"]:
                    parts.append(water(z, l))
                if near:
                    parts.append('<section id="cerca"><span class="eyebrow">%s</span><h2>%s</h2><div class="near">%s</div>'
                                 '<p class="note"><a href="./">%s</a> · <a href="../">%s</a></p></section>'
                                 % (esc(t["nearE"]), esc(t["nearH"].format(zone=z["name"][l])), chips,
                                    esc(t["nearN"].format(n=num(len(z["s"]), l), zone=z["name"][l])), esc(t["all"])))
                body[l] = links('<header class="hero"><div class="wrap"><div>%s<span class="eyebrow">%s</span><h1>%s</h1><p class="lead">%s</p>'
                                '<div class="actions"><a class="btn" href="@instalar">%s</a></div></div></div></header><main class="wrap">%s%s</main>'
                                % (crumbs([(t["spots"], "../"), (z["country"][l], "../#" + z["c"].lower()), (z["name"][l], "./")], name),
                                   esc(t["eye"].format(zone=z["name"][l], country=z["country"][l])), esc(name), esc(promise(t["lead"], z)),
                                   esc(t["today"]), "".join(parts), app_box(name, l)), path)
            meta = {"nav": "picos", "body": "fot", "og": "web/foto-azul.jpg",
                    "title": {l: T[l]["title"].format(name=name, zone=z["name"][l], country=z["country"][l]) for l in LANGS},
                    "desc": {l: promise(T[l]["desc"], z).format(name=name, zone=z["name"][l], country=z["country"][l]) for l in LANGS}}
            if film:
                meta["css"] = VIDEOS_CSS
            size += write(path, meta, body, css=css(path))
            paths.append(path)
    # a spot or a zone that is gone from the data (renamed, moved to another zone): its page goes too
    root, keep = os.path.dirname(HERE), set(paths)
    for prefix in ("", "en/", "pt/"):
        for top, _, files in os.walk(os.path.join(root, prefix + "picos")):
            for f in files:
                rel_path = os.path.relpath(os.path.join(top, f), os.path.join(root, prefix))
                if f.endswith(".html") and rel_path not in keep:
                    os.remove(os.path.join(top, f))
            if not os.listdir(top):
                os.rmdir(top)
    return paths, size
