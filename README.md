# Trabalho Prático N3 — Análise DevOps e Google SRE do `usememos/memos`

**Disciplina:** Processo de Software — Engenharia de Software (UniRV) · **Prof.:** Me. Sergio Souza Novak
**Aluno:** João Henrique Porfirio Firmiano · **Coleta das evidências:** 06/12/2026

Auditoria de confiabilidade (SRE) do projeto open-source [usememos/memos](https://github.com/usememos/memos), app de anotações auto-hospedado (Go + React, SQLite/MySQL/MariaDB/PostgreSQL, Docker). O trabalho é investigativo: nenhum código do Memos foi alterado. Os scripts deste repositório só organizam os dados coletados, fazem os cálculos e preenchem os templates.

## Entregas

| # | Entrega | Etapas | Word | PDF |
|---|---------|--------|------|-----|
| 1 | Relatório Técnico Completo | 1 a 5 | [docx](entregas/01_Relatorio_Completo_Trabalho_N3.docx) | [pdf](entregas/01_Relatorio_Completo_Trabalho_N3.pdf) |
| 2 | Mapeamento de Automação, Amostragem e Kanban SRE | 2 e 3 | [docx](entregas/02_Mapeamento_Automacao_e_Amostragem_SRE.docx) | [pdf](entregas/02_Mapeamento_Automacao_e_Amostragem_SRE.pdf) |
| 3 | Contrato SLI/SLO/SLA, Error Budget e Plantão | 4 | [docx](entregas/03_Contrato_SLI_SLO_SLA_e_Plantao.docx) | [pdf](entregas/03_Contrato_SLI_SLO_SLA_e_Plantao.pdf) |
| 4 | Postmortem Blameless | 5 | [docx](entregas/04_Postmortem_Blameless.docx) | [pdf](entregas/04_Postmortem_Blameless.pdf) |

## Resultados principais

- **Automação (Etapa 2):** 8 workflows reais em [`.github/workflows`](https://github.com/usememos/memos/tree/main/.github/workflows): testes de backend em 4 bancos, testes de frontend com Playwright, lint de protobuf, imagem `canary` a cada push, release multiplataforma por tag, teste de upgrade, `stale` diário e deploy da demo. Releases quase semanais (26.11.1 → 26.11.3), com pre-releases `-rc` e canary. Ainda são manuais: o corte da tag, as dependências, a triagem e as traduções.
- **Carga operacional (Etapa 3):** amostra estratificada de 25 dos 248 itens dos últimos 60 dias → **52% Ops / 48% Engenharia**. Enquadramento: **Cenário 3 (~50/50)**. A válvula de segurança não é acionada agora; recomenda-se nova amostragem em 30 dias.
- **Confiabilidade (Etapa 4):** SLO 99,9% ≥ SLA 99,5% → Error Budget de **43,2 min/mês**. Na simulação, 40% consumidos em 7 dias = 17,28 min → **Burn Rate 1,71x**. Matriz com 6 eventos: 3 Pager, 2 Ticket e 1 Log.
- **Postmortem (Etapa 5):** [#6603](https://github.com/usememos/memos/issues/6603). Na 26.11.1, a migração de banco falhava no MariaDB (`Unknown column 'IS_VISIBLE'`) e a instância não subia. Correção: [#6571](https://github.com/usememos/memos/pull/6571) e [#6572](https://github.com/usememos/memos/pull/6572), publicadas na 26.11.2. MTTR da issue: 19 h 09 min. Do primeiro relato até a versão stable corrigida: ~6 dias.

## Estrutura

```
entregas/     4 entregas preenchidas (.docx e .pdf)
templates/    templates originais fornecidos pelo professor
dados/        amostragem.csv (25 itens classificados) e releases.csv (tags)
evidencias/   kanban_sre.png e linha_do_tempo_releases.png
scripts/      calculos_sre.py, gerar_figuras.py, preencher_templates.py, conteudo.py, docxfill.py
```

## Como reproduzir

```bash
pip install python-docx matplotlib
python scripts/calculos_sre.py         # Regra dos 50%, Error Budget e Burn Rate
python scripts/gerar_figuras.py        # Kanban e linha do tempo
python scripts/preencher_templates.py  # gera entregas/*.docx
```

> Antes de enviar ao Classroom, complete o RA e a turma no relatório 01 e insira as capturas de tela no Anexo A (Actions, Releases, issue #6603 e PR #6571).
