#!/usr/bin/env python3
"""Localizador de skills (construído do zero, sem dependências).

Lê os SKILL.md disponíveis na máquina, monta um índice com nome + descrição
e indica qual skill serve para uma tarefa escrita em português ou inglês.

Uso:
  python3 achar_skill.py "quero transformar uma planilha em gráfico"
  python3 achar_skill.py --listar
  python3 achar_skill.py --json "tarefa"
  python3 achar_skill.py --pastas /outra/pasta "tarefa"
"""
import argparse, json, math, os, re, sys, unicodedata
from pathlib import Path

HOME = Path.home()
# Ordem = prioridade quando a mesma skill aparece em dois lugares.
PASTAS_PADRAO = [
    Path.cwd() / ".claude" / "skills",          # skills do projeto (as nossas)
    HOME / ".claude" / "skills",                # skills pessoais e as sincronizadas da conta
    HOME / ".claude" / "plugins",               # skills de plugins já instalados
    Path("/mnt/skills"),                        # skills da nuvem do Claude
]

STOP = set("""a o as os um uma uns umas de da do das dos em no na nos nas por para pra pro com sem
e ou que se eu me meu minha voce você ele ela isso esse essa este esta aqui ali la lá
quero queria preciso precisa gostaria fazer faz faça fazendo ser estar ter tem como qual quais
mais menos muito pouco todo toda todos todas cada sobre entre ate até ao aos à às
the a an of to in on for with and or is are be this that it its by from as at use when user
claude any not only into your you their them""".split())

# Português -> termos que aparecem nas descrições (quase todas em inglês).
SINONIMOS = {
    "planilha": "spreadsheet xlsx excel csv sheet", "planilhas": "spreadsheet xlsx excel csv",
    "excel": "xlsx spreadsheet", "grafico": "chart graph plot visualization", "graficos": "chart graph plot",
    "apresentacao": "presentation slides deck pptx", "slides": "presentation deck pptx",
    "documento": "document doc docx", "word": "docx document", "pdf": "pdf",
    "contrato": "contract agreement legal", "curriculo": "resume cv document", "carta": "letter document",
    "video": "video clip", "narracao": "voiceover speech narration audio", "voz": "voice speech audio",
    "navegador": "browser chrome web page", "site": "website web page browser", "pagina": "page web website",
    "clicar": "click browser", "formulario": "form fill", "preencher": "fill form",
    "email": "email gmail mail inbox", "e-mail": "email gmail mail", "rascunho": "draft email",
    "agenda": "calendar schedule", "reuniao": "meeting calendar", "calendario": "calendar",
    "design": "design visual ui frontend", "visual": "design visual", "interface": "ui frontend design",
    "arte": "art design canvas", "imagem": "image picture", "foto": "photo image",
    "pesquisa": "research search", "pesquisar": "research search", "relatorio": "report",
    "plano": "plan planning", "planejamento": "plan planning", "revisar": "review", "revisao": "review",
    "codigo": "code", "bug": "bug fix debug", "teste": "test", "testes": "tests test",
    "memoria": "memory", "lembrar": "memory remember", "skill": "skill", "criar": "create creator build make", "nova": "new", "novo": "new",
    "construir": "build create", "widget": "widget", "celular": "mobile android iphone",
    "despesa": "expense reimbursement", "despesas": "expenses", "reembolso": "reimbursement",
    "financeiro": "financial finance", "calculo": "calculator financial", "evento": "event planning",
    "anuncio": "ads advertising", "anuncios": "ads advertising", "vendas": "sales", "estoque": "inventory stock",
    "cobranca": "invoice", "fatura": "invoice", "nota": "invoice note", "folha": "payroll",
    "arquivo": "file", "arquivos": "files", "ler": "read reading", "extrair": "extract",
    "tela": "screen desktop computer", "computador": "computer desktop", "aplicativo": "app",
    "hospedagem": "hosting hostinger", "dominio": "domain", "wordpress": "wordpress",
    "perguntas": "questions interview", "interrogar": "questions review plan", "falhas": "gaps risks",
}

def sem_acento(t):
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")

def tokens(texto, expandir=False):
    t = sem_acento(texto.lower())
    palavras = re.findall(r"[a-z0-9][a-z0-9\-]+", t)
    saida = []
    for p in palavras:
        if p in STOP or len(p) < 2:
            continue
        saida.append(raiz(p))
        if expandir and p in SINONIMOS:
            saida += [raiz(s) for s in SINONIMOS[p].split()]
    return saida

def raiz(p):
    # Stemming mínimo (pt/en) só para casar plural/verbo comum.
    for suf in ("ings", "ing", "oes", "aes", "s"):
        if len(p) > 4 and p.endswith(suf):
            return p[: -len(suf)]
    return p

def ler_skill(arq: Path):
    try:
        txt = arq.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None
    nome, desc = arq.parent.name, ""
    m = re.match(r"^---\s*\n(.*?)\n---", txt, re.S)
    if m:
        fm = m.group(1)
        mn = re.search(r"^name:\s*(.+)$", fm, re.M)
        md = re.search(r"^description:\s*(.+?)(?=^\w[\w-]*:|\Z)", fm, re.M | re.S)
        if mn: nome = mn.group(1).strip().strip("'\"")
        if md: desc = " ".join(md.group(1).split()).strip("'\" >|")
    titulos = " ".join(re.findall(r"^#+\s*(.+)$", txt, re.M)[:15])
    return {"nome": nome, "descricao": desc, "titulos": titulos, "caminho": str(arq)}

def indexar(pastas):
    vistos, itens = set(), []
    for base in pastas:
        if not base.exists():
            continue
        for arq in sorted(base.rglob("SKILL.md")):
            s = ler_skill(arq)
            if not s or s["nome"] in vistos:
                continue
            vistos.add(s["nome"])
            itens.append(s)
    return itens

def ranquear(itens, consulta, n=5):
    q = tokens(consulta, expandir=True)
    if not q or not itens:
        return []
    docs = []
    for s in itens:
        # nome pesa 3x, descrição 1x, títulos 0.5x (repetindo tokens)
        d = tokens(s["nome"].replace("-", " ")) * 3 + tokens(s["descricao"]) + tokens(s["titulos"])[:20]
        docs.append(d)
    N = len(docs); media = sum(map(len, docs)) / N
    df = {}
    for d in docs:
        for t in set(d):
            df[t] = df.get(t, 0) + 1
    res = []
    for s, d in zip(itens, docs):
        score, casou = 0.0, []
        for t in set(q):
            f = d.count(t)
            if not f:
                continue
            idf = math.log(1 + (N - df[t] + 0.5) / (df[t] + 0.5))
            score += idf * f * 2.2 / (f + 1.2 * (0.25 + 0.75 * len(d) / media))
            casou.append(t)
        nome_t = set(tokens(s["nome"].replace("-", " ")))
        if nome_t and score > 0:
            # bônus: quanto do NOME da skill a tarefa cobre
            score += 3.0 * len(nome_t & set(q)) / len(nome_t)
        if score > 0:
            res.append({**s, "pontos": round(score, 2), "casou": sorted(casou)})
    res.sort(key=lambda r: -r["pontos"])
    return res[:n]

LIMIAR = 3.0  # abaixo disso a indicação é fraca

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tarefa", nargs="*")
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--pastas", nargs="*", default=None)
    ap.add_argument("-n", type=int, default=5)
    a = ap.parse_args()
    pastas = [Path(p) for p in a.pastas] if a.pastas else PASTAS_PADRAO
    itens = indexar(pastas)
    if a.listar:
        for s in itens:
            print(f"- {s['nome']}: {s['descricao'][:110]}  [{s['caminho']}]")
        print(f"\n{len(itens)} skills indexadas.")
        return
    consulta = " ".join(a.tarefa).strip()
    if not consulta:
        ap.error("descreva a tarefa")
    res = ranquear(itens, consulta, a.n)
    forte = bool(res) and res[0]["pontos"] >= LIMIAR
    if a.json:
        print(json.dumps({"tarefa": consulta, "indicacao_forte": forte, "resultados": res}, ensure_ascii=False, indent=2))
        return
    print(f"Tarefa: {consulta}\n({len(itens)} skills indexadas)\n")
    if not res:
        print("Nenhuma skill casou com a tarefa.")
    for i, r in enumerate(res, 1):
        print(f"{i}. {r['nome']}  ({r['pontos']} pts; casou: {', '.join(r['casou'])})")
        print(f"   {r['descricao'][:160]}")
        print(f"   {r['caminho']}")
    if not forte:
        print("\nIndicação fraca: nenhuma skill cobre bem a tarefa. Siga a praxe: estudar")
        print("referências no GitHub (só estudo, sem instalar) e construir a nossa do zero.")

if __name__ == "__main__":
    main()
