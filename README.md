# surf-dawn-web

La web de **Surf Dawn** en [surfdawn.app](https://surfdawn.app/), en páginas cortas, cada una con un tema: Inicio
(`index.html`), Cómo funciona (`como-funciona/`: un día de surf en ocho momentos, cada uno su página), Garmin,
Apple, Android, Fotos, Fotógrafos, Entrenar, Preguntas, Instalar y Contacto, más Soporte y Privacidad. Cada página, en español, inglés y portugués, cada idioma con su dirección: el español en la raíz
(`garmin.html`), el inglés en `en/` (`en/garmin.html`) y el portugués en `pt/`, ya escritas en su idioma, cada una su
propia canónica con `hreflang` a las otras dos (`x-default`, la española) y las tres en el sitemap; Soporte y Privacidad
siguen siendo una página con el idioma después del `#` (`#en`). GitHub Pages la publica desde `main`: un push es
la web en un minuto.
- **Por qué cada idioma tiene su dirección** (desde el 8/12/2026): antes era una sola página en español que se traducía
  en el navegador (`?lang=en`, o el idioma del navegador), y Google, que lee en inglés, veía `garmin.html` en inglés con
  las tres `?lang=` apuntándole como canónica: Search Console la daba por «Duplicada: Google ha elegido una versión
  canónica diferente a la del usuario». Ahora nada cambia de idioma solo: ES / EN / PT llevan a la misma página en el
  otro idioma y queda elegido para la próxima visita (`localStorage`); si el navegador está en otro idioma y no se eligió
  ninguno, una línea abajo lo ofrece («View this page in English»). Un enlace viejo con `?lang=xx` o `#xx` (las fichas de
  las tiendas, los anuncios con `?ct=`) va desde la cabecera a la página de ese idioma, con el resto de la dirección.

- **Las páginas no se editan a mano** (salvo Soporte y Privacidad): `python3 tools/site_gen.py` las
  escribe todas desde `tools/site/`, `tools/como_funciona.py` y `tools/picos.py`, y pone al día `sitemap.xml` (la fecha de las que
  cambiaron). La cabecera, el menú del celular y el pie están una sola vez, en `tools/site/layout.html`; la parte
  de cada página, en español, en `tools/site/pages/<página>.html`, con un comentario arriba que dice su título y su
  descripción en los tres idiomas, qué enlace de la cabecera se marca y su foto para cuando se comparte. Un enlace
  a otra página se escribe `@garmin`, `@como`, `@m/agua` (un momento) o `@fotografos#como`: el generador pone la
  dirección, que queda dentro del idioma de la página. El inglés y el portugués de cada `data-t` (el texto), `data-h` (con
  HTML), `data-t-label` y `data-t-alt` están en `tools/site/words.json`, y el alt de cada imagen en
  `tools/site/alts.json`: el generador escribe con ellos `en/` y `pt/` (y la imagen de cada idioma, `data-img` con `{l}`). Los estilos y el script, a mano: `web/site.css` y `web/site.js` (todas),
  `web/pasos.css` y `web/pasos.js` (los momentos). `tools/` no entra en los buscadores (`robots.txt`).
- **Cómo funciona** (`como-funciona/<momento>.html`: noche, despertar, playa, agua, salir, volviendo, casa, entrenar), pensado
  primero para el celular y para quien nunca abrió la app. En cada momento, una pantalla por vez, Garmin primero, la
  imagen de cada aparato con puntos numerados y la explicación de cada número (tocar uno marca el otro), y tarjetas
  chicas para lo que no tiene pantalla. En una pantalla ancha: arriba, fija, la tira de los ocho momentos con el
  actual marcado, las pantallas en pestañas y, abajo, anterior y siguiente. En el celular (menos de 900 px, desde el 9/12/2026),
  nada fijo salvo un botón redondo abajo a la derecha con lo que va del día, que abre los ocho en una hoja (`day_sheet`, un
  `<dialog>`). La cabecera se va al bajar y vuelve al subir; cada pantalla es una fila (`row`) que se abre en su
  lugar, y puede no haber ninguna abierta. «Además» muestra cuatro tarjetas y el resto atrás de «Ver N más» cuando
  son más de seis (`FOLD`), y al final va el momento siguiente en una tarjeta grande, con su ícono y lo que contesta. La entrada (`como-funciona/`) muestra los ocho como una línea del día (la hora de la mañana del demo, el ícono y la
  pantalla real, Garmin primero: `DAY` en `tools/como_funciona.py`) y cómo se leen los colores (el semáforo). Los textos,
  las pantallas, dónde cae cada número sobre cada imagen (`devices`, en % del ancho y del alto) y las tarjetas están
  en `tools/como_funciona.py`, escritos enteros en cada idioma. Si cambia una imagen, revisar sus números.
- **Picos** (`picos/`, issue #109 de las apps, la A de `docs/mockups/web/picos/`, elegida el 15/12/2026): una página
  por pico (`picos/<zona>/<pico>.html`), una por zona y la entrada, para las búsquedas como «olas El Emir». Cada pico dice
  hacia dónde mira, el swell que le entra de frente y el viento terral (las reglas del puntaje de las apps), los días
  que da cada mes y el agua con su traje (lo normal de su zona, Cómo viene en el teléfono; un pico que solo anda con mar grande, sus propios días y desde qué mar), y los picos cerca. Nada de
  hoy: lo de hoy, en la app. Salen de `tools/site/picos.json`, que escribe `python3 tools/picos_data.py ~/surf-dawn-data`
  desde el `origin/main` del repo de datos: correrlo cuando cambien los picos o lo normal, y después el generador, que
  borra las páginas de los picos que ya no están. Las páginas y sus textos, en `tools/picos.py`; el estilo, en
  `web/picos.css`.
- **Cámaras** (`camaras.html`, en el menú al lado de Picos, desde el 20/12/2026: «agregar sección cámaras en la web y
  tener la lista de ellos con su link a abrirlos en otra pestaña»): cada pico con cámara en vivo (Cámara en vivo en los
  teléfonos), en el mundo y por continente y país; cada cámara lleva a la página de su dueño, en otra pestaña (las de
  YouTube se ven dentro de la app; la web solo lleva hasta ellas). Desde el mismo día con la C de
  `docs/mockups/web/camaras/` de las apps («mejora la web que sean colapsables y vengan colapsados […] o en un mundo
  mapa»): el mundo grande debajo del título, con un punto que respira por pico; al tocarlo, una tarjeta con sus cámaras
  y su página (`web/camaras.js`). Debajo, cada país es una fila que se abre en su lugar, cerrada al entrar
  (`camaras.html#br` la abre). Sale de `camaras/camaras.json` del
  repo de datos, por `tools/picos_data.py` como los picos: correrlo cuando cambie esa lista (`tools/parity.py picos` de
  las apps avisa). La escribe `cams()` de `tools/picos.py`.
- **La ola que rompe en las esperas** (`web/ola.svg`, desde el 22/12/2026: «usarlo en la web tambien si algo tiene que
  cargar»): la de los teléfonos, del mismo dibujo (`python3 tools/wave_break.py <acá>/web/ola.svg` en el repo de las apps);
  un SVG que se mueve solo, quieto con menos movimiento. Va donde la página espera: encima del póster de un video de la web
  hasta que arranca (`DIALOG` en `tools/site_gen.py`) y detrás del de YouTube de un pico hasta que se pinta, nunca encima.
  Su estilo va con cada uno y no en `web/site.css`, que cambiaría la versión de todas las páginas.
- **Los videos de los picos** (desde el 21/12/2026): «Los picos, en video» en la entrada de Picos (`spot_videos()` de
  `tools/picos.py`, con un cuadro del de LA POSTA, `web/pico-laposta.webp`) dice que el pico puede tener su video en la app,
  y «Haz el video de tu pico» en Fotógrafos (`#video`) cómo tiene que ser y cómo se manda desde la app. Las dos, y
  Suma tu cámara, van con «En Android, muy pronto» desde el 22/12/2026, cuando la 1.0.29 del iPhone salió en el App Store:
  la píldora se saca cuando Google Play tenga esa versión. Su captura (`iphone-video`) es `-screenshots -demo -page spot-sumar-video -spot "UY-MAL/EL EMIR"`.
  **Desde el 21/12/2026 la página de cada pico con video lo pasa arriba de todo** («a los picos con video también ponerles
  desde YouTube»): «El video del pico», insertado desde `youtube-nocookie.com` y con `loading="lazy"`, con quién lo hizo y
  el enlace a YouTube (`spot_film()`). La lista es `videos/videos.json` del repo de datos, la misma del ▶ de los
  teléfonos, que `tools/picos_data.py` copia a `picos.json` (clave `videos`). La entrada de Picos lleva a cada uno («Mira
  el de LA POSTA»). Con un video nuevo en esa lista: `picos_data.py` y el generador, como con los picos
  (`tools/parity.py picos` de las apps avisa). El estilo va solo en esas páginas (`VIDEOS_CSS`).
- **Ambassadors** (`ambassadors.html`, en Súmate, desde el 28/12/2026, issue #123 de las apps): los embajadores de Surf Dawn,
  la C de `docs/mockups/web/riders/` («Como una historia»: una foto por pantalla y una línea en cada una). El primero,
  Dushy: quién es, su frase, sus picos (cada uno a su página), sus tablas y su video, que se pasa en su lugar desde
  `youtube-nocookie.com` y no carga nada de YouTube hasta tocarlo (`data-yt`). Sus fotos, `web/amb-<nombre>-*.webp`, son de
  @vistaleste. Sin inventar: solo lo que dio cada uno. El siguiente va debajo, con sus pantallas y su `id`
  (`ambassadors.html#<nombre>`); los puntos de la derecha se cuentan a mano, uno por pantalla.
- **Clases** (`clases/index.html`, escrita a mano como Soporte, fuera del sitemap y con `noindex`): el enlace que las
  escuelas y los coaches les mandan a sus alumnos por WhatsApp desde la app (Coaches y escuelas, issue #110 de las apps),
  `surfdawn.app/clases/#<carpeta de Google Drive>`. La carpeta va después del `#`, que el navegador no le manda a ningún
  servidor. «Abrir mis clases» abre `surfdawn://clases/<carpeta>` en la app (en Android con `intent://`, que lleva a
  Google Play si no la tiene); abajo, las tiendas y cómo pegar el enlace en la app. Elige el idioma del navegador.
- **Direcciones viejas**: la portada era una sola página larga, y sus anclas (`#dia`, `#funciones`, `#semaforo`,
  `#entrenar`, `#fotos`, `#garmin`, `#apple`, `#android`, `#preguntas`, `#instalar`) llevan a su página con un
  script en `index.html` (`HOME_MOVED` en el generador); `funciones.html` («Qué hace», hasta el 1/12/2026) lleva a
  `como-funciona/`, con `#es-agua` a `como-funciona/agua.html` y `#en-agua` a `en/como-funciona/agua.html`. Las
  `?lang=` de antes del 8/12/2026 llevan a `en/` o `pt/` (`GO` en el generador).
- **Las imágenes** van en `web/`. Las pantallas en sus aparatos (`g-*-<idioma>`, `aw-*`, `iphone-*`, `android-*`,
  `androidf-*`, `wear-*`) las dibuja `python3 tools/imgs_manual.py ../surf-dawn [web/] [--capturas <carpeta>]` con
  los dibujos de `tools/web_images.py` del repo de las apps, desde las capturas del manual (`docs/screens`) o, con
  `--capturas`, desde capturas nuevas de `main` (`<carpeta>/<es|en|pt>/<garmin|apple-watch|iphone|android|wear-os>/`,
  con los nombres del manual). Las del 1/12/2026 se sacaron así, todas en la mañana del modo demo (EL EMIR, 05:50):
  Garmin del simulador de Connect IQ (`tools/demo.py`, las esferas con `tools/preview.py`), el iPhone y el Apple Watch
  de los simuladores de Xcode (`-screenshots -demo`, `-escenario el-emir`), Android y Wear OS de los emuladores; las
  de Fotos, del álbum de verdad de @vistaleste (la app sin demo), salvo «¿Eres tú?» (`iphone-erestu`), que solo sale en
  el demo (`-page foto-album`): esa captura lleva encima una muestra de su álbum (BIKINI, 27/11/2026, FGR1633, una
  derecha como la ola del demo), con el chip de la hora y «Usar de portada» redibujados sobre la foto; y
  `iphone-sumarse` (Fotógrafos, «Desde la app»), que es `-page sumarse-listo`. Las de viajes (`iphone-viajes`,
  `iphone-porconocer`, `androidf-viajes`, `androidf-porconocer`: Tus picos en el mapa del mundo y los picos por conocer de
  Bali), con el demo de viajes por el mundo: `-screenshots -demo -mundo -page spots` y `-page spots-zona -zona ID-BAL-BUK`
  (en Android, `--ez mundo true --es zona ID-BAL-BUK`); en la carpeta de `--capturas` se llaman `mundo` y `bali`. Las del mapa del tiempo (`iphone-mapa`, `-viento`, `-swell` y
  las `androidf-` iguales) son del pronóstico de verdad en La Plage, sin demo y a la hora real: `-screenshots -page tiempo
  -capa waves|wind -quieto` y `-page tiempo-swell -quieto` (en Android `--es page tiempo --es capa waves --ez quieto true`,
  con la ubicación de La Plage puesta antes y `pm clear`); en `--capturas`, `tiempo`, `tiempo-viento` y `tiempo-swell`.
  Las de Pronóstico (`iphone-pronostico`, `android-pronostico`, `androidf-pronostico`) y las de la hoja que abre el chip
  «como tu ★★★★ del 7 feb» (`iphone-gemela`, `androidf-gemela`) se rehicieron el 3/12/2026 con las barras de la 0.9.38
  y la 0.2.15, del mismo demo (EL EMIR, 05:50): `-page forecast` y `-page gemela` (en Android `--es page gemela`); en
  `--capturas`, `forecast` y `gemela`.
  El 28/12/2026 se rehicieron con la costa de cada pico en lugar de la rosa (1.0.37), con la página del pico
  (`iphone-pico`, `androidf-pico`: `-page spot`) y la de un día flojo (`-pocomar`: `-page spot -day 2`), y se sumó la de
  comparar picos (`iphone-comparar`, `androidf-comparar`: `-page comparar -comparar <ids>`), con «Muy pronto» hasta que la
  1.0.37 esté en las tiendas; en `--capturas`, `spot`, `spot-poco-mar` y `comparar`.
  El clip del mapa de Inicio (`video/mapa_<idioma>.mp4`, 480 x 600, ~230 KB, con su poster `.jpg`) es una grabación de
  `-page tiempo -capa waves` (las rayitas en movimiento, `simctl io recordVideo`) recortada a 4:5 con ffmpeg; carga como
  los de los momentos (`video[data-clip]`), nunca con reducir movimiento o ahorro de datos. Lo que
  todavía no está en las tiendas se marca «Muy pronto». Los avisos de Sesión en el agua, los campos de datos (Marea,
  Olas y viento, Agua) y Anillos también son del simulador de Connect IQ, con compilaciones temporales en una copia
  (los avisos uno por uno; los campos en EL EMIR, con la posición dada; Anillos con un día de actividad escrito), en
  los tres idiomas. Solo las fotos salen de `tools/web_images.py` (`python3 tools/web_images.py ../surf-dawn-web/web …`).
- **Los clips de Inicio** («Un día de surf con Surf Dawn»: una tarjeta por momento, que lleva a su página de Cómo
  funciona): unos segundos mudos de cada momento, `video/pasos/<momento>_<es|en|pt>.mp4` con su poster `.jpg`
  (360 x 450, 60–230 KB cada clip, ~20 KB el poster). Los corta `python3 tools/clips.py` (necesita ffmpeg) del video del
  día de cada idioma (`video/dia_9x16_<idioma>.mp4`, porque sus pantallas y sus palabras están en ese idioma), en 4:5
  por debajo de los títulos que el video escribe arriba. Cuándo empieza y cuánto dura cada uno está en `CLIPS`, y el
  corte en `CROP_Y`. Cuando cambie el video del día (`tienda-video/` del repo de las apps escribe `video/dia_*`),
  revisar que esos segundos sigan mostrando su momento y volver a correrlo. En la página, el poster es una imagen que
  carga cuando se acerca, y el clip baja recién cuando la tarjeta está a la vista (`web/site.js`, `video[data-clip]`).
  Un momento que el video no muestra (Volviendo: no está en `CLIPS`) lleva su pantalla real quieta, la de `DAY` en
  `tools/como_funciona.py` (Garmin primero), sin clip inventado.
  Con «reducir movimiento» o ahorro de datos no se baja nunca: queda el poster, y la tarjeta se lee igual.
- **Contacto** (`contacto.html`): el mail `surfdawnapp@gmail.com` y el chat de Instagram (`ig.me/m/surfdawn.app`);
  Soporte sigue siendo el lugar para los errores (los issues de GitHub). Los enlaces al manual (PDF) abren en otra
  pestaña: el generador les pone `target="_blank"` solo (Soporte, a mano).
- Lo que todavía no está en las tiendas va con la píldora naranja «Muy pronto» (`.soon`, la palabra `soon`; «En Android,
  muy pronto», `soonD`, si falta solo ahí: `soon="D"` en Cómo funciona): se
  saca cuando sale la versión (en las páginas, en su fuente de `tools/site/pages/`; en Cómo funciona,
  `soon=True` en `tools/como_funciona.py`, o `SOON` en la imagen de un aparato), y se vuelve a correr el generador.
- Los videos van en `video/`: el lanzamiento (`lanzamiento_16x9_*` para pantallas anchas, `lanzamiento_9x16_*` en el teléfono) y un corto por plataforma (`corto_garmin|apple|android_*`), en es/en/pt, con su portada `.jpg`. Los arma `tienda-video/` del repo de las apps (`montaje.py`, y `montaje.py web` hace estas copias livianas); los másteres y las tomas de Runway quedan fuera de git, en `~/Desktop/SURFDAWN/SurfDawn-tienda/video/`. El lanzamiento y el día de surf están también en los datos estructurados de Inicio (`VideoObject` en el `ld` de `tools/site/pages/index.html`), cada página con el video que pasa en su idioma (el archivo `_{l}`, su nombre y su descripción, `inLanguage`): hasta el 10/12/2026 `en/` y `pt/` describían el español. Su `uploadDate` lleva hora y zona horaria (`2026-11-23T10:40:22-03:00`, la del commit que subió el video), porque Search Console da por no válida una fecha sola; un video nuevo ahí, igual.
- Los manuales en PDF siguen en [`surf-dawn-data/manual/`](https://github.com/scgm11/surf-dawn-data/tree/main/manual),
  donde se publican con cada versión de las apps; la web los enlaza ahí.
- Los datos que bajan las apps (picos, mareas, normales) siguen en
  [`scgm11/surf-dawn-data`](https://github.com/scgm11/surf-dawn-data) y en `scgm11.github.io/surf-dawn-data/`.
  **El dominio va solo en este repo**: puesto en surf-dawn-data o en un sitio `scgm11.github.io`, GitHub
  redirigiría también los datos de los relojes.
- Las páginas viejas de `scgm11.github.io/surf-dawn-data/` redirigen acá (con el idioma y la sección).
- `lastmod` en `sitemap.xml`: el generador la pone en las páginas que cambian; Soporte y Privacidad, a mano. Search Console tiene la propiedad de dominio `surfdawn.app` (registro TXT en GoDaddy) y Bing la verifica con `BingSiteAuth.xml`: no borrar ninguno de los dos.
- **Las imágenes y los clips llevan su versión** (`?v=` con el hash de su contenido; los de `{l}`, de sus tres idiomas juntos), como el CSS y el JS: el generador se la pone sola (`stamped` en `tools/site_gen.py`). Sin eso, un navegador seguía mostrando un rato la captura vieja de una pantalla después de cambiarla.
