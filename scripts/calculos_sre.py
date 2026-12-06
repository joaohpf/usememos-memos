"""Calculos da Etapa 3 (Regra dos 50%) e da Etapa 4 (Error Budget e Burn Rate).

Uso: python scripts/calculos_sre.py
"""
import csv
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

# Etapa 3 - Regra dos 50% (Ops Cap)
with open(RAIZ / "dados" / "amostragem.csv", encoding="utf-8") as f:
    itens = list(csv.DictReader(f))
n = len(itens)
ops = sum(1 for i in itens if i["classificacao"] == "OPS")
eng = n - ops
print(f"Amostra: {n} itens | Ops/Bug: {ops} ({ops / n:.0%}) | Eng/Automacao: {eng} ({eng / n:.0%})")
for janela in "ABC":
    sub = [i for i in itens if i["janela"] == janela]
    o = sum(1 for i in sub if i["classificacao"] == "OPS")
    print(f"  Janela {janela}: {len(sub)} itens, Ops {o / len(sub):.0%}")
print("Limite de 50% ultrapassado?", "Sim" if ops / n > 0.5 else "Nao")

# Etapa 4 - Error Budget e Burn Rate
MINUTOS_MES = 30 * 24 * 60  # 43.200 min
SLO = 0.999
budget_pct = 1 - SLO
budget_min = MINUTOS_MES * budget_pct
consumido = 0.40 * budget_min
esperado_7d = 7 / 30
burn_rate = 0.40 / esperado_7d
print(f"\nError Budget: {budget_pct:.1%} = {budget_min:.1f} min/mes")
print(f"Semana 1 (40%): {consumido:.2f} min consumidos; esperado em 7 dias: {esperado_7d:.2%}")
print(f"Burn Rate: {burn_rate:.2f}x | budget esgota no dia {30 / burn_rate:.1f} se o ritmo continuar")
