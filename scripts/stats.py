"""Gera o card de atividade do perfil (stats.svg).

Usa so a biblioteca padrao. Le o token em GITHUB_TOKEN e o usuario em
GITHUB_USER (padrao: Ailer20). Escreve os arquivos na pasta passada como
argumento (padrao: dist).

As contribuicoes em repositorios privados entram nos totais quando a opcao
"Private contributions" esta ligada no perfil.
"""

import json
import os
import sys
import urllib.request
from html import escape

USER = os.environ.get("GITHUB_USER", "Ailer20")
TOKEN = os.environ["GITHUB_TOKEN"]
OUT = sys.argv[1] if len(sys.argv) > 1 else "dist"


QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      totalPullRequestContributions
      contributionCalendar { totalContributions }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        name
        stargazerCount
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


STYLE = """
<style>
  .bg { fill: #ffffff; stroke: #d0d7de; }
  .title { font: 600 16px 'Segoe UI', Ubuntu, sans-serif; fill: #0969da; }
  .label { font: 400 13px 'Segoe UI', Ubuntu, sans-serif; fill: #57606a; }
  .value { font: 600 13px 'Segoe UI', Ubuntu, sans-serif; fill: #24292f; }
  @media (prefers-color-scheme: dark) {
    .bg { fill: #0d1117; stroke: #30363d; }
    .title { fill: #58a6ff; }
    .label { fill: #8b949e; }
    .value { fill: #e6edf3; }
  }
</style>
"""

WIDTH = 420


def card(height, title, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
        f'viewBox="0 0 {WIDTH} {height}" role="img" aria-label="{escape(title)}">'
        f"<title>{escape(title)}</title>{STYLE}"
        f'<rect class="bg" x="0.5" y="0.5" rx="6" width="{WIDTH - 1}" height="{height - 1}"/>'
        f'<text class="title" x="24" y="34">{escape(title)}</text>'
        f"{body}</svg>\n"
    )


def stats_svg(user):
    c = user["contributionsCollection"]
    rows = [
        ("Contribuições no último ano", c["contributionCalendar"]["totalContributions"]),
        ("Commits no último ano", c["totalCommitContributions"] + c["restrictedContributionsCount"]),
        ("Pull requests no último ano", c["totalPullRequestContributions"]),
        ("Repositórios públicos", user["repositories"]["totalCount"]),
        ("Estrelas recebidas", sum(r["stargazerCount"] for r in user["repositories"]["nodes"])),
    ]
    # Linhas zeradas (ex.: estrelas) ficam de fora ate terem valor.
    rows = [row for row in rows if row[1]]
    body = ""
    for i, (label, value) in enumerate(rows):
        y = 68 + i * 26
        shown = f"{value:,}".replace(",", ".")
        body += (
            f'<text class="label" x="24" y="{y}">{escape(label)}</text>'
            f'<text class="value" x="{WIDTH - 24}" y="{y}" text-anchor="end">{shown}</text>'
        )
    return card(68 + len(rows) * 26, "Atividade no GitHub", body)



def main():
    user = fetch()
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "stats.svg")
    with open(path, "w", encoding="utf-8") as f:
        f.write(stats_svg(user))
    print(f"gerado {path}")


if __name__ == "__main__":
    main()
