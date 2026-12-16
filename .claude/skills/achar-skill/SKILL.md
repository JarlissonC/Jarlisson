---
name: achar-skill
description: Localizador de skills. Use quando o Jarlisson descrever uma tarefa e perguntar qual skill usar, "tem skill para isso?", "qual ferramenta resolve", ou antes de começar uma atividade nova ou repetitiva, para achar a skill certa ou decidir construir uma nossa do zero.
---

# Achar skill

Indica qual skill serve para uma tarefa descrita em português (ou inglês).
Construída do zero; não usa nem instala nenhum localizador pronto.

## Passo a passo

1. Rode o índice com a tarefa nas palavras do usuário:
   ```bash
   python3 .claude/skills/achar-skill/scripts/achar_skill.py "<tarefa>"
   ```
   - `--listar` mostra todas as skills indexadas.
   - `--json` dá a saída estruturada.
   - `--pastas <dir> ...` troca as pastas lidas (padrão: `.claude/skills` do projeto,
     `~/.claude/skills`, `~/.claude/plugins`, `/mnt/skills`).
2. Leia os 3 primeiros resultados. O script só faz a triagem por palavras;
   **quem decide é você**: abra o `SKILL.md` do 1º colocado e confira se ele
   cobre mesmo a tarefa (formato, ferramenta, limites).
3. Responda em uma linha: qual skill, por quê, e como chamar.
4. Se o script disser "Indicação fraca" ou nenhuma skill cobrir de verdade,
   siga a **praxe do Jarlisson**:
   - pesquisar no GitHub se existe skill para aquilo, **só para estudo**
     (`gh api -X GET search/repositories -f q='<termos> claude skill'`);
   - estudar a fundo o que ela faz e os riscos (licença, credenciais, rede);
   - propor a nossa versão do zero e esperar aprovação antes de construir.
   Nunca instalar, clonar ou copiar o código da referência.

## Como funciona o índice

- Lê o cabeçalho (`name`, `description`) e os títulos de cada `SKILL.md`.
- Traduz termos comuns do português para o inglês das descrições
  (planilha → spreadsheet/xlsx, navegador → browser, vídeo → video...).
  Para melhorar um acerto, acrescente sinônimos no dicionário `SINONIMOS`.
- Pontua no estilo BM25 (nome pesa 3x) e dá bônus quando a tarefa cobre o nome.
- Abaixo de 3 pontos a indicação é considerada fraca.
