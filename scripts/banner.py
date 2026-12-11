"""Gera as imagens fixas do README em assets/: banner, texto digitando e rodape.

Rode uma vez quando quiser mudar textos ou cores:  python scripts/banner.py
As animacoes sao SVG puro (SMIL e CSS), sem JavaScript, e funcionam no GitHub.
"""

import math
import os
from html import escape

OUT = os.path.join(os.path.dirname(__file__), "..", "assets")

NAME = "Ailer Pimentel"
SUBTITLE = "Desenvolvedor Full Stack Sênior · UEA"
TYPING_LINES = [
    "Python · Django · Django REST Framework",
    "React · Next.js · TypeScript",
    "Docker · GitHub Actions · AWS",
    "IoT com ESP32, RFID e Firebase",
    "Do banco de dados ao deploy",
]

C1, C2, C3 = "#7c3aed", "#4f46e5", "#06b6d4"  # violeta, indigo, ciano
FONT = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"
MONO = "Consolas, 'DejaVu Sans Mono', 'Courier New', monospace"


def wave_path(width, period, amp, base, height, phase=0.0):
    """Onda senoidal fechada embaixo, com 2x a largura para rolar sem emenda."""
    pts = []
    for x in range(0, 2 * width + 1, 10):
        y = base + amp * math.sin(2 * math.pi * x / period + phase)
        pts.append(f"{x},{y:.1f}")
    return f"M0,{height} L" + " L".join(pts) + f" L{2 * width},{height} Z"


def waves(width, height, layers, flip=False):
    out = []
    for i, (period, amp, base, opacity, dur) in enumerate(layers):
        d = wave_path(width, period, amp, base, height, phase=i * 1.3)
        out.append(
            f'<path d="{d}" fill="#ffffff" fill-opacity="{opacity}">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'from="0 0" to="-{width} 0" dur="{dur}s" repeatCount="indefinite"/></path>'
        )
    group = "".join(out)
    if flip:
        return f'<g transform="translate(0 {height}) scale(1 -1)">{group}</g>'
    return f"<g>{group}</g>"


def gradient(gid):
    return (
        f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{C1}">'
        f'<animate attributeName="stop-color" values="{C1};{C2};{C3};{C1}" dur="12s" repeatCount="indefinite"/></stop>'
        f'<stop offset="1" stop-color="{C3}">'
        f'<animate attributeName="stop-color" values="{C3};{C1};{C2};{C3}" dur="12s" repeatCount="indefinite"/></stop>'
        "</linearGradient>"
    )


def particles(width, height, n=18):
    out = []
    for i in range(n):
        x = (i * 137) % width + 20
        y = 40 + (i * 53) % (height - 90)
        r = 1.5 + (i % 3)
        dur = 6 + (i % 5) * 1.5
        delay = -(i % 7) * 1.1
        out.append(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" opacity="0">'
            f'<animate attributeName="opacity" values="0;0.55;0" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/>'
            f'<animate attributeName="cy" values="{y};{y - 30}" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/>'
            "</circle>"
        )
    return "".join(out)


def header():
    w, h = 1200, 300
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(NAME)}, {escape(SUBTITLE)}">
<title>{escape(NAME)} · {escape(SUBTITLE)}</title>
<defs>{gradient("bg")}
<clipPath id="round"><rect width="{w}" height="{h}" rx="18"/></clipPath></defs>
<style>
  .name {{ font: 800 76px {FONT}; fill: #ffffff; letter-spacing: 1px;
           animation: rise 1.2s cubic-bezier(.2,.8,.2,1) both; }}
  .sub  {{ font: 500 26px {FONT}; fill: #ffffff; fill-opacity: .92; letter-spacing: 2px;
           animation: rise 1.2s .35s cubic-bezier(.2,.8,.2,1) both; }}
  @keyframes rise {{ from {{ opacity: 0; transform: translateY(18px); }} to {{ opacity: 1; transform: none; }} }}
</style>
<g clip-path="url(#round)">
<rect width="{w}" height="{h}" fill="url(#bg)"/>
{particles(w, h)}
{waves(w, h, [(600, 14, 232, 0.10, 14), (400, 10, 248, 0.16, 10), (800, 8, 262, 0.22, 18)])}
<text class="name" x="{w / 2}" y="138" text-anchor="middle">{escape(NAME)}</text>
<text class="sub" x="{w / 2}" y="190" text-anchor="middle">{escape(SUBTITLE)}</text>
</g>
</svg>
"""


def typing():
    fs, char_w = 24, 24 * 0.6
    w, h = 760, 56
    seg = 4.2  # segundos por frase
    t_type, t_hold, t_del = 1.8, 1.6, 0.5
    total = seg * len(TYPING_LINES)
    parts = []
    for i, line in enumerate(TYPING_LINES):
        tw = len(line) * char_w
        x0 = (w - tw) / 2
        s = i * seg
        k = [s / total, (s + t_type) / total, (s + t_type + t_hold) / total, (s + t_type + t_hold + t_del) / total]
        times = ["0"] + [f"{v:.4f}" for v in k] + ["1"]
        widths = ["0", "0", f"{tw:.1f}", f"{tw:.1f}", "0", "0"]
        xs = [f"{x0:.1f}", f"{x0:.1f}", f"{x0 + tw:.1f}", f"{x0 + tw:.1f}", f"{x0:.1f}", f"{x0:.1f}"]
        if i == 0:  # comeca em 0: tira o par repetido do inicio
            times, widths, xs = times[1:], widths[1:], xs[1:]
        vis_times = f"0;{k[0]:.4f};{k[3]:.4f}" if i else f"0;{k[3]:.4f}"
        vis_vals = "0;1;0" if i else "1;0"
        kt = ";".join(times)
        parts.append(
            f'<clipPath id="c{i}"><rect x="{x0:.1f}" y="0" height="{h}" width="0">'
            f'<animate attributeName="width" values="{";".join(widths)}" keyTimes="{kt}" dur="{total}s" repeatCount="indefinite"/>'
            "</rect></clipPath>"
            f'<g opacity="0"><animate attributeName="opacity" values="{vis_vals}" keyTimes="{vis_times}" calcMode="discrete" dur="{total}s" repeatCount="indefinite"/>'
            f'<text class="t" x="{x0:.1f}" y="37" clip-path="url(#c{i})">{escape(line)}</text>'
            f'<rect class="cursor" x="{x0:.1f}" y="12" width="3" height="30" rx="1">'
            f'<animate attributeName="x" values="{";".join(xs)}" keyTimes="{kt}" dur="{total}s" repeatCount="indefinite"/></rect>'
            "</g>"
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(" | ".join(TYPING_LINES))}">
<title>{escape(" | ".join(TYPING_LINES))}</title>
<style>
  .t {{ font: 600 {fs}px {MONO}; fill: #8b5cf6; }}
  .cursor {{ fill: #06b6d4; animation: blink 1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
</style>
{"".join(parts)}
</svg>
"""


def footer():
    w, h = 1200, 140
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Obrigado pela visita">
<title>Obrigado pela visita</title>
<defs>{gradient("bg")}
<clipPath id="round"><rect width="{w}" height="{h}" rx="18"/></clipPath></defs>
<style>
  .msg {{ font: 600 26px {FONT}; fill: #ffffff; letter-spacing: 2px; animation: pulse 4s ease-in-out infinite; }}
  @keyframes pulse {{ 50% {{ opacity: .65; }} }}
</style>
<g clip-path="url(#round)">
<rect width="{w}" height="{h}" fill="url(#bg)"/>
{particles(w, h, 10)}
{waves(w, h, [(600, 10, 22, 0.10, 14), (400, 8, 34, 0.16, 10)], flip=True)}
<text class="msg" x="{w / 2}" y="92" text-anchor="middle">Obrigado pela visita!</text>
</g>
</svg>
"""


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, svg in (("header.svg", header()), ("typing.svg", typing()), ("footer.svg", footer())):
        path = os.path.normpath(os.path.join(OUT, name))
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(svg)
        print(f"gerado {path}")


if __name__ == "__main__":
    main()
