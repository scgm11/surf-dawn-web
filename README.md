# surf-dawn-web

La web de **Surf Dawn** en [surfdawn.app](https://surfdawn.app/): la portada (`index.html`, en español,
inglés y portugués con `?lang=`), Funciones (`funciones.html`: todo lo que hace, función por función, con sus
plataformas), Fotógrafos, Soporte, Privacidad y la página de testers de Android. GitHub Pages la publica desde
`main`: un push es la web en un minuto.

- Las imágenes van en `web/`; las arma `tools/web_images.py` del repo de las apps
  (`python3 tools/web_images.py ../surf-dawn-web/web …`): las de Garmin, las fotos y las demás. Las del Apple Watch,
  el iPhone, Android y Wear OS salen, con los mismos dibujos, de las capturas del manual de la app (`docs/screens`,
  las de las versiones publicadas): `python3 tools/imgs_manual.py ../surf-dawn` (de este repo), después de que el
  manual rehaga sus capturas para una versión. Las de Garmin del 1/12/2026 son de antes de los colores nuevos: se
  rehacen cuando el manual tenga las suyas. La esfera Surf Dawn del Apple Watch (`aw-esfera-*`, «muy pronto» el
  1/12/2026) sale de una captura de su pantalla sola, con `--esfera <carpeta>` (`esfera-modular-es.png` y `-en.png`),
  hasta que el manual tenga la suya.
- **Funciones** (`funciones.html`, «Qué hace») no se edita a mano. Es un día de surf en siete momentos, pensado
  primero para el celular y para quien nunca abrió la app: en cada momento, sus pantallas explicadas (la imagen de
  cada aparato con puntos numerados y la explicación de cada número) y tarjetas chicas para lo que no tiene pantalla.
  Los textos, en los tres idiomas, las pantallas, dónde cae cada número sobre cada imagen (`devices`, en % del ancho
  y del alto) y las tarjetas están en `tools/funciones_data.py` (cada cosa con sus plataformas y `soon=True` si
  todavía no está en las tiendas); `python3 tools/funciones_gen.py` reescribe la página con
  `tools/funciones_tpl.html` (la cabecera, los estilos, el pie y el script). Al salir una versión, sacarle
  `soon=True` a lo que trae y volver a correrlo; algo nuevo de las apps va en su momento. Si cambia una imagen,
  revisar sus números. `tools/` no entra en los buscadores (`robots.txt`).
- Lo que todavía no está en las tiendas va con la píldora naranja «Muy pronto» (`.soon`, la palabra `soon`): se
  saca cuando sale la versión (en la portada, a mano; en Funciones, en `funciones_data.py`).
- Los videos van en `video/`: el lanzamiento (`lanzamiento_16x9_*` para pantallas anchas, `lanzamiento_9x16_*` en el teléfono) y un corto por plataforma (`corto_garmin|apple|android_*`), en es/en/pt, con su portada `.jpg`. Los arma `tienda-video/` del repo de las apps (`montaje.py`, y `montaje.py web` hace estas copias livianas); los másteres y las tomas de Runway quedan fuera de git, en `~/Desktop/SURFDAWN/SurfDawn-tienda/video/`.
- Los manuales en PDF siguen en [`surf-dawn-data/manual/`](https://github.com/scgm11/surf-dawn-data/tree/main/manual),
  donde se publican con cada versión de las apps; la web los enlaza ahí.
- Los datos que bajan las apps (picos, mareas, normales) siguen en
  [`scgm11/surf-dawn-data`](https://github.com/scgm11/surf-dawn-data) y en `scgm11.github.io/surf-dawn-data/`.
  **El dominio va solo en este repo**: puesto en surf-dawn-data o en un sitio `scgm11.github.io`, GitHub
  redirigiría también los datos de los relojes.
- Las páginas viejas de `scgm11.github.io/surf-dawn-data/` redirigen acá (con el idioma y la sección).
- Al cambiar la web, `lastmod` en `sitemap.xml`. Search Console tiene la propiedad de dominio `surfdawn.app` (registro TXT en GoDaddy) y Bing la verifica con `BingSiteAuth.xml`: no borrar ninguno de los dos.
