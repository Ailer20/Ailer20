"""Gera os cards dinamicos do perfil: atividade, sequencia, grafico mensal e projetos.

Usa so a biblioteca padrao. Le o token em GITHUB_TOKEN e o usuario em
GITHUB_USER (padrao: Ailer20). Escreve os SVGs na pasta passada como
argumento (padrao: dist).

As contribuicoes em repositorios privados entram nos totais quando a opcao
"Private contributions" esta ligada no perfil.
"""

import datetime as dt
import json
import os
import sys
import urllib.request
from html import escape

USER = os.environ.get("GITHUB_USER", "Ailer20")
TOKEN = os.environ["GITHUB_TOKEN"]
OUT = sys.argv[1] if len(sys.argv) > 1 else "dist"

# Projetos em destaque: (repositorio, descricao, tecnologias)
PROJECTS = [
    (
        "smart-locker-esp32",
        "Armário inteligente com 4 compartimentos: libera o acesso por cartão RFID, "
        "registra cada abertura e tem painel web em tempo real, modo offline e "
        "atualização pelo Wi-Fi.",
        ["ESP32", "RFID", "Firebase", "IoT"],
    ),
    (
        "labirinto-eletricista",
        "Jogo educativo para dinâmicas empresariais, com modo solo e multiplayer "
        "cooperativo, que trabalha foco e tomada de decisão.",
        ["JavaScript", "HTML", "CSS", "Multiplayer"],
    ),
]

MONTHS = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        name
        stargazerCount
        forkCount
        primaryLanguage { name color }
      }
    }
  }
}
"""


def fetch():
    body = json.dumps({"query": QUERY, "variables": {"login": USER}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "profile-stats-script",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    if data.get("errors"):
        raise SystemExit(f"Erro da API: {data['errors']}")
    return data["data"]["user"]


# ---------------------------------------------------------------- estilo comum
# Os cards tem fundo escuro proprio, entao ficam iguais no tema claro e escuro.

FONT = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"
ACCENT = "#8b5cf6"
STYLE = f"""
<style>
  .title {{ font: 700 17px {FONT}; fill: url(#grad); }}
  .label {{ font: 400 13.5px {FONT}; fill: #8b949e; }}
  .value {{ font: 700 14px {FONT}; fill: #e6edf3; }}
  .big   {{ font: 800 30px {FONT}; fill: #e6edf3; }}
  .small {{ font: 400 12px {FONT}; fill: #8b949e; }}
  .desc  {{ font: 400 13.5px {FONT}; fill: #c9d1d9; }}
  .chip  {{ font: 600 11.5px {FONT}; fill: #c4b5fd; }}
  .fade  {{ opacity: 0; animation: fade .7s ease-out forwards; }}
  @keyframes fade {{ from {{ opacity: 0; transform: translateX(-8px); }} to {{ opacity: 1; transform: none; }} }}
</style>
"""


def card(width, height, title, body, extra_defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">'
        f"<title>{escape(title)}</title>"
        '<defs><linearGradient id="grad" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#a78bfa"/><stop offset="1" stop-color="#22d3ee"/>'
        '</linearGradient>'
        '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#161b22"/><stop offset="1" stop-color="#0d1117"/>'
        f"</linearGradient>{extra_defs}</defs>{STYLE}"
        f'<rect x="1" y="1" rx="12" width="{width - 2}" height="{height - 2}" fill="url(#bg)" '
        'stroke="url(#grad)" stroke-opacity=".7" stroke-width="1.5"/>'
        f'<text class="title" x="24" y="38">{escape(title)}</text>'
        f"{body}</svg>\n"
    )


def num(n):
    return f"{n:,}".replace(",", ".")


# ---------------------------------------------------------------- dados

def days_of(user):
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [(dt.date.fromisoformat(d["date"]), d["contributionCount"]) for w in weeks for d in w["contributionDays"]]


def streaks(days):
    today = max(d for d, _ in days)
    longest = run = 0
    for _, c in days:
        run = run + 1 if c else 0
        longest = max(longest, run)
    # sequencia atual: hoje ainda pode estar vazio sem quebrar a sequencia
    current = 0
    for d, c in reversed(days):
        if c:
            current += 1
        elif d == today:
            continue
        else:
            break
    return current, longest


# ---------------------------------------------------------------- cards

ICONS = {
    # icones simples de 16x16 (contorno), desenhados no proprio SVG
    "contrib": '<path d="M3 13V8M8 13V3M13 13V6" stroke-width="2" stroke-linecap="round"/>',
    "commit": '<circle cx="8" cy="8" r="3" stroke-width="1.8"/><path d="M1 8h4M11 8h4" stroke-width="1.8" stroke-linecap="round"/>',
    "pr": '<circle cx="4" cy="3.5" r="1.8" stroke-width="1.6"/><circle cx="4" cy="12.5" r="1.8" stroke-width="1.6"/><circle cx="12" cy="12.5" r="1.8" stroke-width="1.6"/><path d="M4 5.3v5.4M12 10.7V6a2 2 0 0 0-2-2H7.5" stroke-width="1.6" stroke-linecap="round"/>',
    "repo": '<path d="M3 2.5h8.5a1 1 0 0 1 1 1V13H4a1 1 0 0 1-1-1z" stroke-width="1.6" stroke-linejoin="round"/><path d="M3 11a1 1 0 0 1 1-1h8.5" stroke-width="1.6"/>',
    "star": '<path d="M8 1.8l1.9 3.9 4.3.6-3.1 3 .7 4.3L8 11.6l-3.8 2 .7-4.3-3.1-3 4.3-.6z" stroke-width="1.5" stroke-linejoin="round"/>',
    "issue": '<circle cx="8" cy="8" r="6" stroke-width="1.6"/><circle cx="8" cy="8" r="1.2" stroke-width="1.6"/>',
}


def stats_svg(user):
    c = user["contributionsCollection"]
    repos = user["repositories"]
    rows = [
        ("contrib", "Contribuições no último ano", c["contributionCalendar"]["totalContributions"]),
        ("commit", "Commits no último ano", c["totalCommitContributions"] + c["restrictedContributionsCount"]),
        ("pr", "Pull requests no último ano", c["totalPullRequestContributions"]),
        ("issue", "Issues no último ano", c["totalIssueContributions"]),
        ("repo", "Repositórios públicos", repos["totalCount"]),
        ("star", "Estrelas recebidas", sum(r["stargazerCount"] for r in repos["nodes"])),
    ]
    rows = [r for r in rows if r[2]][:5]  # zerados ficam de fora
    body = ""
    for i, (icon, label, value) in enumerate(rows):
        y = 74 + i * 26
        body += (
            f'<g class="fade" style="animation-delay:{0.15 + i * 0.15:.2f}s">'
            f'<g transform="translate(24 {y - 12})" fill="none" stroke="{ACCENT}">{ICONS[icon]}</g>'
            f'<text class="label" x="50" y="{y}">{escape(label)}</text>'
            f'<text class="value" x="396" y="{y}" text-anchor="end">{num(value)}</text></g>'
        )
    return card(420, 200, "Atividade no GitHub", body)


def streak_svg(user):
    days = days_of(user)
    total = user["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    current, longest = streaks(days)
    r, cx, cy = 40, 210, 112
    circ = 2 * 3.14159 * r
    frac = min(current / longest, 1) if longest else 0
    body = (
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#30363d" stroke-width="8"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#grad)" stroke-width="8" stroke-linecap="round" '
        f'stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ:.1f}" transform="rotate(-90 {cx} {cy})">'
        f'<animate attributeName="stroke-dashoffset" from="{circ:.1f}" to="{circ * (1 - frac):.1f}" dur="1.6s" begin="0.2s" fill="freeze" '
        'calcMode="spline" keyTimes="0;1" keySplines=".2 .8 .2 1"/></circle>'
        f'<g class="fade" style="animation-delay:.4s"><text class="big" x="{cx}" y="{cy + 10}" text-anchor="middle">{num(current)}</text></g>'
        f'<g class="fade" style="animation-delay:.6s"><text class="label" x="{cx}" y="{cy + 66}" text-anchor="middle">Sequência atual (dias)</text></g>'
        f'<g class="fade" style="animation-delay:.2s"><text class="big" x="78" y="{cy + 10}" text-anchor="middle">{num(total)}</text>'
        f'<text class="label" x="78" y="{cy + 36}" text-anchor="middle">Contribuições</text>'
        f'<text class="label" x="78" y="{cy + 53}" text-anchor="middle">no último ano</text></g>'
        f'<g class="fade" style="animation-delay:.8s"><text class="big" x="342" y="{cy + 10}" text-anchor="middle">{num(longest)}</text>'
        f'<text class="label" x="342" y="{cy + 36}" text-anchor="middle">Maior sequência</text>'
        f'<text class="label" x="342" y="{cy + 53}" text-anchor="middle">(dias)</text></g>'
    )
    return card(420, 200, "Sequência de contribuições", body)


def activity_svg(user):
    days = days_of(user)
    last = max(d for d, _ in days)
    # ultimos 12 meses, incluindo o mes atual (parcial)
    months = []
    y, m = last.year, last.month
    for _ in range(12):
        months.append((y, m))
        y, m = (y, m - 1) if m > 1 else (y - 1, 12)
    months.reverse()
    totals = {k: 0 for k in months}
    for d, n in days:
        if (d.year, d.month) in totals:
            totals[(d.year, d.month)] += n

    w, h = 860, 260
    left, right, top, bottom = 40, 24, 64, 214
    plot_w, plot_h = w - left - right, bottom - top
    peak = max(totals.values()) or 1
    slot = plot_w / len(months)
    bar_w = slot - 18
    body = (
        f'<line x1="{left}" y1="{bottom}" x2="{w - right}" y2="{bottom}" stroke="#30363d" stroke-width="1"/>'
        f'<text class="small" x="{w - 24}" y="38" text-anchor="end">mês atual parcial · até {last.day:02d}/{last.month:02d}</text>'
    )
    peak_key = max(totals, key=totals.get)
    for i, key in enumerate(months):
        val = totals[key]
        bh = max(plot_h * val / peak, 2 if val else 0)
        x = left + i * slot + 9
        delay = 0.1 + i * 0.06
        if bh:
            r = min(4, bar_w / 2, bh)
            # barra com topo arredondado (4px) e base reta na linha de base
            path = (
                f"M{x:.1f},{bottom} V{bottom - bh + r:.1f} Q{x:.1f},{bottom - bh:.1f} {x + r:.1f},{bottom - bh:.1f} "
                f"H{x + bar_w - r:.1f} Q{x + bar_w:.1f},{bottom - bh:.1f} {x + bar_w:.1f},{bottom - bh + r:.1f} V{bottom} Z"
            )
            body += (
                f'<path d="{path}" fill="{ACCENT}" style="transform-origin:{x:.1f}px {bottom}px;'
                f'transform:scaleY(0);animation:grow .9s cubic-bezier(.2,.8,.2,1) {delay:.2f}s forwards">'
                f"<title>{MONTHS[key[1] - 1]}/{key[0]}: {num(val)} contribuições</title></path>"
            )
        if key == peak_key or i == len(months) - 1:
            body += (
                f'<g class="fade" style="animation-delay:{delay + 0.6:.2f}s">'
                f'<text class="value" x="{x + bar_w / 2:.1f}" y="{bottom - bh - 8:.1f}" text-anchor="middle">{num(val)}</text></g>'
            )
        label = MONTHS[key[1] - 1] + (f" {str(key[0])[2:]}" if key[1] == 1 or i == 0 else "")
        body += f'<text class="small" x="{x + bar_w / 2:.1f}" y="{bottom + 20}" text-anchor="middle">{label}</text>'
    extra = "<style>@keyframes grow { to { transform: scaleY(1); } }</style>"
    return card(w, h, "Contribuições por mês · últimos 12 meses", extra + body)


def wrap(text, limit):
    lines, cur = [], ""
    for word in text.split():
        if len(cur) + len(word) + 1 > limit and cur:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    if cur:
        lines.append(cur)
    return lines


def project_svg(repo, desc, tags):
    w, h = 420, 190
    lang = repo["primaryLanguage"] or {"name": "", "color": "#8b949e"}
    body = '<g class="fade" style="animation-delay:.1s">'
    for i, line in enumerate(wrap(desc, 52)[:4]):
        body += f'<text class="desc" x="24" y="{66 + i * 20}">{escape(line)}</text>'
    body += "</g>"
    x = 24
    body += '<g class="fade" style="animation-delay:.35s">'
    for tag in tags:
        tw = len(tag) * 7 + 18
        body += (
            f'<rect x="{x}" y="{h - 46}" width="{tw}" height="22" rx="11" fill="#7c3aed" fill-opacity=".18" stroke="#7c3aed" stroke-opacity=".5"/>'
            f'<text class="chip" x="{x + tw / 2}" y="{h - 31}" text-anchor="middle">{escape(tag)}</text>'
        )
        x += tw + 8
    body += "</g>"
    extras = []
    if repo["stargazerCount"]:
        extras.append(f"★ {num(repo['stargazerCount'])}")
    if repo["forkCount"]:
        extras.append(f"⑂ {num(repo['forkCount'])}")
    if lang["name"]:
        body += (
            f'<circle cx="{w - 24 - 6 - len(lang["name"]) * 7}" cy="34" r="5" fill="{lang["color"]}"/>'
            f'<text class="small" x="{w - 24}" y="38" text-anchor="end">{escape(lang["name"])}</text>'
        )
    if extras:
        body += f'<text class="small" x="{w - 24}" y="{h - 31}" text-anchor="end">{"  ".join(extras)}</text>'
    return card(w, h, repo["name"], body)


def main():
    user = fetch()
    os.makedirs(OUT, exist_ok=True)
    files = {
        "stats.svg": stats_svg(user),
        "streak.svg": streak_svg(user),
        "activity.svg": activity_svg(user),
    }
    by_name = {r["name"]: r for r in user["repositories"]["nodes"]}
    for name, desc, tags in PROJECTS:
        if name in by_name:
            files[f"project-{name}.svg"] = project_svg(by_name[name], desc, tags)
    for name, svg in files.items():
        path = os.path.join(OUT, name)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(svg)
        print(f"gerado {path}")


if __name__ == "__main__":
    main()
