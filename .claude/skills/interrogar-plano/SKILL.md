---
name: interrogar-plano
description: Interrogador de planos. Use quando o Jarlisson pedir para "interrogar", "testar", "achar furos", "me encher de perguntas" ou "deixar perfeito" um plano, projeto, lançamento, campanha ou piloto, antes de executar. Faz rodadas de perguntas até não sobrar buraco e entrega o plano corrigido.
---

# Interrogar plano

Faz perguntas até o plano não ter mais buraco. Construída do zero.
A ideia de ter um "revisor sem contexto" foi estudada em referências públicas,
mas o método e o texto abaixo são nossos.

## Entrada

Um plano em texto (arquivo, doc ou mensagem). Se não houver plano escrito,
peça um resumo de 5 linhas: objetivo, prazo, orçamento, quem faz, como saber se deu certo.

## Rodada 0: mapa do plano

Antes de perguntar, escreva para você mesmo, em até 10 linhas:
objetivo, entregas, prazo, orçamento, pessoas, dependências externas, critério de sucesso.
Cada item que **não está no plano** já é um buraco.

## Rodadas de perguntas

Passe pelas 10 lentes abaixo. Para cada lente, faça só as perguntas que o plano
ainda **não** responde. Não pergunte o que já está escrito.

1. **Objetivo e sucesso**: qual número prova que deu certo? Em que data se mede?
2. **Escopo**: o que fica de fora desta versão? O que é "pronto"?
3. **Prazo**: qual é o caminho crítico? O que acontece se a etapa X atrasar uma semana?
4. **Dinheiro**: custo fixo e variável por mês, teto, quem paga, onde é lançado.
5. **Dependências externas**: fornecedor, plataforma, aprovação de terceiros
   (Meta, banco, prefeitura...). Qual é o plano B se uma delas falhar ou demorar?
6. **Pessoas**: quem faz cada etapa, quem aprova, quem cobre férias/doença.
7. **Cliente / usuário**: quem usa, qual é a pior experiência possível, como reclama.
8. **Risco e segurança**: dados pessoais (LGPD), golpe, manipulação, senha, dinheiro
   saindo sem aprovação, o que acontece se a ferramenta errar em público.
9. **Operação do dia a dia**: quem monitora, com que frequência, o que fazer quando cai.
10. **Saída**: como desligar ou voltar atrás sem prejuízo; o que se perde.

Regras das perguntas:
- No máximo **5 perguntas por rodada**, numeradas, uma linha cada.
- Cada pergunta vem com **uma resposta recomendada** ("Sugestão: ..."), para o
  Jarlisson poder responder só "ok" ou corrigir.
- Ordene pela gravidade: o que pode **parar** o plano primeiro.
- Depois de cada resposta, atualize o mapa e passe para a próxima rodada.

## Revisor sem contexto (obrigatório no fim)

Quando as rodadas acabarem, faça uma leitura **só do documento**, como alguém que
nunca viu a conversa:
- se a ferramenta de subagente estiver disponível e o usuário permitir, entregue
  ao subagente apenas o texto do plano com a pergunta "o que falta para alguém de
  fora executar isto sem perguntar nada?";
- sem subagente: releia o arquivo do zero e marque toda frase que só faz sentido
  para quem estava na conversa ("como combinamos", "aquele fornecedor", siglas).

## Classificação dos buracos

| Gravidade | Critério |
|---|---|
| **Alta** | Pode parar o plano, gerar prejuízo, multa ou expor cliente |
| **Média** | Atrasa ou encarece, mas tem contorno |
| **Baixa** | Clareza, organização, detalhe |

O interrogatório **termina** quando não há buraco Alto nem Médio aberto
(ou o Jarlisson aceitou o risco por escrito).

## Saída

1. Tabela de buracos: `# | lente | buraco | gravidade | correção proposta | status`.
2. O plano corrigido (ou só as seções alteradas), pronto para salvar.
3. Uma linha final: "Plano pronto para executar" ou "Falta resolver: ...".
