---
name: revisar-design
description: Revisão de design de site. Use quando o Jarlisson pedir para revisar o visual de uma página, "tirar a cara de site feito por IA", deixar o site mais profissional ou humano, ou avaliar o design do Achadinhos, da Verde Norte ou de qualquer página. Aponta os sinais de template/IA e como corrigir.
---

# Revisar design

Olha uma página e aponta o que tem cara de site feito por IA, com a correção.
Construída do zero; a lista de sinais é nossa, a partir de estudo de referências públicas.

## Passo a passo

1. **Análise automática** (HTML + CSS do mesmo domínio):
   ```bash
   python3 .claude/skills/revisar-design/scripts/revisar_design.py <URL ou arquivo.html> --saida relatorio.md
   ```
   Para arquivo local com CSS separado: `--css estilo.css`.
2. **Olhar a página de verdade.** O script não vê o que o JavaScript monta. Tire prints
   com a skill `robo-navegador`:
   ```bash
   node .claude/skills/robo-navegador/scripts/robo.js --abrir <URL> --print desk.png
   node .claude/skills/robo-navegador/scripts/robo.js --abrir <URL> --print cel.png --celular
   ```
   Abra os prints e confira a lista visual abaixo.
3. **Junte tudo num relatório** com no máximo 10 mudanças, da mais importante para a menor,
   cada uma com: o que mudar, onde (seletor ou trecho), e o antes/depois em uma linha.
4. Não altere o site sem o Jarlisson aprovar. Se ele aprovar, mude no código do site e
   rode a análise de novo para mostrar a nota subindo.

## Sinais de "cara de IA" (lista visual)

- Emoji em menu, botão, título e selo. Ícone que não é de um conjunto só.
- Gradiente roxo/azul, brilhos, "vidro" (blur), bolinhas decorativas.
- Mascote ou ilustração genérica que não tem relação com o produto.
- Três selos iguais lado a lado ("⭐ Nota alta · 📦 Mais vendidos · 💸 ...") sem número.
- Texto genérico: "escolhidos a dedo", "experiência única", "solução completa".
- Tudo centralizado, tudo com sombra, tudo com canto muito redondo.
- Fonte padrão do sistema em tudo, sem uma fonte de título com personalidade.
- Travessão longo (—) espalhado no texto.
- Mistura de assuntos no topo (ex.: serviços para empresas na loja de consumo).

## O que dá cara de humano

- Fatos e números do próprio negócio ("testamos 14 air fryers, ficaram 3").
- Foto real (do produto, da loja, de quem escolhe) em vez de ilustração.
- Uma cor de marca forte e poucas cores de apoio; um raio de canto; um tipo de ícone.
- Hierarquia clara: um título grande, um botão principal por tela.
