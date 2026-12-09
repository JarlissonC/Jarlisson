# Site Achadinhos (qidinamico.com.br)

Cópia dos arquivos públicos do site hospedado na Hostinger (`public_html`).

| Arquivo | O que faz |
|---|---|
| `index.html` | Página única: topo, filtros, grade de produtos, cadastro de e-mail, aviso de afiliado |
| `estilo.css` | Visual (cores próprias, sem o amarelo do ML) |
| `app.js` | Monta os cards a partir de `produtos.js`, busca, filtros, ordenação, pixel do Meta e envio do cadastro |
| `produtos.js` | Lista de produtos. **A rotina diária das 07:00 reescreve este arquivo direto na Hostinger**, então a cópia aqui pode ficar desatualizada em preços e destaques |
| `privacidade.html` | Política de privacidade (LGPD) |

Ficam **fora** deste repositório (que é público):
- `cadastro.php` (recebe os cadastros) e a pasta `cadastros-privado/` com os dados das pessoas.
- `default.php` (página padrão da Hostinger, não usada).

Publicar: nada aqui vai para o ar sozinho. Qualquer mudança só é copiada para a Hostinger depois da aprovação do dono.

## Guias de compra (dez/2026)

| Arquivo | O que faz |
|---|---|
| `qual-air-fryer-comprar.html`, `qual-jogo-de-panelas-comprar.html` | Guias de compra. O texto não tem preço fixo: `guia.js` lê `produtos.js` (atualizado pela rotina das 07:00) e mostra o preço e a nota do dia em cada caixa `data-produto="<idML>"`. Se o produto sumir ou ficar oculto, a caixa mostra "indisponível". |
| `guia.js` | Preço do dia, clique em "Ver oferta" (Google Ads + Pixel) e vídeo do YouTube que só carrega ao clicar (youtube-nocookie). |
| `img/guias/*.svg` | Ilustrações dos guias (feitas para o site, com o robô mascote). |
| `robots.txt`, `sitemap.xml` | Para o Google achar as páginas. Ao criar um guia novo, acrescente a URL no sitemap. |

## Reviews de produto (dez/2026)

| Arquivo | O que faz |
|---|---|
| `review-*.html` | Review de um produto específico (veredito, "na prática", o que dizem os compradores, prós e contras, para quem é, presente, dicas, ficha, perguntas). Preço e nota vêm de `produtos.js` via `guia.js`, nunca fixos no texto. |
| `../ferramentas/reviews/` | Modelo (`modelo.html`), dados de cada review (`dados/*.json`) e `gerar.py`, que monta as páginas. Não vai para a Hostinger. |

Review novo: copie um JSON de `ferramentas/reviews/dados/`, escreva o conteúdo (texto próprio, sem copiar comentários de terceiros, com fonte e data), rode `python3 ferramentas/reviews/gerar.py`, acrescente a URL no `sitemap.xml`, o par `idML: arquivo` na lista `REVIEWS` do `app.js` (cria o botão "⭐ Ler o review completo" no card) e o link na seção "Reviews sinceros" do `index.html`.
## Temas por data (dez/2026)

| Arquivo | O que faz |
|---|---|
| `temas.js` | Lista de temas sazonais (Natal, Ano novo, Volta às aulas...): datas, cores, banner e vitrines por regra (nome/categoria/preço). A rotina das 07:00 não mexe nele. Só entra no ar sozinho com `aprovado: true`; prévia com `?tema=natal`, desligar com `?tema=nenhum`. |
| `img/temas/*.svg` | Artes dos banners (robô mascote). |

O `app.js` carrega o `temas.js` por conta própria, então o `index.html` não muda a cada data. Calendário completo: `calendario/calendario-comercial-2027.md` nos arquivos do projeto.
