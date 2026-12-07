# Dá para ganhar na Lotofácil com estatística? Análise de 3.847 concursos

**Resposta curta: não.** Com os 3.847 concursos (nº 1, de 29/09/2003, até o nº 3847, de 06/12/2026), nenhuma estratégia de escolha de dezenas transforma a Lotofácil num jogo lucrativo. Cada aposta simples de **R$ 3,50 devolve em média cerca de R$ 1,36 a R$ 1,47** em prêmios (39% a 42%). Ou seja, **você perde em média uns R$ 2 a cada aposta**. O melhor resultado encontrado, um pequeno desvio real nas frequências, sobe esse retorno para no máximo ~55% num cenário otimista, e o desvio sumiu nos concursos mais recentes.

Todos os números abaixo saem de [`analise.py`](analise.py); os valores exatos estão em [`resultados.json`](resultados.json).

---

## 1. Os dados

- Fonte: planilha oficial de resultados da Caixa enviada pelo Jarlisson ([`dados/Lotofacil_historico.xlsx`](dados/Lotofacil_historico.xlsx)), convertida para [`dados/lotofacil.csv`](dados/lotofacil.csv).
- Verificações: 3.847 concursos em sequência, sem buracos; 15 dezenas distintas entre 1 e 25 em todos.

## 2. Frequência das dezenas e teste qui-quadrado

Se o sorteio for perfeitamente justo, cada dezena sai em 60% dos concursos: **2.308 vezes esperadas**, com desvio-padrão natural de ±30.

![Frequência](graficos/frequencia.png)

| | Dezena | Vezes |
|---|---|---|
| Mais sorteada | 20 | 2.397 (+89) |
| Menos sorteada | 16 | 2.203 (−105) |

**Qui-quadrado de uniformidade** (ajustado para o fato de cada concurso ter exatamente 15 dezenas, 24 graus de liberdade): **χ² = 55,9, p = 0,0002**. Uma simulação com 2.000 históricos justos do mesmo tamanho confirma: nenhum deles ficou tão desigual.

**Isso é um achado real, mas pequeno e instável.** Olhando em blocos de 500 concursos:

![Uniformidade por bloco](graficos/uniformidade_por_bloco.png)

- O desvio vem quase todo de dois períodos: concursos 1–500 (2003–2010) e 2001–2500 (ago/2020 a abr/2022).
- Nos concursos 3001–3847 (jan/2024 em diante) o sorteio está perfeitamente compatível com o acaso (p = 0,79 e 0,85).
- As dezenas "quentes" da primeira metade da história tendem a continuar um pouco quentes na segunda (correlação de Spearman 0,49, p = 0,01).

Hipótese plausível (não verificável com estes dados): diferenças físicas de equipamento ou de jogos de bolas em certos períodos. A soma das dezenas sorteadas (média 195,1 contra 195,0 teórica, teste KS p = 0,53) não mostra nada de anormal.

**Pares de dezenas:** 46 dos 300 pares saem juntos com frequência fora do intervalo de 95%, contra 15 esperados. Isso é consequência do mesmo desequilíbrio individual (se a 20 e a 25 saem mais, o par 20-25 também sai mais), não um efeito novo.

## 3. Um concurso influencia o próximo?

**Não.** Três testes independentes:

1. **Repetição de dezenas do concurso anterior.** A teoria (distribuição hipergeométrica) diz que, em média, 9 das 15 dezenas se repetem. Observado: **8,97**. A distribuição inteira (quantas vezes repetiram 7, 8, 9, 10…) bate com a teoria (qui-quadrado p = 0,32).
2. **Autocorrelação de cada dezena com defasagens de 1 a 10 concursos (250 testes).** Só 8 ficaram fora da faixa de 95%; por puro acaso esperaríamos ~12,5. Teste de Ljung-Box por dezena: nenhuma com p < 0,05.
3. **Regressão logística** para prever se cada dezena sai no próximo concurso, usando: se saiu no último, frequência nos últimos 10/50/200 concursos, frequência histórica e atraso. Treinada nos concursos 200–1923 e testada nos 1923–3847:
   - **AUC = 0,504** (0,5 = moeda; 1,0 = previsão perfeita). Teste de permutação: p = 0,07.
   - Erro (log-loss) do modelo: 0,67300; erro de simplesmente chutar "60% para todas": 0,67301. **Diferença na 5ª casa decimal.**
   - O pouco sinal que existe vem da frequência de longo prazo (o desequilíbrio da seção 2), não de padrões entre concursos seguidos.

## 4. Backtest: dezenas quentes, frias, atrasadas, modelo vs. aleatório

Cada estratégia escolheu 15 dezenas **usando só os concursos anteriores** e "apostou" em todos os 1.924 concursos de 1924 a 3847. Comparação com 1.000 apostadores que escolhem ao acaso a cada concurso.

![Backtest](graficos/backtest.png)

| Estratégia | Média de acertos | p-valor vs. acaso | Concursos premiados (11+) |
|---|---|---|---|
| Quentes (histórico todo) | 9,074 | 0,008 | 11,5% |
| Regressão logística (top 15) | 9,038 | 0,17 | 10,7% |
| Aposta fixa 1–15 | 9,037 | 0,18 | 11,6% |
| Quentes (últimos 50) | 9,028 | 0,32 | 11,7% |
| Atrasadas | 9,020 | 0,48 | 11,5% |
| Quentes (últimos 200) | 9,013 | 0,64 | 10,9% |
| Frias (últimos 10) | 9,010 | 0,71 | 10,2% |
| Frias (últimos 200) | 8,993 | 0,79 | 10,2% |
| Repetir o último resultado | 8,985 | 0,59 | 10,7% |
| Frias (últimos 50) | 8,980 | 0,48 | 10,6% |
| Quentes (últimos 10) | 8,972 | 0,32 | 11,4% |
| **Aleatória** | **8,999** | — | **10,6%** |

Leitura:

- **"Frias", "atrasadas" e "repetir o último" não fazem nada.** É a falácia do apostador: o globo não tem memória.
- **"Quentes no histórico todo" foi a única que se destacou** (9,074 acertos contra 9,000), ou seja, aproveitou o desequilíbrio da seção 2. Mas: (a) testamos 11 estratégias, e com a correção para múltiplos testes o p-valor vira ~0,09; (b) nos concursos de 2024 para cá ela acertou 9,045, sem diferença significativa do acaso (p = 0,29).
- **Em dinheiro, todas perderam ~72–75% do que gastaram.** Cada estratégia gastaria R$ 6.734 (1.924 × R$ 3,50) e recebeu de R$ 1.650 a R$ 1.900. Nenhuma acertou 14 ou 15 em 1.924 tentativas (o esperado seria 0,09 vezes 14 pontos), por isso o retorno do backtest fica abaixo dos 39% teóricos: a maior parte do valor da aposta está nos prêmios raros.

## 5. Valor esperado de uma aposta (R$ 3,50, 15 dezenas)

Probabilidades exatas (combinações de 25 escolhe 15 = 3.268.760):

| Acertos | Chance | Prêmio usado | Contribuição p/ o valor esperado |
|---|---|---|---|
| 11 | 1 em 11,4 | R$ 7 (fixo) | R$ 0,61 |
| 12 | 1 em 59,9 | R$ 14 (fixo) | R$ 0,23 |
| 13 | 1 em 692 | R$ 35 (fixo) | R$ 0,05 |
| 14 | 1 em 21.792 | R$ 1.850 (mediana do último ano) | R$ 0,08 |
| 15 | 1 em 3.268.760 | R$ 1,22 milhão (mediana do último ano) | R$ 0,37 |
| **Total** | 1 em 9,4 ganha algo | | **R$ 1,36** |

- **Valor esperado: R$ 1,36 por aposta de R$ 3,50 → retorno de 39%, perda esperada de R$ 2,14.** Usando a média em vez da mediana dos prêmios (inclui concursos com prêmio maior): R$ 1,47, retorno de 42%.
- Conferência com dinheiro real: no último ano a Caixa pagou em prêmios **38%** do que arrecadou. Bate com a conta acima. O resto vai para repasses legais (seguridade, esporte, cultura etc.) e custeio.
- Para empatar, o prêmio de 15 pontos teria de ser de uns **R$ 8 milhões dividido com ninguém** em toda aposta, o que não acontece na Lotofácil.

### E se o desequilíbrio das dezenas fosse permanente?

Cenário propositalmente otimista: supor que as frequências da segunda metade do histórico são a "verdade" e continuam valendo, e apostar sempre nas 15 mais frequentes (1, 3, 4, 5, 9, 10, 11, 12, 13, 14, 15, 20, 22, 24, 25). Num modelo de sorteio ponderado calibrado por essas frequências:

- Média de acertos sobe de 9,00 para 9,14; chance de 15 pontos sobe de 1 em 3,27 milhões para 1 em 1,88 milhão.
- **Valor esperado: R$ 1,93 → retorno de 55%, ainda perdendo R$ 1,57 por aposta.**
- Esse é um teto dentro da amostra. Fora da amostra o ganho foi bem menor (seção 4) e nos dados recentes desapareceu.

## 6. Conclusão

| Pergunta | Resposta |
|---|---|
| O sorteio é perfeitamente uniforme? | No histórico todo, não (p = 0,0002). Mas o desvio aparece em períodos específicos e **sumiu desde 2024**. |
| Um concurso influencia o próximo? | Não. Repetições, autocorrelação e regressão dão resultado igual ao acaso. |
| Dezenas quentes/frias/atrasadas funcionam? | Não. A única com sinal ("quentes de longo prazo") ganha centésimos de acerto e não se manteve recentemente. |
| Existe vantagem explorável? | **Não.** Mesmo no cenário mais otimista, cada R$ 3,50 vira ~R$ 1,93. O normal é virar R$ 1,36. |
| Qual o valor esperado? | **R$ 1,36 a R$ 1,47 por aposta de R$ 3,50 (perda de ~60%).** |

O que a estatística consegue fazer de útil aqui é pouco: se você joga por diversão, escolher combinações **pouco populares** (evitar sequências, datas de aniversário, padrões no volante) não aumenta a chance de acertar, mas reduz a chance de dividir o prêmio grande se acertar. Isso melhora o valor esperado em centavos e não muda a conclusão: é entretenimento pago, não investimento.

## Como reproduzir

```bash
pip install -r lotofacil/requirements.txt
python lotofacil/analise.py
```

Para atualizar com novos concursos, substitua `dados/Lotofacil_historico.xlsx` pela planilha mais recente do site da Caixa e rode de novo. A semente aleatória é fixa, então o resultado é reprodutível.
