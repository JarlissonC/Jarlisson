#!/usr/bin/env python3
"""Vídeo automático: roteiro em JSON -> vídeo vertical com texto, narração e legenda.

Construído do zero. Usa só Pillow (desenhar as cenas) e ffmpeg (movimento, legenda,
áudio e montagem). Ninguém aparece na câmera.

Uso:
  python3 video_automatico.py roteiro.json [--saida video.mp4] [--previa]

Roteiro (campos principais):
{
  "titulo": "3 ideias de Sêneca sobre o tempo",
  "tamanho": [1080, 1920],
  "marca": {"fundo": "#16325C", "texto": "#FFFFFF", "destaque": "#F5A623",
            "assinatura": "@qidinamico", "logo": "logo.png"},
  "fontes": {"titulo": "/caminho/fonte-bold.ttf", "texto": "/caminho/fonte.ttf"},
  "narracao_audio": "narracao.mp3",   # opcional: um áudio só para o vídeo todo
  "palavras": "palavras.json",        # opcional: tempo de cada palavra [{text,start,end}]
                                      # (o ElevenLabs devolve); deixa corte e legenda exatos
  "musica": "trilha.mp3",             # opcional, fica baixinha por baixo
  "legenda": true,
  "cenas": [
    {"tela": "Texto grande na tela", "narracao": "O que a voz fala nesta cena",
     "imagem": "foto.jpg", "duracao": 4}
  ]
}
Sem "narracao_audio", cada cena dura "duracao" ou o tempo de leitura da narração.
Com áudio, o tempo de cada cena é proporcional ao tamanho da narração dela.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS = 30
FONTES_PADRAO = {
    "titulo": ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "C:/Windows/Fonts/georgiab.ttf",
               "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"],
    "texto": ["/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "C:/Windows/Fonts/segoeuib.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"],
}

def fonte(caminho, papel, tam):
    for c in ([caminho] if caminho else []) + FONTES_PADRAO[papel]:
        if c and os.path.exists(c):
            return ImageFont.truetype(c, tam), c
    return ImageFont.load_default(), None

def cor(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("ffmpeg falhou:\n" + " ".join(cmd) + "\n" + r.stderr[-2000:])
    return r.stdout

def duracao_audio(arq):
    return float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq]).strip())

def quebrar(draw, texto, f, largura):
    linhas = []
    for par in texto.split("\n"):
        atual = ""
        for p in par.split():
            teste = (atual + " " + p).strip()
            if draw.textlength(teste, font=f) <= largura:
                atual = teste
            else:
                if atual: linhas.append(atual)
                atual = p
        linhas.append(atual)
    return linhas

def desenhar_cena(cena, i, total, r, W, H, destino):
    m = r.get("marca", {})
    fundo, txt, dest = cor(m.get("fundo", "#111111")), cor(m.get("texto", "#FFFFFF")), cor(m.get("destaque", "#F5A623"))
    img = Image.new("RGB", (W, H), fundo)
    if cena.get("imagem") and os.path.exists(cena["imagem"]):
        foto = Image.open(cena["imagem"]).convert("RGB")
        esc = max(W / foto.width, H / foto.height)
        foto = foto.resize((int(foto.width * esc) + 1, int(foto.height * esc) + 1))
        x, y = (foto.width - W) // 2, (foto.height - H) // 2
        img = foto.crop((x, y, x + W, y + H))
        img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), 0.45)  # escurece p/ ler o texto
    else:
        # fundo próprio: faixa diagonal suave na cor de destaque, sem gradiente genérico
        camada = Image.new("RGB", (W, H), fundo)
        d0 = ImageDraw.Draw(camada)
        d0.polygon([(0, int(H * .78)), (W, int(H * .62)), (W, int(H * .66)), (0, int(H * .82))], fill=dest)
        img = Image.blend(img, camada, 0.35)
    d = ImageDraw.Draw(img)
    margem = int(W * .09)
    ft = r.get("fontes", {})
    tam = int(W * (0.085 if len(cena.get("tela", "")) < 40 else 0.066))
    f_tit, _ = fonte(ft.get("titulo"), "titulo", tam)
    linhas = quebrar(d, cena.get("tela", ""), f_tit, W - 2 * margem)
    alt_l = int(tam * 1.22)
    y = int(H * 0.40) - (len(linhas) * alt_l) // 2
    # barrinha de destaque acima do texto
    d.rectangle([margem, y - int(tam * .6), margem + int(W * .14), y - int(tam * .6) + 10], fill=dest)
    for ln in linhas:
        d.text((margem, y), ln, font=f_tit, fill=txt)
        y += alt_l
    f_pe, _ = fonte(ft.get("texto"), "texto", int(W * .034))
    if m.get("assinatura"):
        d.text((margem, int(H * .9)), m["assinatura"], font=f_pe, fill=txt)
    d.text((W - margem - d.textlength(f"{i}/{total}", font=f_pe), int(H * .9)), f"{i}/{total}", font=f_pe, fill=txt)
    if m.get("logo") and os.path.exists(m["logo"]):
        logo = Image.open(m["logo"]).convert("RGBA"); lw = int(W * .16)
        logo = logo.resize((lw, int(logo.height * lw / logo.width)))
        img.paste(logo, (margem, int(H * .07)), logo)
    img.save(destino)

OFF = 0.3  # a narração entra 0,3 s depois do começo

def ler_palavras(r):
    p = r.get("palavras")
    if p and os.path.exists(p):
        return json.load(open(p, encoding="utf-8"))
    return None

def tempos(r, cenas):
    pal = ler_palavras(r)
    aud = r.get("narracao_audio")
    if pal and aud and os.path.exists(aud):
        # fronteira de cada cena = início da 1ª palavra da cena seguinte (tempo exato da voz)
        total = duracao_audio(aud) + OFF + 0.7
        inicios, k = [], 0
        for c in cenas:
            inicios.append(pal[min(k, len(pal) - 1)]["start"] + OFF if k else 0.0)
            k += len(c.get("narracao", "").split())
        fins = inicios[1:] + [total]
        return [f - i for i, f in zip(inicios, fins)], total
    aud = r.get("narracao_audio")
    if aud and os.path.exists(aud):
        total = duracao_audio(aud) + 0.8
        pesos = [max(len(c.get("narracao", "")), 20) for c in cenas]
        return [total * p / sum(pesos) for p in pesos], total
    ds = [float(c.get("duracao") or max(3.0, len(c.get("narracao", c.get("tela", ""))) / 15)) for c in cenas]
    return ds, sum(ds)

def ts(s):
    h, s = divmod(s, 3600); m, s = divmod(s, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"

def eventos_palavras(pal, n=4):
    # grupos de até n palavras, sempre quebrando no fim de frase (. ? ! :)
    grupos, g = [], []
    for w in pal:
        g.append(w)
        if len(g) >= n or w["text"][-1:] in ".?!:":
            grupos.append(g); g = []
    if g: grupos.append(g)
    ev = []
    for i, g in enumerate(grupos):
        fim = grupos[i + 1][0]["start"] if i + 1 < len(grupos) else g[-1]["end"] + 0.4
        ev.append((g[0]["start"] + OFF, fim + OFF, " ".join(x["text"] for x in g)))
    return ev

def gerar_ass(cenas, durs, W, H, destino, fonte_nome, pal=None):
    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: L,{fonte_nome},{int(W*.062)},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,{int(W*.006)},0,2,{int(W*.08)},{int(W*.08)},{int(H*.2)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev, t0 = [], 0.0
    if pal:
        ev = [f"Dialogue: 0,{ts(a)},{ts(b)},L,,0,0,0,,{t}" for a, b, t in eventos_palavras(pal)]
        open(destino, "w", encoding="utf-8").write(cab + "\n".join(ev) + "\n")
        return
    for c, dur in zip(cenas, durs):
        pal = c.get("narracao", "").split()
        blocos = [" ".join(pal[k:k + 5]) for k in range(0, len(pal), 5)] or []
        if blocos:
            pesos = [len(b) for b in blocos]; t = t0
            for b, p in zip(blocos, pesos):
                fim = t + dur * p / sum(pesos)
                ev.append(f"Dialogue: 0,{ts(t)},{ts(fim)},L,,0,0,0,,{b}")
                t = fim
        t0 += dur
    open(destino, "w", encoding="utf-8").write(cab + "\n".join(ev) + "\n")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("roteiro"); ap.add_argument("--saida", default="video.mp4")
    ap.add_argument("--previa", action="store_true", help="só desenha as cenas em PNG, sem montar")
    a = ap.parse_args()
    base = os.path.dirname(os.path.abspath(a.roteiro))
    r = json.load(open(a.roteiro, encoding="utf-8"))
    for k in ("narracao_audio", "musica", "palavras"):
        if r.get(k) and not os.path.isabs(r[k]): r[k] = os.path.join(base, r[k])
    if r.get("marca", {}).get("logo") and not os.path.isabs(r["marca"]["logo"]):
        r["marca"]["logo"] = os.path.join(base, r["marca"]["logo"])
    cenas = r["cenas"]
    for c in cenas:
        if c.get("imagem") and not os.path.isabs(c["imagem"]): c["imagem"] = os.path.join(base, c["imagem"])
    W, H = r.get("tamanho", [1080, 1920])
    tmp = tempfile.mkdtemp(prefix="video_")
    pngs = []
    for i, c in enumerate(cenas, 1):
        p = os.path.join(tmp, f"cena{i:02d}.png"); desenhar_cena(c, i, len(cenas), r, W, H, p); pngs.append(p)
    if a.previa:
        out = os.path.splitext(a.saida)[0] + "_cenas"; os.makedirs(out, exist_ok=True)
        for p in pngs: shutil.copy(p, out)
        print("Cenas salvas em", out); return
    durs, total = tempos(r, cenas)
    clipes = []
    for i, (p, dur) in enumerate(zip(pngs, durs), 1):
        n = max(int(dur * FPS), FPS)
        clip = os.path.join(tmp, f"c{i:02d}.mp4")
        vf = (f"scale={W*2}:{H*2},zoompan=z='min(zoom+0.0007,1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
              f":d={n}:s={W}x{H}:fps={FPS},fade=t=in:st=0:d=0.25,fade=t=out:st={max(n/FPS-0.25,0):.2f}:d=0.25,format=yuv420p")
        sh(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", p, "-vf", vf, "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", clip])
        clipes.append(clip)
    lista = os.path.join(tmp, "lista.txt")
    open(lista, "w").write("".join(f"file '{c}'\n" for c in clipes))
    mudo = os.path.join(tmp, "mudo.mp4")
    sh(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", mudo])
    video = mudo
    if r.get("legenda", True) and any(c.get("narracao") for c in cenas):
        ass = os.path.join(tmp, "legenda.ass")
        _, cam = fonte(r.get("fontes", {}).get("texto"), "texto", 10)
        nome = ImageFont.truetype(cam, 10).getname()[0] if cam else "Sans"
        gerar_ass(cenas, durs, W, H, ass, nome, ler_palavras(r))
        leg = os.path.join(tmp, "leg.mp4")
        fd = os.path.dirname(cam) if cam else ""
        filtro = f"ass={ass}" + (f":fontsdir={fd}" if fd else "")
        sh(["ffmpeg", "-y", "-loglevel", "error", "-i", mudo, "-vf", filtro, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", leg])
        video = leg
    entradas, filtros, mapas = ["-i", video], [], []
    k = 1
    if r.get("narracao_audio") and os.path.exists(r["narracao_audio"]):
        entradas += ["-i", r["narracao_audio"]]; filtros.append(f"[{k}:a]adelay={int(OFF*1000)}|{int(OFF*1000)},volume=1.0[nar]"); mapas.append("[nar]"); k += 1
    if r.get("musica") and os.path.exists(r["musica"]):
        entradas += ["-stream_loop", "-1", "-i", r["musica"]]; filtros.append(f"[{k}:a]volume=0.12[mus]"); mapas.append("[mus]"); k += 1
    if mapas:
        filtros.append("".join(mapas) + f"amix=inputs={len(mapas)}:duration=longest:normalize=0[a]")
        sh(["ffmpeg", "-y", "-loglevel", "error", *entradas, "-filter_complex", ";".join(filtros),
            "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", f"{sum(durs):.2f}", "-shortest", a.saida])
    else:
        shutil.copy(video, a.saida)
    print(f"Vídeo pronto: {a.saida} ({sum(durs):.1f} s, {len(cenas)} cenas, {W}x{H})")
    shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    main()
