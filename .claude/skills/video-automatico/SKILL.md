---
name: video-automatico
description: Vídeo automático sem ninguém na câmera. Use quando o Jarlisson pedir um Short, Reel, vídeo curto, vídeo de promoção da loja ou vídeo para o canal QiDinâmico a partir de um tema ou pedido. Monta roteiro, narração, cenas com texto, legenda e o vídeo vertical final.
---

# Vídeo automático

Do pedido ao MP4 vertical (1080x1920), sem aparecer ninguém. Construído do zero:
Pillow desenha as cenas e o ffmpeg faz movimento, legenda, áudio e montagem.

## Passo a passo

1. **Roteiro** (você escreve): 4 a 7 cenas, 20 a 45 s no total.
   - Cena 1 é o gancho (até 3 s de fala). Última cena é a chamada (seguir, chamar no WhatsApp).
   - `tela`: frase curta que aparece grande (até ~60 caracteres).
   - `narracao`: o que a voz fala na cena. Linguagem falada, frases curtas.
   - **Só fatos verificáveis.** Preço, prazo e endereço da loja vêm da ficha/planilha; se não
     houver, não invente. Citação de autor: confira a fonte ou use "a ideia de".
2. **Prévia das cenas** (grátis) e confira os PNG antes de gastar com voz:
   ```bash
   python3 .claude/skills/video-automatico/scripts/video_automatico.py roteiro.json --saida video.mp4 --previa
   ```
3. **Narração.** Opções, da mais barata:
   - sem narração: só texto + legenda desligada (`"legenda": false`) e cenas com `duracao`;
   - ElevenLabs pelo conector (plano grátis: 10 mil caracteres/mês; ~400 por Short).
     Antes, `account_get_usage` e `estimate_only`. Uma geração só (`generations_count: 1`).
     Salve o MP3 como `narracao.mp3` e as palavras com tempo (`words`) como `palavras.json`;
     se o link principal estiver bloqueado, use o `fallback_download_url`.
   - **Qualquer opção paga só com aprovação do Jarlisson** (teto do piloto: R$ 0–30/mês).
4. **Montar:**
   ```bash
   python3 .claude/skills/video-automatico/scripts/video_automatico.py roteiro.json --saida video.mp4
   ```
5. **Conferir**: tire 3 ou 4 quadros (`ffmpeg -ss 8 -i video.mp4 -frames:v 1 q.png`) e veja
   se texto, legenda e voz batem. Só depois entregue. Publicar é decisão do Jarlisson.

## Roteiro (JSON)

```json
{
  "titulo": "3 ideias de Sêneca sobre o tempo",
  "marca": {"fundo": "#1B1A17", "texto": "#F3EDE2", "destaque": "#C8A15A",
            "assinatura": "@qidinamico", "logo": "logo.png"},
  "narracao_audio": "narracao.mp3",
  "palavras": "palavras.json",
  "musica": "trilha.mp3",
  "legenda": true,
  "cenas": [
    {"tela": "3 ideias de Sêneca sobre o tempo", "narracao": "Três ideias de Sêneca..."},
    {"tela": "1. A vida não é curta.", "narracao": "Primeira: ...", "imagem": "foto.jpg"}
  ]
}
```

- Com `palavras.json`, cortes de cena e legenda seguem o tempo exato da voz.
  A soma das palavras das `narracao` precisa bater com o áudio (mesmo texto enviado à voz).
- `imagem` por cena (foto real da peça/loja) vira fundo escurecido com o texto por cima.
- Marca da loja Ponto Certo: fundo `#16325C`, destaque `#F5A623`, texto `#FFFFFF`.
- `fontes.titulo` / `fontes.texto` aceitam caminho de fonte; no Windows usa Georgia e Segoe UI.

## Requisitos

Python 3 com Pillow e ffmpeg. Na nuvem já existem. No PC do Jarlisson, instalar ffmpeg
e Pillow **só com autorização dele**.
