#!/usr/bin/env python3
"""
Gera todas as imagens (SVG) do perfil do GitHub da Soraya.

Como usar:
  python profile/gerar_perfil.py           -> gera as imagens fixas e, se houver
                                              GITHUB_TOKEN, as de atividade
  python profile/gerar_perfil.py --demo    -> gera tudo com dados de exemplo

Para mudar textos, projetos ou cores, edite só a parte "CONFIGURAÇÃO" abaixo.
"""
import json
import os
import sys
import textwrap
import urllib.request
from datetime import date

# ============================ CONFIGURAÇÃO ============================

USUARIO = "sorayagomes-ads"
NOME = "Soraya Gomes"
LOCAL = "São Paulo, SP"

# Cores
FUNDO = "#0a0b10"
CARTAO = "#11131b"
BORDA = "#23273a"
TEXTO = "#e6e7ee"
TEXTO2 = "#b9bccb"
APAGADO = "#7d8197"
ROSA = "#f472b6"      # cor principal
CIANO = "#22d3ee"     # cor secundária
VERDE = "#4ade80"
LILAS = "#a78bfa"
LARANJA = "#fb923c"
AMARELO = "#fbbf24"

SUBTITULO = "CIÊNCIA E TECNOLOGIA · UFABC   /   ADS · IFSP"
FRASES_DIGITANDO = [
    "construindo APIs com Java e Spring Boot",
    "montando pipelines de dados na AWS",
    "criando agentes de inteligência artificial",
    "desenvolvendo jogos na Godot",
]
AREAS = "BACKEND · DADOS · NUVEM · IA"

# Linhas do cartão de código do topo (campo, valor)
CODIGO = [
    ("local", '"São Paulo, SP"'),
    ("estudo", '"BC&T · UFABC"'),
    ("tecnologo", '"ADS · IFSP"'),
    ("proximo", '"Ciência de Dados"'),
    ("foco", '"backend + dados"'),
]

SOBRE_TEXTO = (
    "Estudante de Ciência e Tecnologia na UFABC, onde vou seguir para Ciência "
    "de Dados, e de Análise e Desenvolvimento de Sistemas no IFSP. Gosto de "
    "back-end, nuvem e dados: da API ao pipeline que processa as informações."
)
SOBRE_ITENS = [
    ("ESTUDO", CIANO, "BC&T · UFABC   e   ADS · IFSP Pirituba"),
    ("PRÓXIMO", LILAS, "Ciência de Dados · UFABC"),
    ("CONSTRUINDO", VERDE, "Study, plataforma de estudos (projeto de extensão)"),
    ("APRENDENDO", ROSA, "Engenharia de dados na AWS e agentes de IA"),
    ("BUSCANDO", LARANJA, "Estágio em tecnologia e dados"),
]

# Formação: (sigla no círculo, cor, instituição, título, nome do curso, descrição)
FORMACAO = [
    ("BC&T", ROSA, "UFABC", "Bacharelado", "Ciência e Tecnologia",
     "Depois: formação específica em Ciência de Dados."),
    ("ADS", CIANO, "IFSP · PIRITUBA", "Tecnólogo", "Análise e Desenv. de Sistemas",
     "IA, computação em nuvem e o projeto Study."),
    ("AWS", AMARELO, "CURSO", "AWS Academy", "Cloud Foundations",
     "Fundamentos de computação em nuvem."),
]

# Projetos: (arquivo, categoria, título, selo, cor, descrição, tecnologias)
PROJETOS = [
    ("study", "EXTENSÃO · WEB · IA", "Study", "EM GRUPO", ROSA,
     "Plataforma web de estudos que gera planos, quizzes e análise de "
     "editais em PDF com IA. Tem artigo científico a caminho.",
     ["Java 21", "Spring Boot", "PostgreSQL", "IA"]),
    ("aws-dados", "ENGENHARIA DE DADOS · AWS", "Pipeline de Dados", "AWS", AMARELO,
     "Pipeline com Glue, Athena e Step Functions, ingestão pelo Kinesis "
     "Firehose, atualizações com Apache Hudi e busca no OpenSearch.",
     ["Glue", "Athena", "Step Functions", "Hudi"]),
    ("recomendacao", "IA · AGENTES", "Agente de Recomendação", "ACADÊMICO", CIANO,
     "Agente baseado em regras que recomenda filmes pelo perfil do "
     "usuário: gênero, duração, classificação e avaliação.",
     ["Python", "Colab", "Regras"]),
    ("fuzzy", "IA · LÓGICA FUZZY", "Agente Fuzzy", "ACADÊMICO", LILAS,
     "Lê sensores de uma sala (temperatura, umidade, ocupação e luz), "
     "interpreta com lógica fuzzy e decide ações com um sistema especialista.",
     ["Python", "Fuzzy", "Sist. Especialista"]),
    ("naruto", "GODOT · API", "Busca Naruto", "GODOT 4", LARANJA,
     "App que busca personagens de Naruto na Dattebayo API, com interface "
     "montada em nós de UI e sinais.",
     ["GDScript", "Godot 4", "API REST"]),
    ("totem", "IHC · INTERFACE", "Totem RU", "PÚBLICO", VERDE,
     "Totem de autoatendimento interativo para o Restaurante Universitário "
     "do IFSP Pirituba, feito na disciplina de IHC.",
     ["HTML", "IHC", "Interface"]),
]

# Barras de título de cada seção: (arquivo, número, comando, rótulo)
TITULOS = [
    ("title-about", "01", "whoami", "SOBRE"),
    ("title-edu", "02", "cat formacao.txt", "FORMAÇÃO"),
    ("title-projects", "03", "ls projetos/", "PROJETOS"),
    ("title-stack", "04", "cat stack.json", "TECNOLOGIAS"),
    ("title-stats", "05", "git log --stat", "ATIVIDADE"),
    ("title-contact", "06", "./contato.sh", "CONTATO"),
]

# ======================================================================

PASTA = os.path.dirname(os.path.abspath(__file__))
MONO = "'JetBrains Mono','Cascadia Code',Consolas,'SF Mono',Menlo,monospace"
SANS = "'Segoe UI',Inter,Roboto,'Helvetica Neue',Arial,sans-serif"


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def t(x, y, s, size, fill, font=MONO, weight=400, anchor="start", ls=None, extra=""):
    spacing = f' letter-spacing="{ls}"' if ls is not None else ""
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{spacing}{extra}>'
            f'{esc(s)}</text>')


def svg(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{w}" height="{h}" role="img">\n<title>{esc(title)}</title>\n'
            f'{body}\n</svg>\n')


def salvar(nome, conteudo):
    with open(os.path.join(PASTA, nome + ".svg"), "w", encoding="utf-8") as f:
        f.write(conteudo)


def mono_w(s, size, ls=0):
    return len(s) * size * 0.6 + len(s) * ls


def surgir(atraso, dy=12):
    return (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".5s" '
            f'begin="{atraso:.2f}s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="0 {dy}" '
            f'to="0 0" dur=".5s" begin="{atraso:.2f}s" fill="freeze"/>')


# ----------------------------- topo -----------------------------------

def gerar_topo():
    W, H = 1200, 360
    b = []
    b.append(f'''<defs>
  <pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="{ROSA}" fill-opacity=".10"/></pattern>
  <radialGradient id="g1" cx=".16" cy=".2" r=".55"><stop offset="0" stop-color="{ROSA}" stop-opacity=".26"/><stop offset="1" stop-color="{ROSA}" stop-opacity="0"/></radialGradient>
  <radialGradient id="g2" cx=".85" cy=".9" r=".5"><stop offset="0" stop-color="{CIANO}" stop-opacity=".16"/><stop offset="1" stop-color="{CIANO}" stop-opacity="0"/></radialGradient>
  <linearGradient id="nome" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="{ROSA}"/><stop offset="1" stop-color="{CIANO}"/></linearGradient>
  <clipPath id="rv"><rect x="0" y="0" width="0" height="360"><animate attributeName="width" from="0" to="700" dur="1.3s" begin=".15s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/></rect></clipPath>
  <style>@keyframes bl{{50%{{opacity:0}}}} .cur{{animation:bl 1s steps(1) infinite}}</style>''')
    # frases digitando em ciclo
    n = len(FRASES_DIGITANDO)
    dur = 3.5 * n
    for i, frase in enumerate(FRASES_DIGITANDO):
        w = mono_w(frase, 19)
        a, d = i / n, 1 / n
        k = [0, a, a + d * 0.37, a + d * 0.9, a + d]
        v = [0, 0, w, w, 0]
        if i == 0:
            k, v = k[1:], v[1:]
        if k[-1] < 1:
            k.append(1)
            v.append(0)
        kt = ";".join(f"{x:.4f}" for x in k)
        vs = ";".join(f"{x:.1f}" for x in v)
        b.append(f'  <clipPath id="ty{i}"><rect x="96" y="226" height="34" width="0">'
                 f'<animate attributeName="width" dur="{dur}s" repeatCount="indefinite" '
                 f'calcMode="linear" keyTimes="{kt}" values="{vs}"/></rect></clipPath>')
    b.append("</defs>")
    for f in ["", "url(#dots)", "url(#g1)", "url(#g2)"]:
        b.append(f'<rect width="{W}" height="{H}" rx="14" fill="{f or FUNDO}"/>')
    b.append(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{BORDA}"/>')
    b.append(f'<circle cx="66" cy="52" r="4.5" fill="{VERDE}"><animate attributeName="opacity" '
             f'values="1;.25;1" dur="1.8s" repeatCount="indefinite"/></circle>')
    b.append(t(80, 57, f"~/{USUARIO}  ·  online  ·  {LOCAL}", 12.5, APAGADO, ls=1.5))
    b.append(f'<g clip-path="url(#rv)">{t(58, 150, NOME, 86, "url(#nome)", SANS, 800, ls=-2)}</g>')
    b.append(f'<rect x="62" y="170" width="0" height="4" rx="2" fill="{ROSA}"><animate attributeName="width" from="0" to="120" dur=".9s" begin=".9s" fill="freeze"/></rect>')
    b.append(f'<rect x="188" y="170" width="0" height="4" rx="2" fill="{CIANO}"><animate attributeName="width" from="0" to="36" dur=".6s" begin="1.3s" fill="freeze"/></rect>')
    b.append(t(62, 206, SUBTITULO, 14, ROSA, weight=600, ls=2.5, extra=' xml:space="preserve"'))
    b.append(t(64, 250, "›", 22, VERDE, weight=700))
    for i, frase in enumerate(FRASES_DIGITANDO):
        b.append(f'<g clip-path="url(#ty{i})">{t(96, 250, frase, 19, TEXTO)}</g>')
    b.append(t(64, 290, AREAS, 12, APAGADO, ls=2.5))

    # cartão de código
    x0, y0, cw, ch = 690, 70, 456, 224
    b.append(f'<g><rect x="{x0}" y="{y0}" width="{cw}" height="{ch}" rx="12" fill="{CARTAO}" stroke="{BORDA}"/>')
    b.append(f'<path d="M{x0} {y0+12} a12 12 0 0 1 12 -12 h{cw-24} a12 12 0 0 1 12 12 v18 h-{cw}z" fill="#151826"/>')
    for j, c in enumerate(["#ff5f57", "#febc2e", "#28c840"]):
        b.append(f'<circle cx="{x0+20+18*j}" cy="{y0+16}" r="5.5" fill="{c}"/>')
    b.append(t(x0 + cw / 2, y0 + 20, "Soraya.java", 12, APAGADO, anchor="middle"))
    linhas = [[("public class ", ROSA), ("Soraya", CIANO), (" {", APAGADO)]]
    for campo, valor in CODIGO:
        linhas.append([("  String ", ROSA), (campo, CIANO), (" = ", APAGADO),
                       (valor, VERDE), (";", APAGADO)])
    linhas.append([("}", APAGADO)])
    for i, partes in enumerate(linhas):
        y = y0 + 58 + 25 * i - (0 if len(linhas) <= 7 else 0)
        spans = "".join(f'<tspan fill="{c}">{esc(s)}</tspan>' for s, c in partes)
        atraso = 0.6 + 0.22 * i
        b.append(f'<text x="{x0+52}" y="{y}" font-family="{MONO}" font-size="13.5" opacity="0" '
                 f'xml:space="preserve">{spans}<animate attributeName="opacity" from="0" to="1" '
                 f'dur=".35s" begin="{atraso:.2f}s" fill="freeze"/></text>')
        b.append(t(x0 + 32, y, str(i + 1), 12, "#3b4058", anchor="end"))
    ultimo_y = y0 + 58 + 25 * (len(linhas) - 1)
    b.append(f'<rect x="{x0+66}" y="{ultimo_y-13}" width="9" height="16" fill="{ROSA}" class="cur" opacity="0">'
             f'<animate attributeName="opacity" from="0" to="1" dur=".1s" begin="{0.6+0.22*len(linhas):.2f}s" fill="freeze"/></rect></g>')
    salvar("header", svg(W, H, f"{NOME} — {SUBTITULO.replace('   ', ' ')}", "\n".join(b)))


# ----------------------------- títulos --------------------------------

def gerar_titulos():
    for arq, num, cmd, rotulo in TITULOS:
        prompt = f"soraya@github:~$ {cmd}"
        cx = 52 + mono_w(prompt, 15) + 4
        b = [
            f'<rect x=".5" y=".5" width="879" height="49" rx="10" fill="{CARTAO}" stroke="{BORDA}"/>',
            f'<rect x="0" y="12" width="4" height="26" rx="2" fill="{ROSA}"/>',
            t(22, 31, num, 13, ROSA, weight=700),
            f'<text x="52" y="31" font-family="{MONO}" font-size="15"><tspan fill="{VERDE}">soraya@github</tspan>'
            f'<tspan fill="{APAGADO}">:</tspan><tspan fill="{CIANO}">~</tspan><tspan fill="{APAGADO}">$ </tspan>'
            f'<tspan fill="{TEXTO}" font-weight="700">{esc(cmd)}</tspan></text>',
            f'<rect x="{cx:.1f}" y="18" width="9" height="17" fill="{ROSA}"><animate attributeName="opacity" '
            f'values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1.1s" repeatCount="indefinite"/></rect>',
            t(858, 30, rotulo, 11, APAGADO, anchor="end", ls=2),
        ]
        salvar(arq, svg(880, 50, f"{num} / {rotulo.capitalize()}", "\n".join(b)))


# ----------------------------- sobre ----------------------------------

def gerar_sobre():
    linhas = textwrap.wrap(SOBRE_TEXTO, 74)
    topo = 52
    H = topo + 28 * (len(linhas) - 1) + 26 + 32 * len(SOBRE_ITENS) + 30
    b = [f'<rect x=".5" y=".5" width="879" height="{H-1}" rx="12" fill="{CARTAO}" stroke="{BORDA}"/>',
         f'<path d="M10 24 V10 H24 M856 10 H870 V24 M10 {H-24} V{H-10} H24 M856 {H-10} H870 V{H-24}" fill="none" stroke="{BORDA}" stroke-width="1.5"/>',
         f'<defs><clipPath id="c"><rect width="880" height="{H}" rx="12"/></clipPath>'
         f'<linearGradient id="sc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ROSA}" stop-opacity="0"/>'
         f'<stop offset="1" stop-color="{ROSA}" stop-opacity=".08"/></linearGradient></defs>',
         f'<g clip-path="url(#c)"><rect x="0" y="-70" width="880" height="70" fill="url(#sc)"><animateTransform '
         f'attributeName="transform" type="translate" values="0 0;0 {H+70}" dur="7s" repeatCount="indefinite"/></rect></g>']
    for i, l in enumerate(linhas):
        b.append(t(40, topo + 28 * i, l, 18, TEXTO, SANS))
    ly = topo + 28 * (len(linhas) - 1) + 26
    b.append(f'<line x1="40" y1="{ly}" x2="840" y2="{ly}" stroke="{BORDA}"/>'
             f'<rect x="40" y="{ly-2}" width="0" height="4" rx="2" fill="{ROSA}"><animate attributeName="width" '
             f'from="0" to="56" dur="1s" begin=".3s" fill="freeze"/></rect>')
    for i, (rot, cor, txt) in enumerate(SOBRE_ITENS):
        y = ly + 37 + 32 * i
        b.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".4s" begin="{0.4+0.15*i:.2f}s" fill="freeze"/>'
                 f'<rect x="42" y="{y-9}" width="8" height="8" fill="{cor}" transform="rotate(45 46 {y-5})"/>'
                 + t(64, y, rot, 12, cor, weight=700, ls=2)
                 + t(200, y + 1, txt, 16, TEXTO, SANS, extra=' xml:space="preserve"') + "</g>")
    salvar("about-card", svg(880, H, f"Sobre {NOME}: {SOBRE_TEXTO}", "\n".join(b)))


# ----------------------------- formação -------------------------------

def gerar_formacao():
    b = []
    for i, (sigla, cor, inst, titulo, curso, desc) in enumerate(FORMACAO):
        x = 300 * i
        cx, cy = x + 52, 62
        b.append(surgir(0.2 + 0.2 * i))
        b.append(f'<rect x="{x+.5}" y=".5" width="279" height="189" rx="12" fill="{CARTAO}" stroke="{BORDA}"/>')
        b.append(f'<rect x="{x}" y="0" width="280" height="4" rx="2" fill="{cor}"/>')
        b.append(f'<circle cx="{cx}" cy="{cy}" r="30" fill="{cor}" fill-opacity=".12" stroke="{cor}" stroke-opacity=".6" stroke-width="2"/>')
        b.append(f'<circle cx="{cx}" cy="{cy}" r="36" fill="none" stroke="{cor}" stroke-opacity=".25" stroke-dasharray="3 5">'
                 f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="14s" repeatCount="indefinite"/></circle>')
        fs = 17 if len(sigla) <= 3 else 14
        b.append(t(cx, cy + fs * 0.36, sigla, fs, cor, SANS, 800, "middle"))
        b.append(t(x + 100, 54, inst, 11, cor, weight=700, ls=2.5))
        b.append(t(x + 100, 78, titulo, 15, TEXTO, SANS, 700))
        b.append(t(x + 24, 124, curso, 12.5, APAGADO))
        for j, l in enumerate(textwrap.wrap(desc, 33)[:2]):
            b.append(t(x + 24, 152 + 19 * j, l, 13.5, TEXTO, SANS))
        b.append("</g>")
    titulo_svg = "Formação: " + ", ".join(f"{f[3]} em {f[4]} ({f[2]})" for f in FORMACAO)
    salvar("education", svg(880, 190, titulo_svg, "\n".join(b)))


# ----------------------------- projetos -------------------------------

def gerar_projetos():
    for arq, cat, titulo, selo, cor, desc, techs in PROJETOS:
        b = [f'<defs><linearGradient id="t" x1="0" x2="1"><stop offset="0" stop-color="{cor}" stop-opacity="0"/>'
             f'<stop offset=".5" stop-color="{cor}"/><stop offset="1" stop-color="{cor}" stop-opacity="0"/></linearGradient>'
             f'<clipPath id="c"><rect width="430" height="230" rx="12"/></clipPath>'
             f'<radialGradient id="gl" cx="1" cy="0" r=".9"><stop offset="0" stop-color="{cor}" stop-opacity=".16"/>'
             f'<stop offset="1" stop-color="{cor}" stop-opacity="0"/></radialGradient></defs>',
             f'<rect x=".5" y=".5" width="429" height="229" rx="12" fill="{CARTAO}" stroke="{BORDA}"/>',
             '<rect width="430" height="230" rx="12" fill="url(#gl)"/>',
             f'<g clip-path="url(#c)"><rect x="-160" y="0" width="160" height="3" fill="url(#t)"><animate attributeName="x" '
             f'values="-160;430;430" keyTimes="0;.6;1" dur="4s" repeatCount="indefinite"/></rect></g>',
             t(24, 36, cat, 11, cor, weight=700, ls=2.5),
             t(24, 72, titulo, 25, TEXTO, SANS, 800)]
        sw = mono_w(selo, 10.5, 1) + 34
        sx = 406 - sw
        b.append(f'<rect x="{sx:.1f}" y="20" width="{sw:.1f}" height="22" rx="11" fill="{VERDE}" fill-opacity=".12" stroke="{VERDE}" stroke-opacity=".5"/>')
        b.append(f'<circle cx="{sx+12:.1f}" cy="31" r="3.5" fill="{VERDE}"><animate attributeName="opacity" values="1;.3;1" dur="1.6s" repeatCount="indefinite"/></circle>')
        b.append(t(round(sx + 20 + (sw - 20) / 2 - 2, 1), 35, selo, 10.5, VERDE, weight=700, anchor="middle", ls=1))
        for j, l in enumerate(textwrap.wrap(desc, 50)[:3]):
            b.append(t(24, 104 + 22 * j, l, 14.5, TEXTO2, SANS))
        x = 24
        for tec in techs:
            w = round(mono_w(tec, 11) + 20)
            b.append(f'<rect x="{x}" y="186" width="{w}" height="24" rx="12" fill="{cor}" fill-opacity=".12" stroke="{cor}" stroke-opacity=".45"/>')
            b.append(t(x + w / 2, 202.5, tec, 11, cor, weight=600, anchor="middle"))
            x += w + 7
        salvar("project-" + arq, svg(430, 230, f"{titulo}: {desc}", "\n".join(b)))


# ----------------------------- rodapé ---------------------------------

def gerar_rodape():
    b = f'''<defs><linearGradient id="w" x1="0" x2="1"><stop offset="0" stop-color="{ROSA}"/><stop offset="1" stop-color="{CIANO}"/></linearGradient></defs>
<path fill="url(#w)" fill-opacity=".18" d="M0 70 C 200 30 400 110 600 70 S 1000 30 1200 70 V150 H0Z">
  <animate attributeName="d" dur="9s" repeatCount="indefinite" values="M0 70 C 200 30 400 110 600 70 S 1000 30 1200 70 V150 H0Z;M0 80 C 200 110 400 30 600 80 S 1000 110 1200 60 V150 H0Z;M0 70 C 200 30 400 110 600 70 S 1000 30 1200 70 V150 H0Z"/></path>
<path fill="url(#w)" fill-opacity=".35" d="M0 100 C 250 80 450 130 650 100 S 1000 80 1200 105 V150 H0Z">
  <animate attributeName="d" dur="7s" repeatCount="indefinite" values="M0 100 C 250 80 450 130 650 100 S 1000 80 1200 105 V150 H0Z;M0 105 C 250 125 450 85 650 108 S 1000 125 1200 95 V150 H0Z;M0 100 C 250 80 450 130 650 100 S 1000 80 1200 105 V150 H0Z"/></path>
<text x="600" y="34" text-anchor="middle" font-family="{MONO}" font-size="14"><tspan fill="{VERDE}">✓</tspan><tspan fill="{APAGADO}">  build passed · </tspan><tspan fill="{TEXTO}">obrigada pela visita</tspan><tspan fill="{ROSA}"> ▌</tspan></text>'''
    salvar("footer", svg(1200, 150, "Obrigada pela visita", b))


# ----------------------------- atividade ------------------------------

CONSULTA = """
query($login: String!) {
  user(login: $login) {
    createdAt
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount weekday } }
      }
    }
  }
}"""


def buscar_dados(token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": CONSULTA, "variables": {"login": USUARIO}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        resp = json.load(r)
    if "errors" in resp:
        raise SystemExit(f"Erro da API do GitHub: {resp['errors']}")
    u = resp["data"]["user"]
    cc = u["contributionsCollection"]
    langs = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            n = e["node"]["name"]
            tam, cor = langs.get(n, (0, e["node"]["color"]))
            langs[n] = (tam + e["size"], e["node"]["color"] or "#888888")
    dias = [d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    return {
        "ano_inicio": u["createdAt"][:4],
        "contribuicoes": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
        "repos": u["repositories"]["totalCount"],
        "estrelas": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "linguagens": langs,
        "dias": dias,
    }


def dados_demo():
    import random
    from datetime import timedelta
    random.seed(7)
    hoje = date.today()
    inicio = hoje - timedelta(days=364 + (hoje.weekday() + 1) % 7)
    dias = []
    d = inicio
    while d <= hoje:
        c = 0 if random.random() < .45 else random.choice([1, 1, 2, 3, 4, 6, 9])
        dias.append({"date": d.isoformat(), "contributionCount": c, "weekday": (d.weekday() + 1) % 7})
        d += timedelta(days=1)
    return {"ano_inicio": "2024", "contribuicoes": sum(x["contributionCount"] for x in dias),
            "commits": 312, "repos": 14, "estrelas": 6, "dias": dias,
            "linguagens": {"Java": (52000, "#b07219"), "Python": (31000, "#3572A5"),
                           "JavaScript": (18000, "#f1e05a"), "GDScript": (9000, "#355570"),
                           "HTML": (7000, "#e34c26"), "CSS": (5000, "#663399"), "C": (3000, "#555555")}}


def gerar_estatisticas(d):
    caixas = [
        (f"{d['contribuicoes']}", "CONTRIBUIÇÕES", "no último ano", ROSA),
        (f"{d['commits']}", "COMMITS", "no último ano", CIANO),
        (f"{d['repos']}", "REPOSITÓRIOS", "projetos próprios", VERDE),
        (f"{d['estrelas']}", "ESTRELAS", f"no GitHub desde {d['ano_inicio']}", AMARELO),
    ]
    b = []
    for i, (num, rot, sub, cor) in enumerate(caixas):
        x = 225 * i
        b.append(surgir(0.15 + 0.15 * i, 10))
        b.append(f'<rect x="{x+.5}" y=".5" width="204" height="169" rx="12" fill="{CARTAO}" stroke="{BORDA}"/>')
        b.append(f'<rect x="{x+20}" y="22" width="26" height="4" rx="2" fill="{cor}"/>')
        b.append(t(x + 20, 92, num, 46, TEXTO, SANS, 800, ls=-1))
        b.append(t(x + 20, 124, rot, 11.5, cor, weight=700, ls=2))
        b.append(t(x + 20, 145, sub, 12.5, APAGADO))
        b.append("</g>")
    titulo = ", ".join(f"{c[0]} {c[1].lower()}" for c in caixas)
    salvar("stats", svg(880, 170, "Estatísticas: " + titulo, "\n".join(b)))


def gerar_linguagens(d):
    total = sum(v[0] for v in d["linguagens"].values()) or 1
    top = sorted(d["linguagens"].items(), key=lambda kv: -kv[1][0])[:6]
    b = [f'<rect x=".5" y=".5" width="879" height="149" rx="12" fill="{CARTAO}" stroke="{BORDA}"/>',
         t(24, 38, "LINGUAGENS MAIS USADAS", 11.5, ROSA, weight=700, ls=2),
         t(856, 38, "por tamanho de código nos repositórios", 11.5, APAGADO, anchor="end"),
         '<clipPath id="bar"><rect x="24" y="54" width="832" height="12" rx="6"/></clipPath>',
         '<rect x="24" y="54" width="832" height="12" rx="6" fill="#1b1f2e"/>', '<g clip-path="url(#bar)">']
    x = 24.0
    top_total = sum(v[0] for _, v in top)
    for i, (nome, (tam, cor)) in enumerate(top):
        w = 832 * tam / top_total
        b.append(f'<rect x="{x:.1f}" y="54" width="0" height="12" fill="{cor}"><animate attributeName="width" '
                 f'from="0" to="{w:.1f}" dur=".7s" begin="{0.2+0.12*i:.2f}s" fill="freeze"/></rect>')
        x += w
    b.append("</g>")
    for i, (nome, (tam, cor)) in enumerate(top):
        col, lin = i % 3, i // 3
        lx, ly = 24 + 285 * col, 100 + 28 * lin
        pct = 100 * tam / total
        b.append(f'<circle cx="{lx+5}" cy="{ly-4}" r="5" fill="{cor}"/>')
        b.append(t(lx + 18, ly, nome, 14, TEXTO, SANS, 600))
        b.append(t(lx + 160, ly, f"{pct:.1f}%".replace(".", ","), 12.5, APAGADO))
    titulo = ", ".join(f"{n} {100*v[0]/total:.1f}%" for n, v in top)
    salvar("langs", svg(880, 150, "Linguagens: " + titulo, "\n".join(b)))


def gerar_calendario(d):
    meses = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
    dias = d["dias"][-371:]
    while dias and dias[0]["weekday"] != 0:
        dias = dias[1:]
    maxc = max([x["contributionCount"] for x in dias] + [1])
    niveis = ["#1b1f2e", "#4a2340", "#7a2e5f", "#b83f86", ROSA]

    def cor(c):
        if c == 0:
            return niveis[0]
        r = c / maxc
        return niveis[1] if r <= .25 else niveis[2] if r <= .5 else niveis[3] if r <= .75 else niveis[4]

    b = [f'<rect x=".5" y=".5" width="879" height="199" rx="12" fill="{CARTAO}" stroke="{BORDA}"/>',
         t(24, 38, "CONTRIBUIÇÕES NO ÚLTIMO ANO", 11.5, ROSA, weight=700, ls=2),
         f'<text x="856" y="38" text-anchor="end" font-family="{MONO}" font-size="12.5"><tspan fill="{TEXTO}" '
         f'font-weight="700">{d["contribuicoes"]}</tspan><tspan fill="{APAGADO}"> contribuições</tspan></text>']
    semanas = [dias[i:i + 7] for i in range(0, len(dias), 7)]
    mes_ant = None
    for s, semana in enumerate(semanas):
        x = 52 + 15 * s
        m = int(semana[0]["date"][5:7])
        if m != mes_ant and s < len(semanas) - 2:
            b.append(t(x, 56, meses[m - 1], 11, APAGADO))
            mes_ant = m
        celulas = "".join(
            f'<rect x="{x}" y="{66 + 15 * dd["weekday"]}" width="12" height="12" rx="3" fill="{cor(dd["contributionCount"])}">'
            f'<title>{dd["date"]}: {dd["contributionCount"]}</title></rect>' for dd in semana)
        b.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".3s" '
                 f'begin="{0.1+0.025*s:.3f}s" fill="freeze"/>{celulas}</g>')
    for i, nome in [(1, "seg"), (3, "qua"), (5, "sex")]:
        b.append(t(24, 76 + 15 * i, nome, 10, APAGADO))
    salvar("heatmap", svg(880, 200, f"{d['contribuicoes']} contribuições no último ano", "\n".join(b)))


def main():
    gerar_topo()
    gerar_titulos()
    gerar_sobre()
    gerar_formacao()
    gerar_projetos()
    gerar_rodape()
    if "--demo" in sys.argv:
        dados = dados_demo()
    else:
        token = os.environ.get("PERFIL_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if not token:
            print("Sem GITHUB_TOKEN: imagens de atividade não foram atualizadas.")
            return
        dados = buscar_dados(token)
    gerar_estatisticas(dados)
    gerar_linguagens(dados)
    gerar_calendario(dados)
    print("Imagens geradas em", PASTA)


if __name__ == "__main__":
    main()
