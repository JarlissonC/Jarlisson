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
