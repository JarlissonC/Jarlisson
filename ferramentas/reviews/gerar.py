#!/usr/bin/env python3
"""Gera as páginas de review do site a partir de modelo.html + dados/*.json.

Uso:  python3 ferramentas/reviews/gerar.py
Saída: site/<arquivo>.html para cada JSON em dados/.

Para criar um review novo: copie um JSON de dados/, troque o conteúdo
(texto próprio, sem copiar comentários), rode o script e depois:
  1. acrescente a URL em site/sitemap.xml;
  2. acrescente "idML": "arquivo.html" na lista REVIEWS de site/app.js;
  3. acrescente o link na seção de reviews da home (site/index.html).
O preço e a nota NUNCA vão no texto: guia.js lê de produtos.js.
"""
import html
import json
import pathlib

AQUI = pathlib.Path(__file__).resolve().parent
SITE = AQUI.parent.parent / "site"
VERSOES = {"versao_css": "202612091300", "versao_produtos": "202612082359", "versao_guia": "202612090300"}


def li(itens):
    return "\n".join("        <li>%s</li>" % i for i in itens)


def caixa(d, ident):
    return f"""      <section class="guia-produto review-oferta"{ident} data-produto="{d['idML']}">
        <img src="{d['imagem']}" alt="{html.escape(d['nome_produto'])}" loading="lazy" referrerpolicy="no-referrer">
        <div>
          <h3>{d['nome_produto']}</h3>
          <p class="guia-preco">Carregando preço de hoje…</p>
          <a class="guia-botao" href="{d['link']}" target="_blank" rel="sponsored noopener">Ver oferta no Mercado Livre</a>
          <p class="review-garantia">{d['garantia']}</p>
        </div>
      </section>"""


def gerar(arq):
    d = json.loads(arq.read_text(encoding="utf-8"))
    data_br = "/".join(reversed(d["data"].split("-")))
    url = "https://qidinamico.com.br/" + d["arquivo"]
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": d["titulo"],
                "description": d["descricao"],
                "inLanguage": "pt-BR",
                "datePublished": d["data"],
                "dateModified": d["data"],
                "image": d["imagem"],
                "author": {"@type": "Organization", "name": "Equipe Achadinhos", "url": "https://qidinamico.com.br/"},
                "publisher": {"@type": "Organization", "name": "Achadinhos casa & cozinha", "url": "https://qidinamico.com.br/"},
                "mainEntityOfPage": url,
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Início", "item": "https://qidinamico.com.br/"},
                    {"@type": "ListItem", "position": 2, "name": "Review " + d["nome_curto"], "item": url},
                ],
            },
        ],
    }
    v = d.get("video")
    video = ""
    if v:
        video = f"""      <div class="video-yt" data-video="{v['id']}">
        <button type="button" class="video-play" aria-label="Assistir: {html.escape(v['legenda'])}">
          <img src="https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg" alt="" loading="lazy" width="480" height="360">
          <span class="video-icone" aria-hidden="true">▶</span>
        </button>
        <p class="video-legenda">🎬 {v['legenda']}</p>
      </div>"""
    campos = dict(VERSOES)
    campos.update({k: d[k] for k in (
        "titulo", "arquivo", "imagem", "nome_curto", "nome_produto", "h1", "hero_svg", "gancho",
        "como_fizemos", "titulo_pratica", "nota", "total", "pct45", "pct12", "alternativas",
        "presente", "titulo_dicas", "fonte_ficha", "fontes", "guia_url", "guia_nome")})
    campos.update({
        "descricao": html.escape(d["descricao"], quote=True),
        "hero_alt": html.escape(d["hero_alt"], quote=True),
        "data_br": data_br,
        "jsonld": json.dumps(jsonld, ensure_ascii=False, indent=2),
        "veredito": "\n".join("        <p>%s</p>" % x for x in d["veredito"]),
        "caixa_produto_topo": caixa(d, ' id="oferta"'),
        "caixa_produto_fim": caixa(d, ""),
        "pratica": "\n".join("        <li><strong>%s →</strong> %s</li>" % (a, b) for a, b in d["pratica"]),
        "video": video,
        "elogios": li(d["elogios"]),
        "reclamacoes": li(d["reclamacoes"]),
        "pros": li(d["pros"]),
        "contras": li(d["contras"]),
        "para_quem": li(d["para_quem"]),
        "nao_para_quem": li(d["nao_para_quem"]),
        "dicas": li(d["dicas"]),
        "ficha": "".join("<dt>%s</dt><dd>%s</dd>" % (a, b) for a, b in d["ficha"]),
        "faq": "\n".join("      <h3>%s</h3>\n      <p>%s</p>" % (q, a) for q, a in d["faq"]),
    })
    out = (AQUI / "modelo.html").read_text(encoding="utf-8")
    for k, val in campos.items():
        out = out.replace("{{%s}}" % k, str(val))
    assert "{{" not in out, "campo sem valor em " + arq.name
    (SITE / d["arquivo"]).write_text(out, encoding="utf-8")
    print("gerado:", d["arquivo"])


if __name__ == "__main__":
    for arq in sorted((AQUI / "dados").glob("*.json")):
        gerar(arq)
