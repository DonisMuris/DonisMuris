"""Gera as imagens do perfil (céu estrelado animado) e a seção de portfólio do README.

Uso: python scripts/gerar.py

Para adicionar um trabalho, inclua um item em projetos.json e rode o script.
As ferramentas ficam em ferramentas.json.
"""

import json
import math
import random
import re
import textwrap
import unicodedata
from pathlib import Path
from xml.sax.saxutils import escape

RAIZ = Path(__file__).resolve().parent.parent
ASSETS = RAIZ / "assets"
README = RAIZ / "README.md"

NOME = "Danilo Murilo da Silva"
SUBTITULO = "DADOS  ·  VISÃO COMPUTACIONAL  ·  DEV  ·  IA"

# Paleta: noite profunda, nebulosa violeta/ciano e estrelas douradas.
NOITE = "#070b1f"
INDIGO = "#141a45"
BORDA = "#2b3274"
VIOLETA = "#7c6cff"
CIANO = "#38bdf8"
OURO = "#ffd27a"
TEXTO = "#eef1ff"
SUAVE = "#a9b1d6"
LILAS = "#c7d2fe"

FONTE = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"

CSS_BASE = """
.st{animation:pisca 4s ease-in-out infinite}
@keyframes pisca{0%,100%{opacity:1}50%{opacity:.2}}
.pulsa{animation:pulsa 3.2s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
@keyframes pulsa{0%,100%{opacity:.55;transform:scale(1)}50%{opacity:1;transform:scale(1.35)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def f(n):
    return f"{n:.1f}".rstrip("0").rstrip(".")


def svg(w, h, corpo, css="", titulo=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{escape(titulo)}">\n'
        f"<title>{escape(titulo)}</title>\n"
        f"<style>{CSS_BASE}{css}</style>\n{corpo}\n</svg>\n"
    )


def halo_def(id_="halo"):
    return (
        f'<radialGradient id="{id_}"><stop offset="0" stop-color="{OURO}" stop-opacity=".9"/>'
        f'<stop offset=".35" stop-color="{OURO}" stop-opacity=".25"/>'
        f'<stop offset="1" stop-color="{OURO}" stop-opacity="0"/></radialGradient>'
    )


def estrelas(rng, n, x0, y0, x1, y1, apagar=None, rmax=1.7):
    """Campo de estrelas; `apagar` é um retângulo onde elas ficam menores e discretas (atrás de texto)."""
    partes = []
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        r = 0.35 + (rmax - 0.35) * rng.random() ** 3
        op = 0.3 + 0.7 * rng.random()
        if apagar and apagar[0] < x < apagar[2] and apagar[1] < y < apagar[3]:
            r, op = min(r, 0.7), op * 0.4
        cor = rng.choice([TEXTO] * 6 + [LILAS, LILAS, OURO])
        anim = ""
        if rng.random() < 0.65:
            anim = (
                f' class="st" style="animation-duration:{rng.uniform(2.5, 6.5):.2f}s;'
                f'animation-delay:-{rng.uniform(0, 6):.2f}s"'
            )
        partes.append(
            f'<circle cx="{f(x)}" cy="{f(y)}" r="{r:.2f}" fill="{cor}" fill-opacity="{op:.2f}"{anim}/>'
        )
    return "\n".join(partes)


def faisca(cx, cy, r, cor=OURO, classe="pulsa", extra=""):
    """Estrela de quatro pontas."""
    k = r * 0.22
    d = (
        f"M{f(cx)} {f(cy - r)} Q{f(cx + k)} {f(cy - k)} {f(cx + r)} {f(cy)} "
        f"Q{f(cx + k)} {f(cy + k)} {f(cx)} {f(cy + r)} Q{f(cx - k)} {f(cy + k)} {f(cx - r)} {f(cy)} "
        f"Q{f(cx - k)} {f(cy - k)} {f(cx)} {f(cy - r)}Z"
    )
    return f'<path d="{d}" fill="{cor}" class="{classe}"{extra}/>'


def constelacao(rng, n, x0, y0, x1, y1, dist_min=60, atraso=0.6):
    """Pontos ligados pela árvore geradora mínima, desenhada traço a traço."""
    pts = []
    while len(pts) < n:
        p = (rng.uniform(x0, x1), rng.uniform(y0, y1))
        if all(math.dist(p, q) >= dist_min for q in pts):
            pts.append(p)
    dentro, arestas = {0}, []
    while len(dentro) < n:
        i, j = min(
            ((i, j) for i in dentro for j in range(n) if j not in dentro),
            key=lambda e: math.dist(pts[e[0]], pts[e[1]]),
        )
        arestas.append((i, j))
        dentro.add(j)
    linhas = []
    for k, (i, j) in enumerate(arestas):
        (ax, ay), (bx, by) = pts[i], pts[j]
        comp = math.dist(pts[i], pts[j])
        linhas.append(
            f'<line x1="{f(ax)}" y1="{f(ay)}" x2="{f(bx)}" y2="{f(by)}" class="traco" '
            f'stroke-dasharray="{f(comp)}" style="--c:{f(comp)};animation-delay:{atraso + k * 0.35:.2f}s"/>'
        )
    nos = []
    for k, (x, y) in enumerate(pts):
        r = rng.uniform(1.8, 3.0)
        nos.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r * 4.5)}" fill="url(#halo)" opacity=".55"/>')
        nos.append(
            f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{OURO}" class="pulsa" '
            f'style="animation-delay:-{rng.uniform(0, 3):.2f}s"/>'
        )
    css = (
        f".traco{{stroke:{LILAS};stroke-opacity:.5;stroke-width:1.1;stroke-linecap:round;"
        "stroke-dashoffset:0;animation:desenha 1.4s ease-out backwards}"
        "@keyframes desenha{from{stroke-dashoffset:var(--c)}}"
    )
    return "\n".join(linhas + nos), css


def estrela_cadente(x, y, dx, dy, dur=11, atraso=2):
    ang = math.degrees(math.atan2(dy, dx))
    css = (
        f".cadente{{animation:cai {dur}s linear infinite;animation-delay:{atraso}s;opacity:0}}"
        f"@keyframes cai{{0%{{opacity:0;transform:translate(0,0)}}2%{{opacity:1}}"
        f"7%{{opacity:0;transform:translate({f(dx)}px,{f(dy)}px)}}100%{{opacity:0;transform:translate({f(dx)}px,{f(dy)}px)}}}}"
    )
    corpo = (
        '<linearGradient id="rastro"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#fff"/></linearGradient>'
        f'<g class="cadente"><g transform="translate({f(x)} {f(y)}) rotate({f(ang)})">'
        '<rect x="-130" y="-.8" width="130" height="1.6" rx=".8" fill="url(#rastro)"/>'
        '<circle r="1.8" fill="#fff"/></g></g>'
    )
    return corpo, css


def nebulosa(id_, manchas, desfoque=45):
    defs = f'<filter id="{id_}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{desfoque}"/></filter>'
    corpo = "".join(
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{cor}" opacity="{op}" filter="url(#{id_})"/>'
        for cx, cy, rx, ry, cor, op in manchas
    )
    return defs, f'<g class="deriva">{corpo}</g>'


CSS_DERIVA = (
    ".deriva{animation:deriva 24s ease-in-out infinite alternate}"
    "@keyframes deriva{to{transform:translate(-40px,12px)}}"
)


def cabecalho():
    w, h = 1200, 320
    rng = random.Random(7)
    neb_defs, neb = nebulosa(
        "neb",
        [
            (930, 90, 320, 120, VIOLETA, 0.38),
            (1080, 270, 220, 90, CIANO, 0.2),
            (180, 330, 300, 90, VIOLETA, 0.16),
        ],
    )
    campo = estrelas(rng, 170, 0, 0, w, h, apagar=(40, 90, 720, 240))
    const, css_const = constelacao(rng, 9, 780, 55, 1140, 265, dist_min=70)
    cadente, css_cad = estrela_cadente(420, 30, 360, 150)
    corpo = f"""<defs>
<radialGradient id="ceu" cx=".3" cy="0" r="1.2"><stop offset="0" stop-color="#1b2156"/><stop offset=".55" stop-color="#0c1030"/><stop offset="1" stop-color="{NOITE}"/></radialGradient>
<linearGradient id="fio" x1="0" x2="1"><stop offset="0" stop-color="{OURO}"/><stop offset=".5" stop-color="{VIOLETA}"/><stop offset="1" stop-color="{VIOLETA}" stop-opacity="0"/></linearGradient>
{halo_def()}{neb_defs}
<clipPath id="moldura"><rect width="{w}" height="{h}" rx="20"/></clipPath>
</defs>
<g clip-path="url(#moldura)">
<rect width="{w}" height="{h}" fill="url(#ceu)"/>
{neb}
{campo}
{const}
{cadente}
<g class="entra">
<text x="70" y="158" font-family="{FONTE}" font-size="54" font-weight="700" fill="{TEXTO}" letter-spacing="-.5">{escape(NOME)}</text>
<rect x="72" y="182" width="330" height="2" rx="1" fill="url(#fio)"/>
<text x="72" y="218" font-family="{FONTE}" font-size="17" font-weight="600" fill="{OURO}" letter-spacing="3">{escape(SUBTITULO)}</text>
</g>
{faisca(52, 120, 9)}
</g>"""
    css = (
        css_const
        + css_cad
        + CSS_DERIVA
        + ".entra{animation:entra 1.2s ease-out backwards}"
        "@keyframes entra{from{opacity:0;transform:translateY(10px)}}"
    )
    return svg(w, h, corpo, css, f"{NOME} — Dados · Visão Computacional · Dev · IA")


def secao(titulo, semente, claro=False):
    w, h = 1200, 70
    rng = random.Random(semente)
    largura_txt = len(titulo) * 17.5 + 40
    esq, dir_ = w / 2 - largura_txt / 2, w / 2 + largura_txt / 2
    corpo = f"""<defs>
<linearGradient id="le" x1="0" x2="1"><stop offset="0" stop-color="{VIOLETA}" stop-opacity="0"/><stop offset="1" stop-color="{VIOLETA}"/></linearGradient>
<linearGradient id="ld" x1="0" x2="1"><stop offset="0" stop-color="{VIOLETA}"/><stop offset="1" stop-color="{VIOLETA}" stop-opacity="0"/></linearGradient>
</defs>
{estrelas(rng, 26, 120, 8, 1080, 62, apagar=(esq - 30, 0, dir_ + 30, 70), rmax=1.3)}
<rect x="140" y="34.5" width="{f(esq - 40 - 140)}" height="1" fill="url(#le)"/>
<rect x="{f(dir_ + 40)}" y="34.5" width="{f(1060 - dir_ - 40)}" height="1" fill="url(#ld)"/>
{faisca(esq - 22, 35, 7)}
{faisca(dir_ + 22, 35, 7, extra=' style="animation-delay:-1.6s"')}
<text x="600" y="42" text-anchor="middle" font-family="{FONTE}" font-size="21" font-weight="700" fill="{INDIGO if claro else TEXTO}" letter-spacing="5">{escape(titulo.upper())}</text>"""
    return svg(w, h, corpo, titulo=titulo)


def rodape():
    w, h = 1200, 110
    rng = random.Random(21)
    neb_defs, neb = nebulosa("nebr", [(600, 140, 520, 70, VIOLETA, 0.3), (950, 130, 200, 50, CIANO, 0.15)], 35)
    cadente, css_cad = estrela_cadente(820, 12, -300, 80, dur=13, atraso=5)
    corpo = f"""<defs>
<linearGradient id="fundo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NOITE}" stop-opacity="0"/><stop offset=".55" stop-color="#0c1030"/><stop offset="1" stop-color="{NOITE}"/></linearGradient>
<clipPath id="moldura"><rect width="{w}" height="{h}" rx="20"/></clipPath>
{neb_defs}
</defs>
<g clip-path="url(#moldura)">
<rect width="{w}" height="{h}" fill="url(#fundo)"/>
{neb}
{estrelas(rng, 90, 0, 20, w, h)}
{cadente}
{faisca(600, 70, 8)}
</g>"""
    return svg(w, h, corpo, css_cad + CSS_DERIVA, "Céu estrelado")


def chip_largura(t):
    return len(t) * 7.6 + 22


def cartao(p, semente):
    w, h = 480, 270
    rng = random.Random(semente)
    publicado = p.get("status") == "publicado"
    cor_status = CIANO if publicado else OURO
    status = escape(p.get("status", "").upper())
    larg_status = len(p.get("status", "")) * 8.6 + 34

    desc = textwrap.wrap(p.get("descricao", ""), 56)[:3]
    y = 124
    linhas_desc = []
    for linha in desc:
        linhas_desc.append(
            f'<text x="28" y="{y}" font-family="{FONTE}" font-size="15" fill="{SUAVE}">{escape(linha)}</text>'
        )
        y += 21

    resultado = ""
    if p.get("resultado"):
        y += 8
        resultado = (
            faisca(35, y - 5, 6, classe="pulsa")
            + f'<text x="48" y="{y}" font-family="{FONTE}" font-size="14" font-weight="600" fill="{OURO}">'
            f"{escape(p['resultado'])}</text>"
        )

    stack = p.get("stack", [])

    def com_resto(n):
        return stack[:n] + ([f"+{len(stack) - n}"] if n < len(stack) else [])

    n = len(stack)
    while n and sum(chip_largura(t) + 8 for t in com_resto(n)) - 8 > w - 56:
        n -= 1
    chips, x = [], 28.0
    for item in com_resto(n):
        cw = chip_largura(item)
        chips.append(
            f'<rect x="{f(x)}" y="222" width="{f(cw)}" height="26" rx="13" fill="{VIOLETA}" fill-opacity=".14" stroke="{VIOLETA}" stroke-opacity=".45"/>'
            f'<text x="{f(x + cw / 2)}" y="239.5" text-anchor="middle" font-family="{FONTE}" font-size="12.5" font-weight="600" fill="{LILAS}">{escape(item)}</text>'
        )
        x += cw + 8

    seta = ""
    if p.get("url"):
        seta = (
            f'<g stroke="{SUAVE}" stroke-width="1.8" stroke-linecap="round" fill="none" class="seta">'
            f'<path d="M438 46 L452 32"/><path d="M442 32 H452 V42"/></g>'
        )

    corpo = f"""<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{INDIGO}"/><stop offset="1" stop-color="#0a0e27"/></linearGradient>
<linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{VIOLETA}" stop-opacity=".8"/><stop offset=".5" stop-color="{BORDA}" stop-opacity=".6"/><stop offset="1" stop-color="{CIANO}" stop-opacity=".55"/></linearGradient>
<radialGradient id="brilho" cx="1" cy="0" r="1"><stop offset="0" stop-color="{VIOLETA}" stop-opacity=".28"/><stop offset="1" stop-color="{VIOLETA}" stop-opacity="0"/></radialGradient>
<clipPath id="c"><rect width="{w}" height="{h}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#c)">
<rect width="{w}" height="{h}" fill="url(#bg)"/>
<rect width="{w}" height="{h}" fill="url(#brilho)"/>
{estrelas(rng, 34, 0, 0, w, h, apagar=(20, 60, 460, 250), rmax=1.4)}
</g>
<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="17.5" fill="none" stroke="url(#bd)" stroke-width="1.5"/>
<rect x="28" y="24" width="{larg_status}" height="24" rx="12" fill="{cor_status}" fill-opacity=".1" stroke="{cor_status}" stroke-opacity=".5"/>
<circle cx="42" cy="36" r="3.5" fill="{cor_status}" class="pulsa"/>
<text x="53" y="40.5" font-family="{FONTE}" font-size="11.5" font-weight="700" fill="{cor_status}" letter-spacing="1.2">{status}</text>
{seta}
<text x="28" y="94" font-family="{FONTE}" font-size="25" font-weight="700" fill="{TEXTO}">{escape(p['nome'])}</text>
{chr(10).join(linhas_desc)}
{resultado}
{chr(10).join(chips)}"""
    css = ".seta{animation:seta 2.4s ease-in-out infinite}@keyframes seta{50%{transform:translate(3px,-3px)}}"
    return svg(w, h, corpo, css, p["nome"])


def fundo_cartao(w, h, rng, apagar):
    """Fundo, brilho, estrelas e borda comuns a todos os cartões."""
    defs = f"""<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{INDIGO}"/><stop offset="1" stop-color="#0a0e27"/></linearGradient>
<linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{VIOLETA}" stop-opacity=".8"/><stop offset=".5" stop-color="{BORDA}" stop-opacity=".6"/><stop offset="1" stop-color="{CIANO}" stop-opacity=".55"/></linearGradient>
<radialGradient id="brilho" cx="1" cy="0" r="1"><stop offset="0" stop-color="{VIOLETA}" stop-opacity=".28"/><stop offset="1" stop-color="{VIOLETA}" stop-opacity="0"/></radialGradient>
<clipPath id="c"><rect width="{w}" height="{h}" rx="18"/></clipPath>
</defs>"""
    return f"""{defs}
<g clip-path="url(#c)">
<rect width="{w}" height="{h}" fill="url(#bg)"/>
<rect width="{w}" height="{h}" fill="url(#brilho)"/>
{estrelas(rng, max(12, w * h // 3800), 0, 0, w, h, apagar=apagar, rmax=1.4)}
</g>
<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="17.5" fill="none" stroke="url(#bd)" stroke-width="1.5"/>"""


def linhas_de_chips(itens, largura):
    linhas, atual, usado = [], [], 0.0
    for item in itens:
        cw = chip_largura(item)
        if atual and usado + cw > largura:
            linhas.append(atual)
            atual, usado = [], 0.0
        atual.append(item)
        usado += cw + 8
    if atual:
        linhas.append(atual)
    return linhas


def cartao_area(area, itens, h):
    w = 480
    rng = random.Random(sum(map(ord, area)))
    chips, y = [], 82
    for linha in linhas_de_chips(itens, w - 56):
        x = 28.0
        for item in linha:
            cw = chip_largura(item)
            chips.append(
                f'<rect x="{f(x)}" y="{y}" width="{f(cw)}" height="26" rx="13" fill="{VIOLETA}" fill-opacity=".14" stroke="{VIOLETA}" stroke-opacity=".45"/>'
                f'<text x="{f(x + cw / 2)}" y="{y + 17.5}" text-anchor="middle" font-family="{FONTE}" font-size="12.5" font-weight="600" fill="{LILAS}">{escape(item)}</text>'
            )
            x += cw + 8
        y += 36
    corpo = f"""{fundo_cartao(w, h, rng, apagar=(20, 20, 460, h - 14))}
{faisca(36, 44, 7)}
<text x="52" y="51" font-family="{FONTE}" font-size="20" font-weight="700" fill="{TEXTO}">{escape(area)}</text>
{chr(10).join(chips)}"""
    return svg(w, h, corpo, titulo=f"{area}: {', '.join(itens)}")


def altura_areas(areas):
    linhas = max(len(linhas_de_chips(a["itens"], 480 - 56)) for a in areas)
    return 82 + linhas * 36 + 14


LINKS = [
    ("linkedin", "LinkedIn", "https://linkedin.com/in/danilomsilva"),
    ("email", "E-mail", "mailto:silvadanilomurilo@gmail.com"),
    ("linktree", "Linktree", "https://linktr.ee/DaniloMSilva"),
]


def botao_link(rotulo):
    w, h = int(len(rotulo) * 8.4 + 54), 40
    corpo = f"""<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{INDIGO}"/><stop offset="1" stop-color="#0a0e27"/></linearGradient>
<linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{VIOLETA}" stop-opacity=".8"/><stop offset="1" stop-color="{CIANO}" stop-opacity=".55"/></linearGradient>
</defs>
<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="19.25" fill="url(#bg)" stroke="url(#bd)" stroke-width="1.5"/>
{faisca(22, 20, 6)}
<text x="36" y="25" font-family="{FONTE}" font-size="14" font-weight="600" fill="{TEXTO}" letter-spacing=".5">{escape(rotulo)}</text>"""
    return svg(w, h, corpo, titulo=rotulo)


def ferramentas_md(areas):
    linhas = ['<p align="center">']
    for a in areas:
        alt = escape(f"{a['area']}: {', '.join(a['itens'])}", {'"': "&quot;"})
        linhas.append(f'  <img src="assets/ferramentas/{slug(a["area"])}.svg" width="49%" alt="{alt}"/>')
    linhas.append("</p>")
    return "\n".join(linhas)


def links_md():
    itens = [
        f'  <a href="{url}"><img src="assets/links/{s}.svg" height="40" alt="{escape(rot)}"/></a>'
        for s, rot, url in LINKS
    ]
    return '<p align="center">\n' + "\n".join(itens) + "\n</p>"


def slug(texto):
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def substituir(texto, marcador, conteudo):
    novo, n = re.subn(
        rf"(<!-- {marcador}:inicio -->).*?(<!-- {marcador}:fim -->)",
        lambda m: f"{m.group(1)}\n{conteudo}\n{m.group(2)}",
        texto,
        flags=re.S,
    )
    if n != 1:
        raise SystemExit(f"README.md precisa ter os marcadores <!-- {marcador}:inicio --> e <!-- {marcador}:fim -->")
    return novo


def cartao_em_breve():
    w, h = 480, 270
    rng = random.Random(99)
    const, css_const = constelacao(rng, 6, 300, 60, 440, 220, dist_min=45, atraso=0.3)
    corpo = f"""<defs>{halo_def()}<clipPath id="c"><rect width="{w}" height="{h}" rx="18"/></clipPath></defs>
<g clip-path="url(#c)">
<rect width="{w}" height="{h}" fill="{NOITE}" fill-opacity=".85"/>
{estrelas(rng, 30, 0, 0, w, h, rmax=1.2)}
<g opacity=".7">{const}</g>
</g>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="17" fill="none" stroke="{BORDA}" stroke-width="1.5" stroke-dasharray="6 6"/>
<text x="36" y="128" font-family="{FONTE}" font-size="22" font-weight="700" fill="{SUAVE}">Próximo projeto</text>
<text x="36" y="156" font-family="{FONTE}" font-size="14" fill="{SUAVE}" fill-opacity=".7">em breve</text>"""
    return svg(w, h, corpo, css_const, "Próximo projeto em breve")


def portfolio_md(projetos):
    linhas = ['<p align="center">']
    for p in projetos:
        alt = escape(f"{p['nome']} — {p.get('descricao', '')}", {'"': "&quot;"})
        img = f'<img src="assets/cards/{p["slug"]}.svg" width="49%" alt="{alt}"/>'
        linhas.append(f'  <a href="{p["url"]}">{img}</a>' if p.get("url") else f"  {img}")
    if len(projetos) % 2:
        linhas.append('  <img src="assets/cards/_em-breve.svg" width="49%" alt="Próximo projeto em breve"/>')
    linhas.append("</p>")
    return "\n".join(linhas)


def main():
    projetos = json.loads((RAIZ / "projetos.json").read_text(encoding="utf-8"))
    cards = ASSETS / "cards"
    cards.mkdir(parents=True, exist_ok=True)

    arquivos = {
        ASSETS / "cabecalho.svg": cabecalho(),
        ASSETS / "secao-projetos.svg": secao("Projetos", 3),
        ASSETS / "secao-ferramentas.svg": secao("Ferramentas e conhecimentos", 5),
        ASSETS / "secao-projetos-claro.svg": secao("Projetos", 3, claro=True),
        ASSETS / "secao-ferramentas-claro.svg": secao("Ferramentas e conhecimentos", 5, claro=True),
        ASSETS / "rodape.svg": rodape(),
        cards / "_em-breve.svg": cartao_em_breve(),
    }
    for i, p in enumerate(projetos):
        arquivos[cards / f"{p['slug']}.svg"] = cartao(p, 100 + i)

    areas = json.loads((RAIZ / "ferramentas.json").read_text(encoding="utf-8"))
    h_area = altura_areas(areas)
    for a in areas:
        arquivos[ASSETS / "ferramentas" / f"{slug(a['area'])}.svg"] = cartao_area(a["area"], a["itens"], h_area)
    for s, rotulo, _ in LINKS:
        arquivos[ASSETS / "links" / f"{s}.svg"] = botao_link(rotulo)

    esperados = set(arquivos)
    for pasta in ("cards", "ferramentas", "links"):
        (ASSETS / pasta).mkdir(parents=True, exist_ok=True)
        for antigo in (ASSETS / pasta).glob("*.svg"):
            if antigo not in esperados:
                antigo.unlink()
    for caminho, conteudo in arquivos.items():
        caminho.write_text(conteudo, encoding="utf-8", newline="\n")

    texto = README.read_text(encoding="utf-8")
    texto = substituir(texto, "links", links_md())
    texto = substituir(texto, "portfolio", portfolio_md(projetos))
    texto = substituir(texto, "ferramentas", ferramentas_md(areas))
    README.write_text(texto, encoding="utf-8", newline="\n")
    print(f"{len(arquivos)} imagens geradas, {len(projetos)} projetos no README.")


if __name__ == "__main__":
    main()
