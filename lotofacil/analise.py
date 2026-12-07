"""
Análise estatística do histórico da Lotofácil.

Uso:
    python lotofacil/analise.py

Lê lotofacil/dados/Lotofacil_historico.xlsx, gera lotofacil/dados/lotofacil.csv,
os gráficos em lotofacil/graficos/ e imprime todos os números usados no RELATORIO.md
(também salvos em lotofacil/resultados.json).
"""
from __future__ import annotations

import json
from math import comb
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score

AQUI = Path(__file__).resolve().parent
DADOS = AQUI / "dados"
GRAF = AQUI / "graficos"
GRAF.mkdir(exist_ok=True)

SEED = 20261207
rng = np.random.default_rng(SEED)

N_DEZ, N_SORT = 25, 15
P = N_SORT / N_DEZ  # 0,6: chance de cada dezena sair em um concurso
PRECO = 3.50  # aposta simples de 15 dezenas (regra vigente em 2026)
PREMIO_FIXO = {11: 7.0, 12: 14.0, 13: 35.0}  # faixas fixas vigentes

AZUL, LARANJA, CINZA, TXT, TXT2 = "#257de0", "#f47230", "#9c9c9c", "#191919", "#666666"
plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": "#cccccc", "axes.labelcolor": TXT2,
    "xtick.color": TXT2, "ytick.color": TXT2, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": "#eeeeee",
    "axes.axisbelow": True, "figure.dpi": 130,
})

R: dict = {}


def moeda(s) -> float:
    if pd.isna(s):
        return np.nan
    if isinstance(s, (int, float)):
        return float(s)
    return float(str(s).replace("R$", "").replace(".", "").replace(",", ".").strip() or "nan")


# ---------------------------------------------------------------- dados
df = pd.read_excel(DADOS / "Lotofacil_historico.xlsx")
bolas = [f"Bola{i}" for i in range(1, 16)]
df = df.sort_values("Concurso").reset_index(drop=True)
for c in ["Rateio 15 acertos", "Rateio 14 acertos", "Rateio 13 acertos",
          "Rateio 12 acertos", "Rateio 11 acertos", "Arrecadacao Total"]:
    df[c] = df[c].map(moeda)
df["data"] = pd.to_datetime(df["Data Sorteio"], dayfirst=True)
df[["Concurso", "Data Sorteio"] + bolas + [c for c in df.columns if c.startswith(("Ganhadores", "Rateio"))]] \
    .to_csv(DADOS / "lotofacil.csv", index=False)

S = df[bolas].to_numpy(dtype=int)
assert (np.sort(S, axis=1) >= 1).all() and (S <= 25).all()
assert all(len(set(r)) == 15 for r in S), "concurso com dezena repetida"
assert (np.diff(df["Concurso"]) == 1).all(), "concursos faltando"
T = len(S)
X = np.zeros((T, N_DEZ), dtype=np.int8)  # X[t, d-1] = 1 se dezena d saiu no concurso t
for t, r in enumerate(S):
    X[t, r - 1] = 1
R["concursos"] = T
R["primeiro"] = f"{df['Concurso'].iloc[0]} ({df['Data Sorteio'].iloc[0]})"
R["ultimo"] = f"{df['Concurso'].iloc[-1]} ({df['Data Sorteio'].iloc[-1]})"


def sorteios_aleatorios(n: int) -> np.ndarray:
    """n sorteios uniformes (matriz indicadora n x 25)."""
    idx = np.argsort(rng.random((n, N_DEZ)), axis=1)[:, :N_SORT]
    m = np.zeros((n, N_DEZ), dtype=np.int8)
    np.put_along_axis(m, idx, 1, axis=1)
    return m


# ---------------------------------------------------------------- 1. frequência + qui-quadrado
freq = X.sum(0)
E = T * P
# Cada concurso sorteia exatamente 15 dezenas, então as contagens são correlacionadas.
# Covariância por concurso = 0,25·(I − J/25)  =>  Σ (O−E)² / (T·0,25) ~ χ² com 24 g.l.
chi = float(((freq - E) ** 2).sum() / (T * 0.25))
p_chi = float(stats.chi2.sf(chi, 24))
# Confirmação por Monte Carlo (2.000 históricos simulados do mesmo tamanho)
sims = []
for _ in range(2000):
    f = sorteios_aleatorios(T).sum(0)
    sims.append(((f - E) ** 2).sum() / (T * 0.25))
p_mc = float((np.array(sims) >= chi).mean())
R["frequencia"] = {int(d + 1): int(freq[d]) for d in range(N_DEZ)}
R["freq_esperada"] = E
R["freq_desvio_padrao_teorico"] = float(np.sqrt(T * P * (1 - P)))
R["mais_sorteada"] = [int(np.argmax(freq) + 1), int(freq.max())]
R["menos_sorteada"] = [int(np.argmin(freq) + 1), int(freq.min())]
R["qui2"] = {"estatistica": chi, "gl": 24, "p_valor": p_chi, "p_valor_monte_carlo": p_mc}

# Qui-quadrado também em cada metade do histórico (estabilidade)
meio = T // 2
for nome, sl in [("primeira_metade", slice(0, meio)), ("segunda_metade", slice(meio, T))]:
    f = X[sl].sum(0); n = X[sl].shape[0]
    c = float(((f - n * P) ** 2).sum() / (n * 0.25))
    R["qui2"][nome] = {"estatistica": c, "p_valor": float(stats.chi2.sf(c, 24))}
# As dezenas "quentes" da 1ª metade continuam quentes na 2ª? (correlação de Spearman)
rho, p_rho = stats.spearmanr(X[:meio].sum(0), X[meio:].sum(0))
R["persistencia_frequencia"] = {"spearman": float(rho), "p_valor": float(p_rho)}

# Pares de dezenas (300 pares): algum par sai junto mais do que deveria?
C = X.T.astype(int) @ X.astype(int)
iu = np.triu_indices(N_DEZ, 1)
pares = C[iu]
E_par = T * (15 * 14) / (25 * 24)
sd_par = np.sqrt(T * (15 * 14) / (25 * 24) * (1 - (15 * 14) / (25 * 24)))
z_par = (pares - E_par) / sd_par
R["pares"] = {"esperado": E_par, "z_max": float(np.abs(z_par).max()),
              "pares_|z|>1.96": int((np.abs(z_par) > 1.96).sum()), "total_pares": len(pares),
              "esperado_|z|>1.96_por_acaso": 0.05 * len(pares)}

# Soma das dezenas vs distribuição teórica (simulada)
soma = S.sum(1)
soma_sim = (sorteios_aleatorios(200_000) * np.arange(1, 26)).sum(1)
ks = stats.ks_2samp(soma, soma_sim)
R["soma"] = {"media_real": float(soma.mean()), "media_teorica": 195.0,
             "ks_p_valor": float(ks.pvalue)}

fig, ax = plt.subplots(figsize=(9, 3.8))
sd = np.sqrt(T * P * (1 - P))
ax.axhspan(E - 2 * sd, E + 2 * sd, color="#e8e8e8", zorder=0, label="faixa esperada só por acaso (±2 desvios)")
ax.bar(np.arange(1, 26), freq, color=AZUL, width=0.7)
ax.axhline(E, color=TXT2, lw=1, ls="--", label=f"esperado = {E:.0f}")
ax.set_ylim(E - 6 * sd, E + 6 * sd)
ax.set_xticks(range(1, 26)); ax.set_xlabel("Dezena"); ax.set_ylabel("Vezes sorteada")
ax.set_title(f"Frequência de cada dezena em {T} concursos (qui-quadrado p = {p_chi:.4f})",
             loc="left", color=TXT, fontsize=11)
ax.legend(frameon=False, loc="upper right", fontsize=8)
fig.tight_layout(); fig.savefig(GRAF / "frequencia.png"); plt.close(fig)

# Qui-quadrado em blocos de 500 concursos: o viés é constante ou aparece só em alguns períodos?
blocos = []
for a0 in range(0, T, 500):
    f = X[a0:a0 + 500].sum(0); n = len(X[a0:a0 + 500])
    c = float(((f - n * P) ** 2).sum() / (n * 0.25))
    blocos.append({"concursos": f"{a0 + 1}-{a0 + n}", "qui2": c, "p_valor": float(stats.chi2.sf(c, 24)),
                   "top5": [int(v) for v in np.argsort(-f)[:5] + 1]})
R["qui2_blocos_500"] = blocos

fig, ax = plt.subplots(figsize=(8.5, 3.4))
ax.bar(range(len(blocos)), [-np.log10(b["p_valor"]) for b in blocos], color=AZUL, width=0.6)
ax.axhline(-np.log10(0.05), color=LARANJA, lw=1.2, ls="--", label="p = 0,05")
ax.axhline(-np.log10(0.05 / len(blocos)), color=TXT2, lw=1, ls=":", label=f"p = 0,05/{len(blocos)} (corrigido p/ {len(blocos)} testes)")
ax.set_xticks(range(len(blocos))); ax.set_xticklabels([b["concursos"] for b in blocos], fontsize=8)
ax.set_ylabel("−log10(p)  (maior = menos uniforme)"); ax.set_xlabel("Bloco de concursos")
ax.set_title("Desvio da uniformidade por período: aparece em alguns blocos e some", loc="left", color=TXT, fontsize=11)
ax.set_ylim(0, 3.4)
ax.legend(frameon=False, fontsize=8, loc="upper right", ncol=2)
fig.tight_layout(); fig.savefig(GRAF / "uniformidade_por_bloco.png"); plt.close(fig)

# ---------------------------------------------------------------- 2. dependência entre concursos
# 2a. Quantas dezenas se repetem do concurso anterior? Teórico: hipergeométrica(25, 15, 15), média 9.
rep = (X[1:] & X[:-1]).sum(1)
k = np.arange(5, 16)
p_teo = stats.hypergeom.pmf(k, 25, 15, 15)
obs = np.array([(rep == v).sum() for v in k])
# junta caudas com esperado < 5
esp = p_teo / p_teo.sum() * len(rep)
mask_lo = k <= 6; mask_hi = k >= 12
o2 = np.r_[obs[mask_lo].sum(), obs[~mask_lo & ~mask_hi], obs[mask_hi].sum()]
e2 = np.r_[esp[mask_lo].sum(), esp[~mask_lo & ~mask_hi], esp[mask_hi].sum()]
c_rep = stats.chisquare(o2, e2)
R["repeticao"] = {"media_real": float(rep.mean()), "media_teorica": 9.0,
                  "qui2_p_valor": float(c_rep.pvalue),
                  "dist_real": {int(a): int(b) for a, b in zip(k, obs)},
                  "dist_teorica": {int(a): round(float(b), 1) for a, b in zip(k, esp)}}

# 2b. Autocorrelação de cada dezena, defasagens 1..10 (250 testes)
lim = 1.96 / np.sqrt(T)
ac = np.zeros((N_DEZ, 10))
for d in range(N_DEZ):
    x = X[:, d] - X[:, d].mean()
    for L in range(1, 11):
        ac[d, L - 1] = (x[L:] * x[:-L]).sum() / (x * x).sum()
# Ljung–Box conjunto por dezena
lb_p = []
for d in range(N_DEZ):
    q = T * (T + 2) * (ac[d] ** 2 / (T - np.arange(1, 11))).sum()
    lb_p.append(stats.chi2.sf(q, 10))
lb_p = np.array(lb_p)
# Nota: as 25 séries não são independentes (soma fixa = 15), mas o teste por dezena é válido.
R["autocorrelacao"] = {"limite_95": float(lim), "max_abs": float(np.abs(ac).max()),
                       "fora_do_limite": int((np.abs(ac) > lim).sum()), "testes": 250,
                       "esperado_fora_por_acaso": 12.5,
                       "ljung_box_menor_p": float(lb_p.min()),
                       "ljung_box_p<0.05": int((lb_p < 0.05).sum()),
                       "ljung_box_menor_p_bonferroni": float(min(1, lb_p.min() * 25))}

# 2c. Regressão logística: prever se a dezena sai no próximo concurso
def atributos(X: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Para cada (t, dezena), atributos calculados só com concursos < t."""
    T = len(X)
    cs = np.vstack([np.zeros((1, N_DEZ)), np.cumsum(X, 0)])
    feats, alvo, tt = [], [], []
    atraso = np.zeros(N_DEZ)
    for t in range(1, T):
        atraso = np.where(X[t - 1] == 1, 0, atraso + 1)
        if t < 200:
            continue
        f_prev = X[t - 1]
        f10 = (cs[t] - cs[t - 10]) / 10
        f50 = (cs[t] - cs[t - 50]) / 50
        f200 = (cs[t] - cs[t - 200]) / 200
        fall = cs[t] / t
        feats.append(np.c_[f_prev, f10, f50, f200, fall, np.minimum(atraso, 10)])
        alvo.append(X[t]); tt.append(np.full(N_DEZ, t))
    return np.vstack(feats), np.concatenate(alvo), np.concatenate(tt)


F, y, tt = atributos(X)
corte = int(T * 0.5)
tr, te = tt < corte, tt >= corte
modelo = LogisticRegression(max_iter=1000).fit(F[tr], y[tr])
pr = modelo.predict_proba(F[te])[:, 1]
base = np.full(te.sum(), y[tr].mean())
R["regressao_logistica"] = {
    "atributos": ["saiu_no_anterior", "freq_10", "freq_50", "freq_200", "freq_total", "atraso"],
    "coeficientes": [float(c) for c in modelo.coef_[0]],
    "treino_concursos": f"200 a {corte}", "teste_concursos": f"{corte} a {T}",
    "auc_teste": float(roc_auc_score(y[te], pr)),
    "logloss_modelo": float(log_loss(y[te], pr)),
    "logloss_chute_constante_0.6": float(log_loss(y[te], base)),
}
# p-valor da AUC por permutação dos rótulos dentro de cada concurso (mantém 15 por concurso)
yte, tte = y[te].reshape(-1, N_DEZ), None
prm = pr.reshape(-1, N_DEZ)
auc_obs = R["regressao_logistica"]["auc_teste"]
aucs = []
for _ in range(300):
    yp = np.take_along_axis(yte, np.argsort(rng.random(yte.shape), 1), 1)
    aucs.append(roc_auc_score(yp.ravel(), prm.ravel()))
R["regressao_logistica"]["auc_p_valor_permutacao"] = float((np.array(aucs) >= auc_obs).mean())

# ---------------------------------------------------------------- 3. backtest de estratégias
# Período de teste = mesma 2ª metade usada na regressão (fora da amostra).
ini = corte
cs = np.vstack([np.zeros((1, N_DEZ)), np.cumsum(X, 0)])
atraso_hist = np.zeros((T, N_DEZ))
a = np.zeros(N_DEZ)
for t in range(1, T):
    a = np.where(X[t - 1] == 1, 0, a + 1)
    atraso_hist[t] = a


def top15(score: np.ndarray) -> np.ndarray:
    """15 dezenas com maior score; empates desfeitos ao acaso."""
    return np.argsort(-(score + rng.random(N_DEZ) * 1e-9))[:N_SORT]


def janela(t, w):
    return cs[t] - cs[max(0, t - w)]


estrategias = {
    "Quentes (últimos 10)": lambda t: top15(janela(t, 10)),
    "Quentes (últimos 50)": lambda t: top15(janela(t, 50)),
    "Quentes (últimos 200)": lambda t: top15(janela(t, 200)),
    "Quentes (histórico todo)": lambda t: top15(cs[t]),
    "Frias (últimos 10)": lambda t: top15(-janela(t, 10)),
    "Frias (últimos 50)": lambda t: top15(-janela(t, 50)),
    "Frias (últimos 200)": lambda t: top15(-janela(t, 200)),
    "Atrasadas (mais tempo sem sair)": lambda t: top15(atraso_hist[t]),
    "Repetir o último resultado": lambda t: np.flatnonzero(X[t - 1]),
    "Regressão logística (top 15)": None,
    "Aposta fixa 1–15": lambda t: np.arange(15),
}
F_t = {int(t): F[tt == t] for t in np.unique(tt[te])}

# Valores de prêmio p/ 14 e 15: mediana do último ano (regras atuais), em R$
ult = df.tail(365)
v14 = float(ult["Rateio 14 acertos"].median())
v15 = float(ult["Rateio 15 acertos"][ult["Ganhadores 15 acertos"] > 0].median())
TAB = {11: 7.0, 12: 14.0, 13: 35.0, 14: v14, 15: v15}
R["premios_usados"] = TAB


def premio(h):
    return np.vectorize(lambda x: TAB.get(int(x), 0.0))(h)


res = {}
n_te = T - ini
for nome, fn in estrategias.items():
    acertos = np.empty(n_te, dtype=int)
    for i, t in enumerate(range(ini, T)):
        if fn is None:
            esc = top15(modelo.predict_proba(F_t[t])[:, 1])
        else:
            esc = fn(t)
        acertos[i] = X[t, esc].sum()
    res[nome] = acertos

# Referência: 1.000 apostadores aleatórios por concurso
n_alea = 1000
ac_alea = np.zeros((n_alea, n_te), dtype=int)
for i, t in enumerate(range(ini, T)):
    bil = sorteios_aleatorios(n_alea)
    ac_alea[:, i] = (bil & X[t]).sum(1)
med_alea = ac_alea.mean(1)  # média de acertos de cada apostador aleatório
var_h = 15 * P * (1 - P) * (10 / 24)  # variância hipergeométrica = 1,5
se = np.sqrt(var_h / n_te)

bt = {}
for nome, h in list(res.items()) + [("Aleatória (média de 1.000 apostadores)", None)]:
    if h is None:
        m = float(ac_alea.mean()); ganho = float(premio(ac_alea).sum(1).mean()); pct = float(np.mean(ac_alea >= 11))
        z = 0.0; pv = 1.0; perc = 50.0
    else:
        m = float(h.mean()); ganho = float(premio(h).sum()); pct = float(np.mean(h >= 11))
        z = (m - 9) / se; pv = float(2 * stats.norm.sf(abs(z)))
        perc = float((med_alea < m).mean() * 100)
    custo = PRECO * n_te
    bt[nome] = {"media_acertos": m, "z": z, "p_valor": pv, "percentil_vs_aleatorios": perc,
                "pct_concursos_premiados": pct, "gasto": custo, "premios": ganho,
                "retorno_pct": 100 * ganho / custo,
                "dist": {int(v): int((h == v).sum()) if h is not None else None for v in range(11, 16)}}
R["backtest"] = {"concursos_testados": n_te, "de": int(df["Concurso"].iloc[ini]),
                 "ate": int(df["Concurso"].iloc[-1]), "erro_padrao_media": float(se),
                 "estrategias": bt,
                 "aleatorios_retorno_pct_p5_p50_p95": [float(x) for x in np.percentile(
                     100 * premio(ac_alea).sum(1) / (PRECO * n_te), [5, 50, 95])]}

nomes = [n for n in bt if not n.startswith("Aleatória")]
ordem = sorted(nomes, key=lambda n: bt[n]["media_acertos"])
fig, ax = plt.subplots(figsize=(8.5, 5))
lo, hi = np.percentile(med_alea, [2.5, 97.5])
ax.axvspan(lo, hi, color="#e8e8e8", label="95% dos apostadores aleatórios")
ax.axvline(9, color=TXT2, lw=1, ls="--", label="esperado por acaso = 9,00")
ys = np.arange(len(ordem))
ax.hlines(ys, 9, [bt[n]["media_acertos"] for n in ordem], color=AZUL, lw=2)
ax.plot([bt[n]["media_acertos"] for n in ordem], ys, "o", color=AZUL, ms=8)
ax.set_yticks(ys); ax.set_yticklabels(ordem)
ax.set_xlabel(f"Média de acertos por concurso ({n_te} concursos fora da amostra)")
ax.set_title("Diferenças de centésimos de acerto: quase tudo dentro da faixa do acaso", loc="left", color=TXT, fontsize=11)
ax.legend(frameon=False, loc="lower right", fontsize=8)
w = max(abs(lo - 9), abs(hi - 9), *(abs(bt[n]["media_acertos"] - 9) for n in ordem)) * 1.6
ax.set_xlim(9 - w, 9 + w)
fig.tight_layout(); fig.savefig(GRAF / "backtest.png"); plt.close(fig)

# ---------------------------------------------------------------- 4. valor esperado
tot = comb(25, 15)
probs = {kk: comb(15, kk) * comb(10, 15 - kk) / tot for kk in range(11, 16)}
ev = {}
for rotulo, v14_, v15_ in [
    ("mediana último ano", v14, v15),
    ("média último ano", float(ult["Rateio 14 acertos"].mean()),
     float(ult["Rateio 15 acertos"][ult["Ganhadores 15 acertos"] > 0].mean())),
]:
    tab = {11: 7.0, 12: 14.0, 13: 35.0, 14: v14_, 15: v15_}
    e = sum(probs[kk] * tab[kk] for kk in tab)
    ev[rotulo] = {"premios": tab, "valor_esperado": e, "retorno_pct": 100 * e / PRECO,
                  "perda_esperada_por_aposta": PRECO - e,
                  "contribuicao": {kk: probs[kk] * tab[kk] for kk in tab}}
R["valor_esperado"] = {"probabilidades": {kk: {"p": probs[kk], "1_em": 1 / probs[kk]} for kk in probs},
                       "p_algum_premio": sum(probs.values()), "preco": PRECO, "cenarios": ev}
# Quanto da arrecadação volta em prêmios (último ano)?
pago = sum(ult[f"Ganhadores {kk} acertos"].astype(float) * ult[f"Rateio {kk} acertos"] for kk in range(11, 16))
R["payout_real_ultimo_ano_pct"] = float(100 * pago.sum() / ult["Arrecadacao Total"].sum())


# ---------------------------------------------------------------- 5. teto otimista para o viés
# Suponha (com otimismo exagerado) que a 2ª metade inteira revela a "verdadeira" chance de cada
# dezena e que ela continuará igual. Modelo: sorteio sucessivo ponderado, pesos calibrados para
# reproduzir as frequências observadas. Calcula o valor esperado da aposta nas 15 dezenas mais
# frequentes. É um TETO dentro da amostra; fora da amostra o ganho foi bem menor (backtest).
alvo = X[meio:].mean(0)


def sorteio_ponderado(w, n):
    g = -np.log(rng.random((n, N_DEZ))) / w
    idx = np.argsort(g, 1)[:, :N_SORT]
    m = np.zeros((n, N_DEZ), dtype=np.int8); np.put_along_axis(m, idx, 1, 1)
    return m


w = np.ones(N_DEZ)
for _ in range(30):
    w *= alvo / sorteio_ponderado(w, 200_000).mean(0)
w /= w.sum()
quente = np.argsort(-alvo)[:N_SORT]


def p_conjunto(conj, w):
    """P(o sorteio ponderado ser exatamente 'conj'), por programação dinâmica nos subconjuntos."""
    ws = w[conj]; W = w.sum(); k = len(conj)
    f = np.zeros(1 << k); f[0] = 1.0; soma_w = np.zeros(1 << k)
    for A in range(1, 1 << k):
        lo = A & -A; soma_w[A] = soma_w[A ^ lo] + ws[lo.bit_length() - 1]
    for A in range(1, 1 << k):
        s_, B = 0.0, A
        while B:
            lo = B & -B; i = lo.bit_length() - 1; B ^= lo
            s_ += f[A ^ lo] * ws[i] / (W - soma_w[A ^ lo])
        f[A] = s_
    return f[-1]


h = sorteio_ponderado(w, 1_000_000)[:, quente].sum(1)
p15q = p_conjunto(quente, w)
pk = {kk: float((h == kk).mean()) for kk in range(11, 15)}; pk[15] = float(p15q)
evq = sum(pk[kk] * TAB[kk] for kk in TAB)
R["teto_vies"] = {"dezenas": sorted(int(d + 1) for d in quente), "media_acertos": float(h.mean()),
                  "p15_1_em": 1 / p15q, "valor_esperado": evq, "retorno_pct": 100 * evq / PRECO,
                  "perda_esperada": PRECO - evq}

# Backtest só dos concursos mais recentes (3001 em diante) para a estratégia que se destacou
rec = df["Concurso"].to_numpy() >= 3001
h_rec = res["Quentes (histórico todo)"][rec[ini:]]
R["quentes_historico_recente"] = {"concursos": int(rec.sum()), "media_acertos": float(h_rec.mean()),
                                  "p_valor": float(2 * stats.norm.sf(abs(h_rec.mean() - 9) / np.sqrt(1.5 / len(h_rec))))}

(AQUI / "resultados.json").write_text(json.dumps(R, ensure_ascii=False, indent=2, default=float))
print(json.dumps(R, ensure_ascii=False, indent=1, default=float))
