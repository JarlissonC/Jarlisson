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
