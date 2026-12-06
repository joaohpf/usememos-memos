"""Preenche os 4 templates do Trabalho N3 com o conteúdo de scripts/conteudo.py.

Uso: python scripts/preencher_templates.py   (gera os .docx em entregas/)
"""
import sys
from pathlib import Path

import docx

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conteudo as C  # noqa: E402
from docxfill import add_picture_after, ensure_rows, fill_table, remove, set_cell, set_paragraph  # noqa: E402

RAIZ = C.RAIZ
TPL = RAIZ / "templates"
OUT = RAIZ / "entregas"
EVID = RAIZ / "evidencias"
OUT.mkdir(exist_ok=True)
REPO_LINK = f"[{C.R}]({C.R})"


def amostra_rows(classif_style):
    rows = []
    for idx, i in enumerate(C.amostra(), 1):
        if classif_style == "x":
            cl = "[X] Ops/Bug (Toil)   [ ] Eng/Automação" if i["classificacao"] == "OPS" \
                else "[ ] Ops/Bug (Toil)   [X] Eng/Automação"
        else:
            cl = "**Ops/Bug (Toil)**" if i["classificacao"] == "OPS" else "**Engenharia/Automação**"
        rows.append([str(idx), C.item_link(i), i["tipo"], cl, i["status"]])
    return rows


def resumo_numeros():
    itens = C.amostra()
    n = len(itens)
    ops = sum(1 for i in itens if i["classificacao"] == "OPS")
    return n, ops, n - ops


def automacoes_rows(cols):
    rows = []
    for k, (arq, gat, exe, toil) in enumerate(C.AUTOMACOES, 1):
        rows.append([str(k), C.wf(arq), gat, exe, toil] if cols == 5 else [str(k), C.wf(arq), gat, toil])
    return rows


# ------------------------------------------------------------------ 02 Mapeamento
def build_02():
    d = docx.Document(TPL / "02_Template_Mapeamento_Automacao_e_Amostragem_SRE.docx")
    t = d.tables
    fill_table(t[0], [[C.ALUNO, f"[{C.PROJETO}]({C.R})", REPO_LINK, C.DATA]])
    ensure_rows(t[1], 1 + len(C.AUTOMACOES))
    fill_table(t[1], automacoes_rows(5))
    ensure_rows(t[2], 26)
    fill_table(t[2], amostra_rows("x"))
    n, ops, eng = resumo_numeros()
    fill_table(t[3], [
        [None, None, f"**{n} itens** (de 248 criados em 07/10–06/12/2026)"],
        [None, None, f"{ops} ÷ {n} × 100 = **{ops / n:.0%}**"],
        [None, None, f"{eng} ÷ {n} × 100 = **{eng / n:.0%}**"],
        [None, None, "**Sim**, por margem pequena (52% > 50%)"],
        [None, None, "**Cenário 3 — Equilíbrio ~50/50**, com leve excesso de Ops"],
        [None, None, C.VALVULA],
    ])
    rows, fills = C.kanban_rows(4)
    fill_table(t[4], rows, fills=fills)
    # nota de método e figura do Kanban
    note = d.add_paragraph()
    note.add_run(C.METODO_AMOSTRA).italic = True
    t[2]._tbl.addprevious(note._p)
    note2 = d.add_paragraph()
    set_paragraph(note2, C.SENSIBILIDADE)
    t[3]._tbl.addnext(note2._p)
    add_picture_after(d, t[4], EVID / "kanban_sre.png", 16.5,
                      "Figura 1 — Quadro Kanban SRE com itens reais (vermelho = OPS, azul = ENG). "
                      "Gerado por scripts/gerar_figuras.py.")
    d.save(OUT / "02_Mapeamento_Automacao_e_Amostragem_SRE.docx")


# ------------------------------------------------------------------ 03 Contrato
def build_03():
    d = docx.Document(TPL / "03_Template_Contrato_SLI_SLO_SLA_e_Plantao.docx")
    t = d.tables
    fill_table(t[0], [[C.ALUNO, f"Memos — [{C.PROJETO}]({C.R})", None, C.DATA]])
    fill_table(t[2], [
        [None, C.SLI1, C.SLI_JUST["sli1"]],
        [None, C.SLI2, C.SLI_JUST["sli2"]],
        [None, C.SLO, C.SLI_JUST["slo"]],
        [None, C.SLA, C.SLI_JUST["sla"]],
    ])
    set_cell(t[3].rows[0].cells[0], ["**Por que 100% de disponibilidade é a meta errada?**"] + C.POR_QUE_100)
    fill_table(t[4], [[None, None, C.EB["budget"]], [None, None, C.EB["min"]],
                      [None, None, C.EB["sim"]], [None, None, C.EB["burn"]]])
    fill_table(t[5], [[None, x] for x in C.FREEZE_FAIXAS])
    freeze = d.add_paragraph()
    set_paragraph(freeze, "**Política de Release Freeze (100% do budget):** " + C.FREEZE)
    t[5]._tbl.addnext(freeze._p)
    fill_table(t[6], [[str(k), e, dest, j] for k, (e, dest, j) in enumerate(C.ALERTAS, 1)])
    set_cell(t[7].rows[0].cells[0], C.PLANTAO)
    d.save(OUT / "03_Contrato_SLI_SLO_SLA_e_Plantao.docx")


# ------------------------------------------------------------------ 04 Postmortem
def build_04():
    d = docx.Document(TPL / "04_Template_Postmortem_Blameless.docx")
    t = d.tables
    m = C.PM_META
    fill_table(t[1], [
        [None, C.ALUNO],
        [None, f"{C.PROJETO} — {REPO_LINK}"],
        [None, m["titulo"]],
        [None, m["link"]],
        [None, m["abertura"]],
        [None, m["fechamento"]],
        [None, m["mttr"]],
        [None, m["sev"]],
    ])
    set_cell(t[2].rows[0].cells[0], C.PM_RESUMO)
    set_cell(t[3].rows[0].cells[0], C.PM_IMPACTO)
    ensure_rows(t[4], 1 + len(C.PM_CRONO))
    fill_table(t[4], [[f"{h} UTC", e] for h, e in C.PM_CRONO])
    set_cell(t[5].rows[0].cells[0], C.PM_CAUSA)
    ensure_rows(t[6], 1 + len(C.PM_ACOES))
    fill_table(t[6], [[str(k), *a] for k, a in enumerate(C.PM_ACOES, 1)])
    fill_table(t[7], [[["• " + x for x in col] for col in C.PM_LICOES]])
    d.save(OUT / "04_Postmortem_Blameless.docx")


# ------------------------------------------------------------------ 01 Relatório completo
def build_01():
    d = docx.Document(TPL / "01_Modelo_Relatorio_Completo_Trabalho_N3.docx")
    t = d.tables
    remove(t[0])  # caixa de instruções (o modelo pede para apagar antes de exportar)
    t = d.tables
    for p in list(d.paragraphs):
        if p.text.startswith(("Liste pelo menos 4", "Preencha 20 a 30", "Preencha os cartões")):
            remove(p)
    fill_table(t[0], [
        [None, f"{C.ALUNO} — RA: ________"],
        [None, "Processo de Software — Engenharia de Software (UniRV) — Turma: ______ — 2º semestre/2026"],
        [None, f"[{C.PROJETO}]({C.R})"],
        [None, REPO_LINK],
        [None, C.DATA],
    ])
    fill_table(t[1], [[None, v] for _, v in C.PROJETO_LINHAS])
    fill_table(t[2], [[None, a, b] for _, a, b in C.COMPARACAO])
    ensure_rows(t[3], 1 + len(C.AUTOMACOES))
    fill_table(t[3], automacoes_rows(4))
    set_cell(t[4].rows[0].cells[0], C.RELEASES_TEXTO)
    add_picture_after(d, t[4], EVID / "linha_do_tempo_releases.png", 16,
                      "Figura 1 — Linha do tempo das tags de release (dados de dados/releases.csv). "
                      f"Captura de tela da aba Releases: {C.R}/releases")
    # 3.1 amostragem
    ensure_rows(t[5], 26)
    fill_table(t[5], amostra_rows("texto"))
    note = d.add_paragraph()
    note.add_run(C.METODO_AMOSTRA).italic = True
    t[5]._tbl.addprevious(note._p)
    n, ops, eng = resumo_numeros()
    fill_table(t[6], [
        [None, f"**{n} itens** (≈10% dos 248)", "Período observado: últimos 60 dias (07/10 a 06/12/2026)"],
        [None, f"**{ops} itens — {ops / n:.0%}**", "Limite máximo de 50%: ultrapassado por 2 p.p. "
                                                     "(janelas: A 44%, B 25%, C 88%)"],
        [None, f"**{eng} itens — {eng / n:.0%}**", "Abaixo do mínimo recomendado de 50% por 2 p.p. "
                                                     + C.SENSIBILIDADE],
        [None, "**Cenário 3 — Equilíbrio ~50/50**",
         "Não é sistema maduro (Ops bem acima de 20%) nem sobrecarga estrutural (excesso pontual e concentrado "
         "na janela pós-release)."],
        [None, "**Não (por ora)**", C.VALVULA],
    ])
    rows, fills = C.kanban_rows(3)
    fill_table(t[7], rows, fills=fills)
    add_picture_after(d, t[7], EVID / "kanban_sre.png", 16,
                      "Figura 2 — Quadro Kanban SRE completo (vermelho = [OPS], azul = [ENG]).")
    # Etapa 4
    fill_table(t[8], [[None, C.SLI1], [None, C.SLI2], [None, C.SLO], [None, C.SLA], [None, C.POR_QUE_100]])
    fill_table(t[9], [[None, C.EB["budget"]], [None, C.EB["min"]], [None, [C.EB["sim"], C.EB["burn"]]],
                      [None, [C.FREEZE, "**0–50%:** " + C.FREEZE_FAIXAS[0], "**51–99%:** " + C.FREEZE_FAIXAS[1]]]])
    fill_table(t[10], [[str(k), e, dest, j] for k, (e, dest, j) in enumerate(C.ALERTAS, 1)])
    set_cell(t[11].rows[0].cells[0], C.PLANTAO)
    # Etapa 5
    m = C.PM_META
    fill_table(t[12], [[None, m["titulo"] + " (" + m["sev"] + ")"], [None, m["link"]],
                       [None, f"Abertura: {m['abertura']} | Fechamento: {m['fechamento']} | MTTR: {m['mttr']}"]])
    fill_table(t[13], [
        [None, C.PM_RESUMO],
        [None, C.PM_IMPACTO],
        [None, [f"**{h} UTC** — {e}" for h, e in C.PM_CRONO]],
        [None, C.PM_CAUSA],
        [None, [f"**{k}. [{a[1]} | {a[2]} | {a[3]}]** {a[0]}" for k, a in enumerate(C.PM_ACOES, 1)]],
        [None, ["**Funcionou bem:** " + " ".join(C.PM_LICOES[0]),
                "**Precisa melhorar:** " + " ".join(C.PM_LICOES[1]),
                "**Onde tivemos sorte:** " + " ".join(C.PM_LICOES[2])]],
    ])
    # remove a quebra de página antes da seção 4.3 (evita página em branco depois da tabela 4.2)
    from docx.oxml.ns import qn
    sec43 = next(p for p in d.paragraphs if p.text.startswith("4.3"))
    prev = sec43._p.getprevious()
    while prev is not None and prev.tag == qn("w:p"):
        for br in prev.iter(qn("w:br")):
            if br.get(qn("w:type")) == "page":
                br.getparent().remove(br)
        prev = prev.getprevious()
    # Anexo de evidências (cabeçalho com o mesmo estilo dos títulos de etapa)
    import copy
    etapa5 = next(p for p in d.paragraphs if p.text.startswith("Etapa 5"))
    h_el = copy.deepcopy(etapa5._p)
    d.element.body.insert(len(d.element.body) - 1, h_el)
    h = docx.text.paragraph.Paragraph(h_el, etapa5._parent)
    for r in h.runs[1:]:
        r._r.getparent().remove(r._r)
    h.runs[0].text = "Anexo A — Links das evidências e capturas de tela"
    for br in h_el.iter(qn("w:br")):
        br.getparent().remove(br)
    ev = [
        ("Aba Actions (execuções dos workflows)", f"{C.R}/actions"),
        ("Diretório .github/workflows", f"{C.R}/tree/main/.github/workflows"),
        ("Aba Releases / Tags", f"{C.R}/releases"),
        ("Issue do postmortem (#6603)", f"{C.R}/issues/6603"),
        ("PR de correção (#6571) e PR de testes MariaDB (#6572)", f"{C.R}/pull/6571"),
    ]
    for label, url in ev:
        p = d.add_paragraph(style=None)
        set_paragraph(p, f"• {label}: [{url}]({url})")
    p = d.add_paragraph()
    p.add_run("Capturas de tela: inserir abaixo os prints das páginas listadas (Actions, Releases, issue #6603 e "
              "PR #6571), conforme exigido nas diretrizes.").italic = True
    d.save(OUT / "01_Relatorio_Completo_Trabalho_N3.docx")


if __name__ == "__main__":
    build_01()
    build_02()
    build_03()
    build_04()
    print("Entregas geradas em", OUT)
