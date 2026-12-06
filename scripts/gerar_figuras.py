"""Gera as figuras do relatorio: Quadro Kanban SRE e linha do tempo de releases.

Uso: python scripts/gerar_figuras.py  (requer matplotlib)
"""
import csv
import textwrap
from datetime import date
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "evidencias"
SAIDA.mkdir(exist_ok=True)

OPS = ("#FDE8E6", "#C0392B")   # fundo, borda
ENG = ("#E6F0FB", "#1F5FA8")

KANBAN = {
    "Backlog": [
        ("ENG", 6647, "Auto Save Memo"),
        ("OPS", 6529, "Fotos do picker não entram no corpo do memo"),
        ("ENG", 6640, "Anexos Excalidraw editáveis"),
        ("ENG", 6527, "Botão reblur / unblur fixo"),
    ],
    "Em Progresso": [
        ("OPS", 6720, "memo export failed (correção no PR #6721)"),
        ("ENG", 6531, "PWA Web Share Target"),
        ("ENG", 6642, "QA Agent: testes gerados [NOT-READY]"),
        ("OPS", 6725, "Timeout de provedores de IA locais"),
    ],
    "Em Revisão": [
        ("OPS", 6721, "Export com media types inválidos"),
        ("ENG", 6641, "SBOM attestations nas imagens Docker"),
        ("OPS", 6724, "Copiar memo como texto puro"),
        ("OPS", 6717, "Sugestão de tags ao editar memo"),
    ],
    "Concluído": [
        ("ENG", 6533, "Desenhos com @usememos/canvas"),
        ("OPS", 6526, "Estado mais novo em mudanças simultâneas"),
        ("ENG", 6719, "Responder comentário específico"),
        ("OPS", 6644, "Decodificar escapes em snippets"),
    ],
}


def kanban():
    fig, ax = plt.subplots(figsize=(12, 6.2), dpi=150)
    ax.set_xlim(0, 4)
    ax.set_ylim(0, 5.4)
    ax.axis("off")
    for c, (coluna, cartoes) in enumerate(KANBAN.items()):
        ax.add_patch(FancyBboxPatch((c + 0.04, 0.05), 0.92, 5.25, boxstyle="round,pad=0.01",
                                    fc="#F4F6F5", ec="#C8D6CE"))
        ax.text(c + 0.5, 5.05, coluna, ha="center", va="center", fontsize=13, weight="bold", color="#1E3A2F")
        for r, (tipo, num, titulo) in enumerate(cartoes):
            fundo, borda = OPS if tipo == "OPS" else ENG
            y = 4.6 - r * 1.12
            ax.add_patch(FancyBboxPatch((c + 0.1, y - 0.86), 0.8, 0.86, boxstyle="round,pad=0.015",
                                        fc=fundo, ec=borda, lw=1.6))
            ax.text(c + 0.14, y - 0.14, f"[{tipo}] #{num}", fontsize=10, weight="bold", color=borda, va="top")
            ax.text(c + 0.14, y - 0.4, "\n".join(textwrap.wrap(titulo, 25)), fontsize=8.6, color="#222", va="top")
    fig.text(0.5, 0.005, "Vermelho = [OPS] Bugs/Suporte/Toil   |   Azul = [ENG] Engenharia/Automação/Melhoria   "
             "|   Itens reais de github.com/usememos/memos", ha="center", fontsize=9, color="#444")
    fig.savefig(SAIDA / "kanban_sre.png", bbox_inches="tight")
    plt.close(fig)


def releases():
    with open(RAIZ / "dados" / "releases.csv", encoding="utf-8") as f:
        linhas = list(csv.DictReader(f))
    cores = {"pre-release": "#E08E0B", "estável": "#1F7A4D", "patch": "#C0392B"}
    fig, ax = plt.subplots(figsize=(11, 3.2), dpi=150)
    inicio = date(2026, 10, 5)
    for i, l in enumerate(linhas):
        d = date.fromisoformat(l["data"])
        x = (d - inicio).days
        y = 1 if i % 2 == 0 else -1
        ax.plot([x, x], [0, y * 0.75], color=cores[l["tipo"]], lw=1.5)
        ax.scatter([x], [0], s=60, color=cores[l["tipo"]], zorder=3)
        ax.text(x, y * 0.85, f"{l['tag']}\n{d.strftime('%d/%m')}", ha="center",
                va="bottom" if y > 0 else "top", fontsize=8.5)
    ax.axhline(0, color="#888", lw=1)
    ax.axvspan((date(2026, 11, 16) - inicio).days, (date(2026, 11, 22) - inicio).days,
               color="#C0392B", alpha=0.12)
    ax.text((date(2026, 11, 19) - inicio).days, -1.55, "Incidente MariaDB (#6603)",
            ha="center", fontsize=8, color="#C0392B")
    for k, v in cores.items():
        ax.scatter([], [], color=v, label=k)
    ax.legend(loc="upper left", fontsize=8, frameon=False, ncol=3)
    ax.set_ylim(-1.8, 1.9)
    ax.set_xlim(-2, 62)
    ax.axis("off")
    ax.set_title("Tags de release do usememos/memos (out-dez/2026)", fontsize=11)
    fig.savefig(SAIDA / "linha_do_tempo_releases.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    kanban()
    releases()
    print("Figuras geradas em", SAIDA)
