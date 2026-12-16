#!/usr/bin/env python3
"""Revisão de design: aponta o que dá "cara de site feito por IA" numa página.

Construído do zero, só com a biblioteca padrão do Python.
Lê o HTML e o CSS (arquivos ou URL) e gera um relatório em Markdown com
evidência e correção sugerida para cada achado.

Uso:
  python3 revisar_design.py https://www.exemplo.com.br/
  python3 revisar_design.py pagina.html --css estilo.css
  python3 revisar_design.py URL --saida relatorio.md
"""
import argparse, colorsys, re, sys, urllib.request
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

UA = "Mozilla/5.0 (revisar-design; Jarlisson)"
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐⬆↔-↪\U0001F000-\U0001F2FF]")

# Frases que soam genéricas / de gerador de texto (pt-BR e inglês).
CLICHES = [
    "escolhidos a dedo", "selecionados a dedo", "de forma simples", "sem complicação", "num só lugar",
    "em um só lugar", "tudo o que você precisa", "tudo que você precisa", "experiência única",
    "experiência incrível", "solução completa", "soluções inovadoras", "inovador", "revolucion",
    "potencialize", "transforme sua", "transforme seu", "descubra o poder", "eleve sua", "eleve seu",
    "leve seu negócio", "próximo nível", "de maneira eficiente", "o melhor de tudo", "feito para você",
    "seamless", "unlock", "elevate", "supercharge", "next level", "game-changer", "cutting-edge",
    "all-in-one", "effortless", "empower",
]

class Leitor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pilha, self.textos, self.css_links, self.estilos = [], [], [], []
        self.imgs_sem_alt, self.imgs = 0, 0
        self._no_style = False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "link" and "stylesheet" in (a.get("rel") or ""):
            self.css_links.append(a.get("href", ""))
        if tag == "style":
            self._no_style = True
        if tag == "img":
            self.imgs += 1
            if not (a.get("alt") or "").strip():
                self.imgs_sem_alt += 1
        if a.get("style"):
            self.estilos.append(a["style"])
        if tag not in ("br", "img", "input", "meta", "link", "hr", "source"):
            self.pilha.append(tag)
    def handle_endtag(self, tag):
        if tag == "style":
            self._no_style = False
        while self.pilha:
            if self.pilha.pop() == tag:
                break
    def handle_data(self, data):
        if self._no_style:
            self.estilos.append(data); return
        if "script" in self.pilha or "style" in self.pilha:
            return
        t = " ".join(data.split())
        if t:
            self.textos.append((tuple(self.pilha), t))

def baixar(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode(r.headers.get_content_charset() or "utf-8", "ignore")

def cores(css):
    saida = []
    for h in re.findall(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", css):
        if len(h) == 3: h = "".join(c * 2 for c in h)
        saida.append(tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))
    for r, g, b in re.findall(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", css):
        saida.append((int(r) / 255, int(g) / 255, int(b) / 255))
    return saida

def roxo(c):
    h, l, s = colorsys.rgb_to_hls(*c)
    return 0.69 <= h <= 0.86 and s > 0.4 and 0.2 < l < 0.8

def analisar(html, css):
    L = Leitor(); L.feed(html)
    css_total = css + "\n" + "\n".join(L.estilos)
    achados = []
    def add(grav, titulo, evid, correcao):
        achados.append((grav, titulo, evid, correcao))

    textos = L.textos
    todo = " ".join(t for _, t in textos)
    # 1. Emojis
    emojis = [(p, t) for p, t in textos if EMOJI.search(t)]
    n_emoji = sum(len(EMOJI.findall(t)) for _, t in textos)
    em_titulo = [t for p, t in emojis if any(x in p for x in ("h1", "h2", "h3"))]
    em_botao = [t for p, t in emojis if any(x in p for x in ("button", "nav", "label", "a"))]
    if n_emoji >= 5 or em_titulo:
        add("Alta" if n_emoji >= 10 or em_titulo else "Média", f"Emojis demais ({n_emoji} na página)",
            "; ".join(sorted(set(em_titulo + em_botao))[:8]),
            "Tirar emojis de títulos, menus e botões. Se precisar de ícone, usar um conjunto de ícones "
            "de traço (SVG) de um só estilo, na cor da marca, ou nenhum ícone.")
    # 2. Listas que começam com emoji (padrão "⭐ Nota alta 📦 Mais vendidos")
    lista_emoji = [t for p, t in textos if EMOJI.match(t) and ("li" in p or "span" in p) and len(t) < 40]
    if len(lista_emoji) >= 3:
        add("Média", "Selos com emoji na frente (padrão de página gerada)", "; ".join(lista_emoji[:6]),
            "Trocar por uma frase concreta com número real: \"Nota média 4,7 em mais de 2 mil avaliações\" "
            "em vez de \"⭐ Nota alta\".")
    # 3. Frases genéricas
    baixo = todo.lower()
    ach = [c for c in CLICHES if c in baixo]
    if ach:
        add("Média", "Frases genéricas, que qualquer site usaria", ", ".join(f'"{c}"' for c in ach),
            "Reescrever com um fato do próprio site: quem escolhe, com qual critério, quantos produtos foram descartados.")
    # 4. Travessão longo no texto visível
    n_trav = todo.count("—")
    if n_trav >= 3:
        add("Baixa", f"Travessão longo (—) usado {n_trav} vezes no texto", "",
            "Na escrita brasileira comum quase não se usa. Trocar por ponto, vírgula ou dois-pontos.")
    # 5. Gradientes
    grads = re.findall(r"(?:linear|radial|conic)-gradient", css_total)
    if len(grads) >= 3:
        add("Média", f"{len(grads)} gradientes no CSS", "",
            "Usar cor chapada na maior parte. Gradiente só em um lugar, e sutil.")
    # 6. Roxo/violeta típico de template de IA
    cs = cores(css_total)
    roxos = [c for c in cs if roxo(c)]
    if roxos:
        add("Alta" if len(roxos) >= 3 else "Média", f"Tons de roxo/violeta ({len(roxos)} ocorrências)", "",
            "Roxo com gradiente é a assinatura mais comum de site gerado por IA. Usar a cor da marca.")
    # 7. Paleta inchada
    distintas = {tuple(round(x, 2) for x in c) for c in cs}
    if len(distintas) > 24:
        add("Baixa", f"Paleta com {len(distintas)} cores diferentes", "",
            "Fechar em variáveis: 1 cor de marca, 1 de destaque, 3 a 5 cinzas. Trocar valores soltos pelas variáveis.")
    # 8. Sombras, cantos e vidro
    n_sombra = len(re.findall(r"box-shadow\s*:", css_total))
    raios = [int(x) for x in re.findall(r"border-radius\s*:\s*(\d+)px", css_total)]
    grandes = [r for r in raios if 14 <= r < 999]
    if n_sombra >= 10:
        add("Baixa", f"{n_sombra} sombras (box-shadow)", "",
            "Cartão com sombra em tudo parece template. Preferir borda fina de 1px e reservar sombra para o que flutua (menus, modais).")
    if len(grandes) >= 3:
        add("Baixa", f"Cantos muito arredondados em {len(grandes)} lugares ({sorted(set(grandes))} px)", "",
            "Escolher um raio só (4 a 8 px) e usar em tudo.")
    if "backdrop-filter" in css_total:
        add("Média", "Efeito de vidro (backdrop-filter)", "", "Tirar: é um clichê de template e pesa no celular.")
    # 9. Tipografia
    fams = re.findall(r"font-family\s*:\s*([^;}{]+)", css_total)
    primeiras = {f.split(",")[0].strip().strip("'\"").lower() for f in fams}
    genericas = {"inter", "system-ui", "-apple-system", "segoe ui", "roboto", "arial", "helvetica", "sans-serif", "poppins"}
    if fams and primeiras <= genericas:
        add("Média", "Sem tipografia própria", ", ".join(sorted(primeiras)),
            "Escolher uma fonte de títulos com personalidade (ex.: uma serifada ou uma grotesca condensada) "
            "e manter a do sistema só no corpo. Carregar com font-display: swap.")
    # 10. Títulos em Caixa Alta Em Toda Palavra (hábito do inglês)
    tit = [t for p, t in textos if p and p[-1] in ("h1", "h2", "h3") and len(t.split()) >= 3]
    caixa = [t for t in tit if sum(w[0].isupper() for w in t.split() if len(w) > 3) >= 0.8 * max(1, len([w for w in t.split() if len(w) > 3]))]
    if len(caixa) >= 2:
        add("Baixa", "Títulos com Todas as Palavras em Maiúscula", "; ".join(caixa[:4]),
            "Em português, só a primeira letra e nomes próprios.")
    # 11. Imagens sem descrição
    if L.imgs_sem_alt:
        add("Média", f"{L.imgs_sem_alt} de {L.imgs} imagens sem texto alternativo (alt)", "",
            "Descrever cada imagem de produto. Ajuda acessibilidade e Google Imagens.")
    return achados, {"textos": len(textos), "emojis": n_emoji, "css_bytes": len(css_total), "imagens": L.imgs}

def relatorio(alvo, achados, meta):
    ordem = {"Alta": 0, "Média": 1, "Baixa": 2}
    achados.sort(key=lambda a: ordem[a[0]])
    nota = max(0, 10 - sum({"Alta": 2, "Média": 1, "Baixa": 0.5}[a[0]] for a in achados))
    linhas = [f"# Revisão de design: {alvo}", "",
              f"**Nota \"cara de humano\": {nota:.1f}/10** · {len(achados)} achados "
              f"({meta['emojis']} emojis, {meta['imagens']} imagens, {meta['css_bytes']//1024} KB de CSS lidos)", ""]
    if not achados:
        linhas.append("Nenhum sinal automático de cara de IA. Faça a revisão visual (print) mesmo assim.")
    for i, (g, t, e, c) in enumerate(achados, 1):
        linhas += [f"## {i}. [{g}] {t}"]
        if e: linhas.append(f"- Onde: {e}")
        linhas += [f"- Como corrigir: {c}", ""]
    linhas += ["---", "Achados automáticos. Confirme olhando o print da página (desktop e celular) antes de mudar."]
    return "\n".join(linhas)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("alvo", help="URL ou arquivo .html")
    ap.add_argument("--css", nargs="*", default=[], help="arquivos CSS extras (quando o alvo é arquivo)")
    ap.add_argument("--saida", help="salvar o relatório neste arquivo")
    a = ap.parse_args()
    if re.match(r"https?://", a.alvo):
        html = baixar(a.alvo)
        L = Leitor(); L.feed(html)
        host = urlparse(a.alvo).netloc
        css = ""
        for h in L.css_links:
            u = urljoin(a.alvo, h)
            if urlparse(u).netloc == host:
                try: css += baixar(u) + "\n"
                except Exception as ex: print(f"aviso: não li {u}: {ex}", file=sys.stderr)
    else:
        html = open(a.alvo, encoding="utf-8", errors="ignore").read()
        css = ""
    for f in a.css:
        css += open(f, encoding="utf-8", errors="ignore").read() + "\n"
    achados, meta = analisar(html, css)
    rel = relatorio(a.alvo, achados, meta)
    if a.saida:
        open(a.saida, "w", encoding="utf-8").write(rel + "\n")
    print(rel)

if __name__ == "__main__":
    main()
