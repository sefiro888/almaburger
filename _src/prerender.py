"""Carta, destacados y horarios ya escritos en el HTML (para buscadores y lectores que no ejecutan JavaScript).

IMPORTANTE: reproduce exactamente lo que pinta app.js (función `card`, `render`, horarios…). Si se cambia allí el
aspecto de las tarjetas, hay que cambiarlo aquí también. app.js no vuelve a pintar lo que ya viene escrito
(atributo data-pre="1"), así que no hay parpadeo ni se repite la animación de entrada."""
import re
import seo

TAG_LABEL = {'pollo': 'Pollo', 'picante': 'Picante', 'dulce': 'Dulce', 'veg': 'Vegetariano', 'trufa': 'Trufa',
             'nuevo': 'Nuevo', 'mes': 'Burger del mes', 'clásica': 'Clásica'}
FILTERS_ALL = ['pollo', 'picante', 'dulce', 'veg', 'trufa']
FILTERS_DES = ['dulce', 'veg']
HOME_FEATURED = ['La Reinita', 'La Puerquita', 'Doble Dosis', 'La Dori', 'La Triplona', 'Gordi Deluxe', 'Patatas trufadas']
HOME_FEATURED_B = ['Salmón y mascarpone', 'Pancakes de Ferrero', 'Pancakes de Nutella', 'Matcha goloso']
DAYS = ['Domingo', 'Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado']
ORDER = [1, 2, 3, 4, 5, 6, 0]


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def eur(p, T):
    return T('Consultar') if p is None else f'{p:.2f}'.replace('.', ',') + '€'


class Carta:
    def __init__(self, src, T):
        self.T = T
        self.sections = seo.menu_full(src)
        self.items = []          # todos los platos, en el orden de app.js
        self.count = {}
        for c in self.sections:
            for g in c['groups']:
                for it in g['items']:
                    it['cat'] = c['key']
                    it['id'] = c['key'] + '|' + it['n']
                    self.items.append(it)
                    self.count[c['key']] = self.count.get(c['key'], 0) + 1
        self.by = {c['key']: c for c in self.sections}
        self.src = src

    def card(self, i, idx):
        T = self.T
        flag = [t for t in i['t'] if t in ('mes', 'nuevo', 'picante', 'veg', 'trufa')][:2]
        flags = ''
        if flag:
            flags = '<div class="flags">' + ''.join(
                f'<span class="flag {"flag--hot" if t in ("mes", "nuevo") else ""}">{T(TAG_LABEL[t])}</span>' for t in flag) + '</div>'
        btn = f'<button class="add" data-add="{esc(i["id"])}" aria-label="Añadir {esc(i["n"])} al pedido">+<span class="add__n"></span></button>'
        delay = f'style="animation-delay:{min(idx, 10) * 35}ms"'
        dn, d = T(i['n']), T(i['d'])
        see = f'{T("Ver")} {esc(dn)}'
        desc = f'<p>{esc(d)}</p>' if d else ''
        if i['i']:
            return (f'<article class="item" data-open="{esc(i["id"])}" tabindex="0" aria-label="{see}" {delay}>\n'
                    f'    <div class="item__img"><img src="img/dishes/s/{i["i"]}.webp" alt="{esc(dn)}" loading="lazy" width="640" height="640">{flags}<span class="pill">{eur(i["p"], T)}</span>{btn}</div>\n'
                    f'    <div class="item__body"><h3>{esc(dn)}</h3>{desc}</div></article>')
        return (f'<article class="item item--row" data-open="{esc(i["id"])}" tabindex="0" aria-label="{see}" {delay}>\n'
                f'    <div class="item__body"><h3>{esc(dn)}</h3>{desc}{flags}</div><span class="price">{eur(i["p"], T)}</span>{btn}</article>')

    def tabs(self, mode):
        T = self.T
        if mode == 'desayunos':
            groups = self.by['desayunos']['groups']
            lst = [('todo', T('Todo'))] + [(f'g{k}', T(g['g'])) for k, g in enumerate(groups)]
            sel = 'todo'
        else:
            lst = [(c['key'], T(c['label'])) for c in self.sections if c['key'] != 'desayunos']
            sel = 'hamburguesas'
        return ''.join(
            f'<button class="tab" role="tab" data-tab="{k}" aria-selected="{"true" if k == sel else "false"}">{esc(l)}'
            + (f'<small>{self.count[k]}</small>' if self.count.get(k) else '') + '</button>' for k, l in lst)

    def chips(self, mode):
        T = self.T
        return ''.join(f'<button class="chip" data-f="{f}" aria-pressed="false">{T(TAG_LABEL[f])}</button>'
                       for f in (FILTERS_DES if mode == 'desayunos' else FILTERS_ALL))

    def menu(self, mode):
        T = self.T
        html = ''
        if mode == 'desayunos':
            n = 0
            for g in self.by['desayunos']['groups']:
                its = sorted(g['items'], key=lambda x: 0 if x['i'] else 1)
                if not its:
                    continue
                html += f'<h3 class="menu__group">{esc(T(g["g"]))}</h3>'
                for it in its:
                    html += self.card(it, n)
                    n += 1
                if g['note']:
                    html += f'<div class="menu__note">{esc(T(g["note"]))}</div>'
        else:
            c = self.by['hamburguesas']
            if c['note']:
                html += f'<div class="menu__note">{esc(T(c["note"]))}</div>'
            html += ''.join(self.card(it, k) for k, it in enumerate(c['groups'][0]['items']))
        return html

    def rail(self, names, cat=None):
        out = []
        for k, n in enumerate(names):
            it = next((i for i in self.items if i['n'] == n and (cat is None or i['cat'] == cat)), None)
            out.append(self.card(it, k) if it else '')
        return ''.join(out)

    def noscript(self):
        """Las demás secciones de la carta, para quien no ejecuta JavaScript (con JavaScript no se muestra)."""
        T = self.T
        h = ['<noscript>']
        for c in self.sections:
            if c['key'] in ('desayunos', 'hamburguesas'):
                continue
            h.append(f'<h2>{esc(T(c["label"]))}</h2>')
            if c['note']:
                h.append(f'<p>{esc(T(c["note"]))}</p>')
            h.append('<ul>')
            for it in c['groups'][0]['items']:
                d = T(it['d'])
                h.append(f'<li><b>{esc(T(it["n"]))}</b> — {eur(it["p"], T)}' + (f'. {esc(d)}' if d else '') + '</li>')
            h.append('</ul>')
        h.append('</noscript>')
        return '\n'.join(h)

    def hash_guard(self):
        """Quien llega con un enlace a otra sección (carta.html#postres) no ve un instante la de hamburguesas."""
        keys = '|'.join(c['key'] for c in self.sections if c['key'] not in ('desayunos', 'hamburguesas'))
        return ('<script>(function(){var h=decodeURIComponent(location.hash.slice(1));if(/^(' + keys + ')$/.test(h)){'
                '["menu","tabs","chips"].forEach(function(i){var e=document.getElementById(i);if(e){e.innerHTML="";e.removeAttribute("data-pre")}})}})()</script>')


def _fmt(h):
    return f'{int(h) % 24:02d}:{"30" if h % 1 else "00"}'


def hours(src, T):
    loc, kit = seo.local_hours(src), seo.kitchen_hours(src)
    h = ''.join(f'<li class=""><span>{T(DAYS[d])}</span><span>{_fmt(loc[d][0])} – {_fmt(loc[d][1])}</span></li>' for d in ORDER)
    k = ''.join(f'<li class=""><span>{T(DAYS[d])}' + (f' <small>{T("(solo desayunos)")}</small>' if d in (1, 2) else '')
                + f'</span><span>{" · ".join(_fmt(a) + " – " + _fmt(b) for a, b in kit[d])}</span></li>' for d in ORDER)
    return h, k


def fill(html, src, T, carta):
    """Sustituye los marcadores __PRE…__ de las páginas por el HTML ya escrito."""
    def put(key, value):
        nonlocal html
        html = html.replace(key, value)
    if '__PRE' not in html:
        return html
    put('__PRETABS_ALL__', carta.tabs('all')); put('__PRECHIPS_ALL__', carta.chips('all')); put('__PREMENU_ALL__', carta.menu('all'))
    put('__PRETABS_DES__', carta.tabs('desayunos')); put('__PRECHIPS_DES__', carta.chips('desayunos')); put('__PREMENU_DES__', carta.menu('desayunos'))
    put('__PRENOSCRIPT__', carta.noscript()); put('__PREGUARD__', carta.hash_guard())
    put('__PREFEAT__', carta.rail(HOME_FEATURED)); put('__PREFEATB__', carta.rail(HOME_FEATURED_B, 'desayunos'))
    h, k = hours(src, T)
    put('__PREHOURS__', h); put('__PREKITCHEN__', k)
    return html
