"""SEO de la web: datos estructurados (JSON-LD), sitemap.xml y robots.txt.
Lo usa build.py. Los datos de la carta y el horario se leen de app.js, para que haya una sola fuente."""
import json, re, datetime

NAME = 'ALMA Burger & Breakfast'
PHONE = '+34747486092'
ADDRESS = {'@type': 'PostalAddress', 'streetAddress': 'Kale Nagusia 42', 'postalCode': '20240',
           'addressLocality': 'Ordizia', 'addressRegion': 'Gipuzkoa', 'addressCountry': 'ES'}
GEO = {'@type': 'GeoCoordinates', 'latitude': 43.054023, 'longitude': -2.178607}
SAME_AS = ['https://www.instagram.com/almaburgers/', 'https://www.tiktok.com/@almaburgerss']
DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']

# Preguntas de la portada: se ven en la web y alimentan el FAQPage (castellano; el euskera está en i18n_eu.py)
FAQ_HOME = [
    ('¿Dónde comer una buena hamburguesa en Ordizia?',
     'En Alma Burger, en Kale Nagusia 42. Hacemos smash burgers de recetas propias, como La Reinita, La Cabrona o Doble Dosis, con carne jugosa y queso cheddar fundido. La carta completa está en esta web.'),
    ('¿Dónde desayunar en Ordizia?',
     'En Alma Burger servimos desayunos hasta las 12:00: de lunes a viernes desde las 8:00, y sábados y domingos desde las 9:00. Tostadas con toppings de verdad, pancakes, bowls, croissants, café de especialidad, matcha y zumos.'),
    ('¿Cuál es el horario de Alma Burger?',
     'El local abre de lunes a jueves de 8:00 a 23:00, el viernes de 8:00 a 24:00, el sábado de 9:00 a 24:00 y el domingo de 9:00 a 23:30. La cocina tiene sus propios tramos: de 8:00 (9:00 sábado y domingo) a 15:30 y de 19:30 al cierre de la noche. Los lunes y martes solo hay desayunos, de 8:00 a 12:00.'),
    ('¿Dónde está Alma Burger?',
     'En Kale Nagusia 42, 20240 Ordizia (Gipuzkoa), en pleno centro. Puedes llamarnos al 747 48 60 92 o escribirnos por WhatsApp.'),
    ('¿Se puede pedir para llevar o a domicilio?',
     'Sí. Puedes hacer tu pedido online para recogerlo en el local o para que te lo llevemos a casa por la noche. Los desayunos no tienen reparto.'),
    ('¿Tenéis opciones vegetarianas y menú infantil?',
     'Sí: la Gordi Deluxe tiene opción vegetariana, además de ensalada con burrata, tortilla de patata y varias tostadas. El menú infantil cuesta 9,00 € e incluye patatas y croquetas.'),
]

_JS = None


def _app_js(src):
    global _JS
    if _JS is None:
        _JS = (src / 'app.js').read_text(encoding='utf-8')
    return _JS


def local_hours(src):
    """Horario del local, tomado de `const LOCAL` de app.js: {día: (apertura, cierre)} en horas decimales."""
    m = re.search(r'const LOCAL = \{(.*?)\};', _app_js(src), re.S)
    return {int(d): (float(a), float(b)) for d, a, b in re.findall(r'(\d):\s*\[([\d.]+),\s*([\d.]+)\]', m.group(1))}


def _hm(h):
    h = h % 24
    return f'{int(h):02d}:{"30" if h % 1 else "00"}'


def menu_sections(src):
    """[(clave, título, [(grupo|None, nombre, descripción, precio, etiquetas)])] leído de `const MENU` de app.js."""
    js = _app_js(src)
    block = js[js.index('const MENU = {'):]
    block = block[:block.index('\n};')]
    tok = re.compile(r"^  (\w+): \{ label: '((?:[^'\\]|\\.)*)'|\{ g: '((?:[^'\\]|\\.)*)'"
                     r"|P\('((?:[^'\\]|\\.)*)',\s*'((?:[^'\\]|\\.)*)',\s*([0-9.]+)(?:,\s*\[([^\]]*)\])?", re.M)
    out, cur, grp = [], None, None
    un = lambda s: s.replace("\\'", "'")
    for m in tok.finditer(block):
        if m.group(1):
            cur = (m.group(1), un(m.group(2)), []); out.append(cur); grp = None
        elif m.group(3):
            grp = un(m.group(3))
        elif m.group(4) is not None and cur:
            tags = re.findall(r"'([^']+)'", m.group(7) or '')
            cur[2].append((grp, un(m.group(4)), un(m.group(5)), float(m.group(6)), tags))
    return out


def _price(p):
    return {'@type': 'Offer', 'price': f'{p:.2f}', 'priceCurrency': 'EUR'}


def _menu_node(url, name, sections, tr, lang):
    """Menu de schema.org: secciones (o grupos) con sus platos y precios."""
    parts = []
    for key, title, items in sections:
        groups = {}
        for g, n, d, p, tags in items:
            groups.setdefault(g, []).append((n, d, p, tags))
        for g, its in groups.items():
            mi = []
            for n, d, p, tags in its:
                node = {'@type': 'MenuItem', 'name': n, 'offers': _price(p)}
                if d:
                    node['description'] = tr(d)
                if 'veg' in tags:
                    node['suitableForDiet'] = 'https://schema.org/VegetarianDiet'
                mi.append(node)
            parts.append({'@type': 'MenuSection', 'name': tr(g or title), 'hasMenuItem': mi})
    return {'@type': 'Menu', '@id': url + '#menu', 'name': name, 'url': url, 'inLanguage': lang, 'hasMenuSection': parts}


def graph(src, site, page, lang, title, desc, urls, agora, tr, crumbs):
    """Todos los datos estructurados de una página como un único @graph.
    page: clave de la página ('index', 'carta'…); urls: dict de URL canónicas; crumbs: [(nombre, url)]."""
    home = site   # la entidad es una sola, en cualquier idioma
    rid = home + '#restaurant'
    spec = []
    for d, (a, b) in sorted(local_hours(src).items()):
        spec.append({'@type': 'OpeningHoursSpecification', 'dayOfWeek': DAYS[d], 'opens': _hm(a), 'closes': _hm(b) if b % 24 else '23:59'})
    rest = {
        '@type': ['Restaurant', 'CafeOrCoffeeShop'], '@id': rid, 'name': NAME, 'alternateName': 'Alma Burger',
        'url': home, 'description': tr('Hamburguesería y cafetería de desayunos en Ordizia (Gipuzkoa): smash burgers de recetas propias, tostadas, pancakes, bowls, café de especialidad, matcha y postres.'),
        'image': [site + 'img/share.jpg', site + 'img/local-terraza.jpg', site + 'img/local-interior.jpg', site + 'img/burger.jpg'],
        'logo': site + 'img/logo.png', 'telephone': PHONE, 'priceRange': '€€', 'currenciesAccepted': 'EUR',
        'servesCuisine': ['Hamburguesas', 'Smash burgers', 'Desayunos', 'Brunch', 'Café de especialidad', 'Postres'],
        'address': ADDRESS, 'geo': GEO, 'areaServed': ['Ordizia', 'Goierri', 'Gipuzkoa'], 'hasMap': 'https://www.google.com/maps/dir/?api=1&destination=43.054023,-2.178607',
        'openingHoursSpecification': spec, 'hasMenu': [urls['carta'], urls['desayunos']], 'sameAs': SAME_AS,
    }
    if agora and agora.startswith('http'):
        rest['potentialAction'] = {'@type': 'OrderAction', 'target': {'@type': 'EntryPoint', 'urlTemplate': agora, 'actionPlatform': ['http://schema.org/DesktopWebPlatform', 'http://schema.org/MobileWebPlatform']},
                                   'deliveryMethod': ['http://purl.org/goodrelations/v1#DeliveryModePickUp', 'http://purl.org/goodrelations/v1#DeliveryModeOwnFleet']}
    nodes = [rest,
             {'@type': 'WebSite', '@id': home + '#website', 'url': home, 'name': NAME, 'inLanguage': lang, 'publisher': {'@id': rid}}]
    url = urls[page] if page in urls else None
    if url:
        wp = {'@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': title, 'description': desc, 'inLanguage': lang,
              'isPartOf': {'@id': home + '#website'}, 'about': {'@id': rid}}
        if page != 'index':
            wp['breadcrumb'] = {'@id': url + '#breadcrumb'}
            nodes.append({'@type': 'BreadcrumbList', '@id': url + '#breadcrumb',
                          'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(crumbs)]})
        nodes.insert(2, wp)
    secs = menu_sections(src)
    if page == 'carta':
        nodes.append(_menu_node(url, tr('Carta de hamburguesas y platos'), [s for s in secs if s[0] != 'desayunos'], tr, lang))
    elif page == 'desayunos':
        nodes.append(_menu_node(url, tr('Carta de desayunos y bebidas'), [s for s in secs if s[0] == 'desayunos'], tr, lang))
    elif page == 'index':
        nodes.append({'@type': 'FAQPage', '@id': url + '#faq', 'inLanguage': lang,
                      'mainEntity': [{'@type': 'Question', 'name': tr(q), 'acceptedAnswer': {'@type': 'Answer', 'text': tr(a)}} for q, a in FAQ_HOME]})
    data = {'@context': 'https://schema.org', '@graph': nodes}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>'


def sitemap(site, entries):
    """entries: [(url, {idioma: url} | None)]. Solo las URL canónicas (las redirecciones de negro/ quedan fuera)."""
    today = datetime.date.today().isoformat()
    rows = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for url, alts in entries:
        r = [f'  <url><loc>{url}</loc><lastmod>{today}</lastmod>']
        for lg, u in (alts or {}).items():
            r.append(f'<xhtml:link rel="alternate" hreflang="{lg}" href="{u}"/>')
        if alts:
            r.append(f'<xhtml:link rel="alternate" hreflang="x-default" href="{alts["es"]}"/>')
        r.append('</url>')
        rows.append(''.join(r))
    rows.append('</urlset>')
    return '\n'.join(rows) + '\n'


def robots(site):
    return ('User-agent: *\nAllow: /\n'
            '# páginas de trabajo o antiguas que no deben salir en Google\n'
            'Disallow: /_src/\nDisallow: /_video/\nDisallow: /_revisar_ilustraciones/\n\n'
            f'Sitemap: {site}sitemap.xml\n')
