# Alma Burger

Antes de hacer nada, lee `ESTADO-PROYECTO.md`: explica cómo está montada la web, cómo se genera, el estilo, los últimos cambios y la lista de pendientes.

Lo más importante:

- Se edita solo `_src/` y luego se ejecuta `python _src/build.py`. Los HTML, `img/`, `fonts/`, `styles.css`, `app.js`, `sitemap.xml` de la raíz y la carpeta `negro/` (solo redirecciones) son generados.
- Todo texto nuevo en castellano necesita su traducción en `_src/i18n_eu.py`.
- Colores siempre con las variables `--ink`, `--cream`, `--card` y `--accent`, (un único tema: negro y crema).
- Responder al usuario en castellano. No hacer `git push` sin que lo pida.
