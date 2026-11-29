# Alma Burger · SEO y Google Search Console

Lo que ya hace el build (`_src/seo.py` + `build.py`) y lo que hay que hacer fuera del código.

## Qué lleva la web (automático al ejecutar `python _src/build.py`)

- **Títulos y descripciones** con las búsquedas que importan: «hamburguesas y desayunos en Ordizia», «carta de hamburguesas», «desayunos y brunch», «horario / cómo llegar». En `TITLES` de `build.py` (euskera en `i18n_eu.py`).
- **Una sola dirección por página**: la web vive en la raíz (`almaburgers.com/carta.html`). Los enlaces antiguos `/negro/…` redirigen a ella y apuntan con `canonical`. Todas las páginas llevan `canonical`, `hreflang` es/eu/x-default, `robots` y Open Graph.
- **Datos estructurados (JSON-LD)** en cada página: `Restaurant` + `CafeOrCoffeeShop` (dirección, coordenadas, horario, teléfono, redes, enlace de pedidos), `WebSite`, `WebPage` y migas de pan. La carta y los desayunos llevan además un `Menu` con todos los platos y precios (se leen de `app.js`, así que siempre coinciden con la carta). La portada lleva `FAQPage`.
- **Carta y horarios escritos en el HTML** (`_src/prerender.py`), no solo pintados por JavaScript: la hamburguesa, los desayunos, los destacados y los horarios los ven también los buscadores que no ejecutan JS. Visualmente es idéntico (comprobado comparando antes y después). Las demás secciones de la carta van en un bloque `<noscript>`.
- **Texto visible en la portada** («¿Buscas dónde comer en Ordizia?» + 6 preguntas frecuentes), con un único `h1` por página.
- **`sitemap.xml`** (solo URL canónicas, con sus versiones en euskera) y **`robots.txt`** con la dirección del sitemap.

## Pasos en Google Search Console (los hace una persona con la cuenta)

1. Entrar en <https://search.google.com/search-console> y **Añadir propiedad → Dominio** `almaburgers.com`. Verificar con el registro TXT de DNS que te da Google (es lo más robusto: cubre http/https y www).
   - Alternativa sin tocar DNS: propiedad «Prefijo de URL» `https://almaburgers.com/` con el método **Etiqueta HTML**. Pega el valor de `content` en `_src/config.json` → `google_site_verification`, ejecuta `python _src/build.py`, publica y pulsa «Verificar».
2. **Sitemaps → Añadir** `sitemap.xml` → Enviar.
3. **Inspección de URLs**: pega `https://almaburgers.com/`, `…/carta.html`, `…/desayunos.html` y `…/visitanos.html` y pulsa **Solicitar indexación**.
4. Opcional: lo mismo en Bing Webmaster Tools (importa la propiedad desde Search Console) y `bing_site_verification` en `config.json`.
5. A las 1–2 semanas, revisar **Páginas** (indexadas) y **Mejoras** (menú, preguntas frecuentes) por si hay avisos.

## Lo que más mueve «dónde comer hamburguesa cerca de mí» (fuera de la web)

El SEO de la web ayuda, pero para búsquedas locales lo decisivo es la **ficha de Google Business Profile** (Google Maps):

- Reclamar/verificar la ficha de ALMA Burger & Breakfast, con la **misma dirección y teléfono** que la web (Kale Nagusia 42, 747 48 60 92).
- Categoría principal **Hamburguesería**; secundarias **Cafetería** y **Restaurante de desayunos**. Horario igual que el de la web.
- Enlace web: `https://almaburgers.com/`; enlace de pedidos y de carta; fotos reales (las de la galería) y publicaciones periódicas.
- **Reseñas**: pedirlas en el local (cartel con QR) y contestarlas todas. Es lo que más pesa en el «top 3» de Maps.
- Mantener nombre, dirección y teléfono idénticos en Instagram, TikTok, TripAdvisor y directorios.
