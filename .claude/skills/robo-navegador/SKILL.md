---
name: robo-navegador
description: Robô de navegador. Use quando o Jarlisson pedir para abrir um site e fazer algo sozinho: conferir um preço, ler um dado, tirar print, preencher um formulário ou repetir uma tarefa de site. Nunca digita senha nem compra sem aprovação.
---

# Robô de navegador

Script nosso, feito do zero em cima do Playwright (o motor que controla o Chromium).
Não usa agente de navegador pronto. Roda onde o Playwright existir (na nuvem já existe;
no PC do Jarlisson precisaria instalar, e isso só com autorização dele).

## Uso rápido

```bash
# abrir, tirar print e ler o texto
node .claude/skills/robo-navegador/scripts/robo.js --abrir <URL> --print tela.png --texto
# versão celular
node .claude/skills/robo-navegador/scripts/robo.js --abrir <URL> --print cel.png --celular
# roteiro com vários passos
node .claude/skills/robo-navegador/scripts/robo.js roteiro.json
```

## Roteiro (JSON)

```json
{
  "dominios": ["qidinamico.com.br"],
  "saida": "resultado.json",
  "celular": false,
  "passos": [
    {"nome": "Abrir", "abrir": "https://www.qidinamico.com.br/"},
    {"preencher": {"alvo": "#busca", "texto": "dolce gusto"}},
    {"esperar": 1200},
    {"ler": {"css": "#grade article.card:visible h2", "guardar": "produto"}},
    {"ler": {"css": ".preco .inteiro", "guardar": "preco"}},
    {"clicar": {"texto": "Ofertas no e-mail"}},
    {"print": "tela.png"}
  ]
}
```

Passos: `abrir`, `clicar`, `preencher`, `marcar`, `teclar`, `rolar`, `esperar` (ms ou alvo),
`ler` (`css`, `todos`, `limite`, `atributo`, `guardar`), `texto_da_pagina`, `print`
(`arquivo`, `inteira`). Alvo pode ser `"css"`, `{"texto": ...}`, `{"rotulo": ...}` ou
`{"papel": "button", "nome": ...}`. Um passo com `"continuar_se_falhar": true` não para o roteiro.

## Travas de segurança (fixas no código)

- **Nunca digita** em campo de senha, cartão, CVV, CPF, token, PIN ou código de verificação.
- **Nunca clica** em comprar, pagar, finalizar, assinar, contratar ou excluir.
  Só com `--permitir-compra` na linha de comando, depois de o Jarlisson aprovar aquela compra.
- **Não envia formulário** (botão de envio ou Enter) sem `--permitir-envio`, também com aprovação.
- Com `dominios` no roteiro, não abre site fora da lista.
- Login: o robô não faz. Se o site exigir login, pare e peça ao Jarlisson.

## Antes de rodar

Explique em uma linha o que o robô vai fazer e em qual site. Depois mostre o resultado
(dados lidos + print). Se um passo foi BLOQUEADO, diga qual trava atuou.
