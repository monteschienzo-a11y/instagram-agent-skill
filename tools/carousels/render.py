#!/usr/bin/env python3
"""
render.py - turn a carousel spec into 1080x1350 PNGs plus an editable HTML file.

    python3 tools/carousels/render.py tools/carousels/specs/<spec>.json

Writes to out/carrosseis/<data>-<slug>/ :
    01.png ...      one per slide, 1080x1350
    editavel.html   self-contained; opens offline, edits text, swaps photos, exports PNG
    legenda.txt     caption, ready to paste
    alt-text.txt    one description per slide

The lock: a slide with an unfilled {{field}} or no real photo is drawn with a
"NAO PUBLICAR" band and saved as RASCUNHO-NN.png, and the script exits with 2.
Same if the spec carries day data ("tem_dado_do_dia") and "conferido_em" is not
today: price, stock, size and condition are only true on the day someone looked.
Run conferir.js first; it reads the product pages and stamps the date.
[[dia]] in any text prints that date. "bloqueado": "reason" holds a deck back for
good (replaced, repeated); "diagrama": "name" draws diagramas/name.svg. Never put stock, generic or
generated product images in assets/: only the real thing.
"""

import base64
import datetime as dt
import html
import json
import mimetypes
import re
import shutil
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
W, H = 1080, 1350
CHROME = ["/opt/pw-browsers/chromium", "chromium", "chromium-browser", "google-chrome",
          "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
FONTS = [("Big Shoulders", 700, "BigShoulders-Bold.ttf"),
         ("Instrument Sans", 400, "InstrumentSans-Regular.ttf"),
         ("Instrument Sans", 700, "InstrumentSans-Bold.ttf")]
DAY = ""  # set in main()
PEND = re.compile(r"\{\{.*?\}\}", re.S)


def data_uri(path):
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


def day(spec):
    d = spec.get("conferido_em", "")
    return f"{d[8:10]}/{d[5:7]}" if d else "{{dia}}"


def esc(text):
    out = html.escape(text).replace("\n", "<br>").replace("[[dia]]", f"<span data-dia>{DAY}</span>")
    return PEND.sub(lambda m: f'<span class="pend">{m.group(0)}</span>', out)


def ed(tag, text, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f"<{tag}{c} data-ed>{esc(text)}</{tag}>" if text else ""


def photo(s):
    if "diagrama" in s:  # own drawing from diagramas/, not a photo of a product
        svg = (HERE / "diagramas" / f"{s['diagrama']}.svg").read_text(encoding="utf-8")
        return f'<div class="foto diagrama">{svg}</div>'
    if "foto" not in s:
        return ""
    path = ROOT / s["foto"] if s["foto"] else None
    if path and path.exists():
        zoom = s.get("zoom", 1)
        style = (f"object-position:{s.get('foco', '50% 50%')};"
                 f"transform:scale({zoom});transform-origin:{s.get('foco', '50% 50%')}")
        return (f'<div class="foto {s.get("modo", "cobrir")}">'
                f'<img alt="" style="{style}" src="{data_uri(path)}"></div>')
    return f'<div class="foto vazia"><span>{esc(s.get("falta", "FOTO REAL PENDENTE"))}</span></div>'


def is_pending(s):
    text = json.dumps({k: v for k, v in s.items() if k != "falta"}, ensure_ascii=False)
    return bool(PEND.search(text)) or ("foto" in s and "foto vazia" in photo(s))


def slide_html(s, i, n, handle, locked):
    kind = s["tipo"]
    head = f'<div class="conta">{esc(handle)}</div><div class="num">{i}/{n}</div>'
    title, body = ed("h2", s.get("titulo", "")), ed("p", s.get("texto", ""))
    if kind == "etiqueta":
        # [rotulo, valor] or [numero, texto, preco]; an empty preco leaves the text alone
        rows = "".join(
            f'<div class="linha">{ed("dt", r[0], "n" if len(r) == 3 else "")}'
            f'{ed("dd", r[1], "meio") if len(r) == 3 else ""}{ed("dd", r[-1])}</div>' for r in s["linhas"])
        core = (f'<div class="tag"><div class="furo"></div>{title}<dl>{rows}</dl>'
                f'{ed("div", s.get("nota", ""), "nota")}{ed("div", s.get("botao", ""), "botao")}'
                f'{ed("div", s.get("assinatura", ""), "assina")}</div>')
    elif kind == "numero":
        core = (f'{ed("div", s["numero"], "grande")}<div class="texto">{ed("p", s["texto"])}'
                f'{ed("h2", s["preco"])}{ed("div", s["pix"], "pix")}</div>')
    elif kind == "passos":
        items = "".join(f'<li><b>{k}</b>{ed("span", t)}</li>' for k, t in enumerate(s["passos"], 1))
        core = f'<div class="texto">{title}<ol>{items}</ol></div>'
    elif kind == "cta":
        core = (f'<div class="texto">{title}{body}{ed("div", s["botao"], "botao")}</div>'
                f'{ed("div", s["assinatura"], "assina")}')
    elif kind == "passo":
        core = f'{ed("div", s["numero"], "grande")}<div class="texto">{title}{body}</div>'
    else:
        core = f'<div class="texto">{title}{body}</div>'
    band = '<div class="faixa">RASCUNHO · NÃO PUBLICAR</div>' if locked else ""
    # "tamanho": corpo do titulo; "painel": altura da faixa de cor da capa
    var = [f"--{v}:{s[k]}px" for k, v in (("tamanho", "t"), ("painel", "painel")) if k in s]
    size = f' style="{";".join(var)}"' if var else ""
    return f'<section class="slide {kind} {s.get("fundo", "")}"{size}>{photo(s)}{head}{core}{band}</section>'


def page_html(spec, locks):
    faces = "".join(
        f"@font-face{{font-family:'{f}';font-weight:{w};src:url({data_uri(HERE / 'fonts' / p)})}}"
        for f, w, p in FONTS)
    css = faces + (HERE / "estilo.css").read_text(encoding="utf-8")
    n = len(spec["slides"])
    slides = "".join(
        f'<div class="moldura">{slide_html(s, i, n, spec["conta"], locks[i - 1])}</div>'
        for i, s in enumerate(spec["slides"], 1))
    alts = "\n".join(f"{i}. {s['alt']}" for i, s in enumerate(spec["slides"], 1))
    links = " · ".join(f'<a href="{html.escape(p["url"])}" target="_blank" rel="noopener">{html.escape(p["nome"])}</a>'
                       for p in spec.get("produtos", []))
    check = (f'<p class="aviso">Conferir no site antes de postar: {links or "páginas dos produtos"} '
             f'<button id="conferi">Conferi hoje: preço, tamanho e estoque batem</button></p>'
             if spec.get("tem_dado_do_dia") else "")
    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<title>{html.escape(spec['nome'])}</title>
<style id="css-slide">{css}</style>
<style>
body{{background:#e9e6ee;font-family:'Instrument Sans',Arial,sans-serif;color:#1c0b36}}
body.puro{{background:none;width:{W}px;height:{H}px;overflow:hidden}}
body.puro .painel,body.puro .textos{{display:none}}
body:not(.puro) .painel{{position:sticky;top:0;z-index:50;background:#fff;padding:16px 24px;display:flex;gap:14px;align-items:center;flex-wrap:wrap;border-bottom:1px solid #cfc7dd}}
.painel button,.textos button{{font:700 15px 'Instrument Sans',Arial;padding:10px 16px;border:0;background:#6a2bd9;color:#fff;cursor:pointer}}
.painel small{{font-size:14px}} #estado{{font-weight:700;padding:8px 12px;background:#ffe14d}} #estado[data-ok="1"]{{background:#d5f5dc}}
.aviso{{flex-basis:100%;font-size:14px;font-weight:700}}
body:not(.puro) .fila{{display:flex;flex-wrap:wrap;gap:24px;padding:24px}}
body:not(.puro) .moldura{{width:540px;height:675px;overflow:hidden}}
body:not(.puro) .moldura .slide{{transform:scale(.5);transform-origin:0 0}}
body:not(.puro) .foto{{cursor:pointer}} [data-ed]:hover{{outline:3px dashed #ffb800}} [data-ed]:focus{{outline:4px solid #ffb800}}
.textos{{padding:0 24px 60px;max-width:900px}} .textos h3{{margin:28px 0 10px}}
.textos pre{{white-space:pre-wrap;font:16px/1.5 'Instrument Sans',Arial;background:#fff;padding:20px;margin-bottom:10px}}
</style></head><body data-bloqueado="{html.escape(spec.get('bloqueado', ''))}" data-conferido="{html.escape(spec.get('conferido_em', '')) if spec.get('tem_dado_do_dia') else 'livre'}">
<div class="painel"><strong>{html.escape(spec['nome'])}</strong><span id="estado"></span>
<button id="exportar">Exportar PNG 1080x1350</button><button id="salvar">Salvar cópia editada</button>
<small>Clique num texto para editar. Clique numa foto para trocar.</small>{check}</div>
<div class="fila">{slides}</div>
<div class="textos"><h3>Legenda</h3><pre id="leg" contenteditable="true">{esc(spec['legenda']).replace("<br>", chr(10))}</pre><button data-copiar="leg">Copiar legenda</button>
<h3>Texto alternativo</h3><pre id="alt" contenteditable="true">{html.escape(alts)}</pre><button data-copiar="alt">Copiar textos</button></div>
<script>{(HERE / 'editor.js').read_text(encoding='utf-8')}</script></body></html>"""


def main():
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    chrome = next((p for c in CHROME if (p := shutil.which(c) or (c if Path(c).exists() else None))), None)
    if not chrome:
        sys.exit("chromium not found")

    today = dt.datetime.now(ZoneInfo("America/Sao_Paulo")).date().isoformat()
    checked = spec.get("conferido_em", "")
    global DAY
    DAY = day(spec)
    stale = bool(spec.get("tem_dado_do_dia")) and checked != today
    locks = [is_pending(s) for s in spec["slides"]]
    # One unfinished slide holds back the whole post, so every slide wears the band.
    if any(locks) or PEND.search(spec["legenda"]) or stale or spec.get("bloqueado"):
        blocked, locks = [i for i, p in enumerate(locks, 1) if p], [True] * len(locks)
    else:
        blocked = []

    out = ROOT / "out" / "carrosseis" / f"{spec['data']}-{spec['slug']}"
    out.mkdir(parents=True, exist_ok=True)
    for old in [*out.glob("[0-9][0-9].png"), *out.glob("RASCUNHO-[0-9][0-9].png")]:
        old.unlink()
    page = out / "editavel.html"
    page.write_text(page_html(spec, locks), encoding="utf-8")
    for i, locked in enumerate(locks, 1):
        png = out / f"{'RASCUNHO-' if locked else ''}{i:02d}.png"
        subprocess.run(
            [chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
             "--force-device-scale-factor=1", f"--window-size={W},{H}", "--virtual-time-budget=3000",
             f"--screenshot={png}", f"{page.as_uri()}?slide={i}"],
            check=True, capture_output=True)
        print(png.relative_to(ROOT))
    (out / "legenda.txt").write_text(spec["legenda"].replace("[[dia]]", DAY) + "\n", encoding="utf-8")
    (out / "alt-text.txt").write_text(
        "\n".join(f"{i}. {s['alt']}" for i, s in enumerate(spec["slides"], 1)) + "\n", encoding="utf-8")

    if any(locks):
        if spec.get("bloqueado"):
            print(f"\nBLOQUEADO: {spec['bloqueado']}")
        print(f"\nNÃO PUBLICÁVEL. Slides com pendência: {blocked or 'nenhum'}."
              + (f" Dados conferidos em {checked or 'NUNCA'}, hoje é {today}." if stale else ""))
        sys.exit(2)
    print("\nSem pendência." + (f" Dados conferidos hoje, {today}." if checked else ""))


if __name__ == "__main__":
    main()
