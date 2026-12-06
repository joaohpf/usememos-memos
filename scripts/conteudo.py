"""Conteúdo das respostas do Trabalho Prático N3 (Processo de Software) sobre o projeto usememos/memos.

Todos os números de issues, PRs, workflows e tags foram coletados em 06/12/2026 no repositório
https://github.com/usememos/memos (API pública do GitHub e clone do código).
"""
import csv
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
R = "https://github.com/usememos/memos"

ALUNO = "João Henrique Porfirio Firmiano"
DATA = "06/12/2026"
PROJETO = "usememos/memos"


def wf(nome):
    return f"[{nome}]({R}/blob/main/.github/workflows/{nome})"


def iss(n, label=None):
    return f"[{label or '#' + str(n)}]({R}/issues/{n})"


def pr(n, label=None):
    return f"[{label or '#' + str(n)}]({R}/pull/{n})"


def tag(t):
    return f"[{t}]({R}/releases/tag/{t})"


# ---------------------------------------------------------------- Etapa 1
PROJETO_LINHAS = [
    ("Propósito do Software",
     ["Memos é um aplicativo de anotações **open-source e auto-hospedado** (self-hosted). O usuário registra "
      "pensamentos curtos ou textos longos em Markdown numa **linha do tempo pessoal**, organiza por tags e decide "
      "o que fica privado, o que é compartilhado em Spaces (família/amigos) e o que é publicado na web. "
      "Os dados ficam no servidor do próprio usuário ([README.md](" + R + "/blob/main/README.md))."]),
    ("Público-Alvo / Usuários",
     ["Pessoas e pequenos grupos que querem controle total dos próprios dados (comunidade self-hosted/homelab), "
      "times pequenos que usam Spaces compartilhados e desenvolvedores que integram o Memos por API REST, "
      "Connect/gRPC e servidor MCP (ferramentas de IA)."]),
    ("Principais Tecnologias",
     ["**Backend:** Go 1.27 (binário estático único, porta 5230, endpoint /healthz com ping no banco).",
      "**Frontend:** React 19 + TypeScript + Vite (pnpm), testes com Playwright.",
      "**API:** REST em /api e Connect (protobuf validado com buf).",
      "**Banco:** SQLite (padrão), MySQL/MariaDB e PostgreSQL.",
      "**Entrega:** Docker multi-arquitetura (neosmemo/memos e ghcr.io/usememos/memos) a partir de "
      "[scripts/Dockerfile](" + R + "/blob/main/scripts/Dockerfile), binários para Linux/macOS/Windows e "
      "GitHub Actions como CI/CD."]),
    ("Criticidade Operacional",
     ["**Média para uso pessoal, média-alta em produção 24/7 multiusuário.** Fora do ar, ninguém consegue registrar "
      "nem consultar notas, e integrações (Telegram, Web Clipper, MCP) falham. O risco mais grave não é a "
      "indisponibilidade curta, e sim **perda ou corrupção de dados** e **falha de migração no upgrade** — todo o "
      "estado fica em um único volume (~/.memos). O incidente real da Etapa 5 ([#6603](" + R + "/issues/6603)) "
      "mostra esse risco: a instância não subia após a atualização."]),
]

COMPARACAO = [
    ("Forma de Deploy",
     ["Sysadmin baixa o .tar.gz do release, copia por SSH/scp para cada servidor, cria usuário e unit do systemd "
      "à mão, roda migrações e faz backup do ~/.memos de forma ad hoc. Cada atualização é um procedimento manual "
      "com janela de manutenção."],
     ["Pipeline CI/CD: o " + wf("release.yml") + " compila 7 plataformas, gera checksums, publica o GitHub Release "
      "e imagens Docker imutáveis multi-arch. O operador só faz docker pull da tag stable, YY.MM ou canary; "
      "migrações rodam sozinhas no boot e são testadas antes pelo " + wf("upgrade-smoke.yml") + "."]),
    ("Escalabilidade da Equipe",
     ["Crescimento **linear**: cada nova instância, cliente ou banco suportado exige mais horas de sysadmin "
      "(instalar, atualizar, testar upgrade em SQLite/MySQL/MariaDB/PostgreSQL)."],
     ["Crescimento **sublinear**: a mesma automação atende N instâncias. Um único workflow testa upgrade nos 4 "
      "bancos e publica para 3 arquiteturas; o esforço humano fica em engenharia, não em repetição."]),
    ("Gestão de Servidores",
     ["Servidores **snowflake**: versões diferentes de SO, banco (MySQL x MariaDB), variáveis e permissões "
      "configuradas manualmente, sem registro. Divergências só aparecem em produção."],
     ["Infraestrutura padronizada e versionada: Dockerfile multi-stage com Alpine e usuário não-root, "
      "[compose.yaml](" + R + "/blob/main/scripts/compose.yaml), entrypoint testado em CI e matriz de bancos "
      "reproduzível em containers de teste."]),
    ("Relação Dev vs. Ops",
     ["**Muralha da confusão:** devs querem lançar rápido (o projeto lança ~1 versão por semana), Ops querem "
      "estabilidade e respondem com gates burocráticos; devs contornam com atalhos (ex.: hotfix direto no servidor)."],
     ["**class SRE implements interface DevOps:** SRE é a implementação concreta da cultura DevOps — mesmas metas "
      "(automação, medição, responsabilidade compartilhada) com práticas prescritivas: SLO, Error Budget como "
      "árbitro objetivo entre velocidade e estabilidade, limite de 50% de Ops e postmortem sem culpados."]),
]

# ---------------------------------------------------------------- Etapa 2
AUTOMACOES = [
    # arquivo, gatilho, o que executa, toil substituído
    ("backend-tests.yml", "push na main / pull_request (Go, go.mod, store/migration/**)",
     "Verifica go mod tidy e go fix, roda golangci-lint e testes em 4 grupos paralelos (store em SQLite, MySQL, "
     "MariaDB e PostgreSQL; server e internal com -race) e envia cobertura ao Codecov.",
     "Rodar lint e testes à mão, em cada banco, antes de cada merge; revisão manual de estilo."),
    ("frontend-tests.yml", "push na main / pull_request (web/**)",
     "pnpm lint, testes unitários, build de produção e testes de modo offline no Chromium com Playwright.",
     "Testar a interface manualmente no navegador e conferir se o build quebrou."),
    ("proto-linter.yml", "push na main / pull_request (proto/**)",
     "buf lint e checagem de formatação dos arquivos .proto da API.",
     "Revisão manual do contrato da API e da formatação dos protobufs."),
    ("build-canary-image.yml", "push na main",
     "Build do frontend, imagem Docker amd64/arm64 e publicação da tag canary no Docker Hub e GHCR.",
     "Gerar e publicar manualmente builds de desenvolvimento para testadores."),
    ("release.yml", "push de tag de calendário (ex.: 26.11.2) / workflow_dispatch",
     "Chama o upgrade-smoke, compila binários para 7 plataformas, gera checksums SHA-256, publica o GitHub Release "
     "com notas automáticas (marca pre-release em -rc) e as imagens multi-arch com tags versão, mês e stable.",
     "Compilar para cada SO, empacotar, calcular hashes, escrever release notes e publicar imagens à mão."),
    ("upgrade-smoke.yml", "workflow_call (pelo release) / pull_request em migrações / manual",
     "Testa upgrade a partir da última stable em SQLite, MySQL, MariaDB e PostgreSQL, instalação limpa pela "
     "imagem de release e o tratamento de secrets do entrypoint.",
     "Subir bancos e simular upgrade manualmente antes de cada versão."),
    ("stale.yml", "schedule (cron diário 02:17 UTC) / manual",
     "Marca como Stale issues e PRs sem atividade há 30 dias e fecha após mais 7 dias.",
     "Triagem manual do backlog de issues e PRs abandonados."),
    ("demo-deploy.yml", "workflow_dispatch (manual)",
     "Dispara o deploy hook do Render que atualiza a demo pública (demo.usememos.com).",
     "Deploy manual pelo painel do provedor (o disparo, porém, ainda é humano)."),
]

RELEASES_TEXTO = [
    "**Frequência:** desde outubro/2026 o projeto usa versionamento por calendário (YY.MM.N). Nos últimos 60 dias "
    "foram 8 tags: " + tag("26.10-rc.1") + " (09/10), " + tag("26.10.0-rc.2") + " (26/10), " + tag("26.10.0")
    + " (31/10), " + tag("26.11.0") + " (01/11), " + tag("26.11.1") + " (16/11), " + tag("26.11.2") + " (22/11), "
    + tag("26.11.3") + " (28/11) e " + tag("26.12.0-rc.1") + " (02/12). Em novembro o ritmo foi de "
    "aproximadamente **uma versão por semana** — entregas frequentes.",
    "**Pre-releases / canary:** sim. Versões -rc são publicadas como pre-release (o " + wf("release.yml")
    + " lê is_prerelease) e toda mudança na main gera a imagem canary pelo " + wf("build-canary-image.yml")
    + ". As tags Docker stable e YY.MM só avançam em versões estáveis.",
    "**Hotfixes recorrentes:** sim. As versões 26.11.1, 26.11.2 e 26.11.3 são patches: 48 dos 102 commits entre "
    "26.11.0 e 26.11.3 começam com \"fix\". A 26.11.2 foi necessária para levar à versão stable a correção da "
    "falha de migração no MariaDB (" + iss(6603) + ", Etapa 5).",
    "**O que ainda depende de intervenção humana:** (1) decidir e criar a tag de release — uma correção crítica "
    "que entra na main não gera patch automático, e por isso a correção do " + pr(6571) + " levou 6 dias para "
    "chegar à stable; (2) deploy da demo (" + wf("demo-deploy.yml") + " é workflow_dispatch); (3) atualização de "
    "dependências sem Dependabot/Renovate (ex.: " + pr(6655) + " \"bump frontend and Go dependencies\"); "
    "(4) triagem e rotulagem de issues, quase todas sem labels; (5) traduções i18n por PRs manuais (" + pr(6635)
    + ", " + pr(6648) + "); (6) upgrade e backup em cada instância auto-hospedada, feitos pelo próprio operador.",
]

# ---------------------------------------------------------------- Etapa 3


def amostra():
    with open(RAIZ / "dados" / "amostragem.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def item_link(i):
    fn = pr if i["tipo"] == "PR" else iss
    return fn(int(i["numero"]), f"#{i['numero']} — {i['titulo']}")


METODO_AMOSTRA = (
    "Método: amostragem estratificada dos últimos 60 dias (07/10 a 06/12/2026), em que o repositório recebeu "
    "248 issues/PRs (87 + 88 + 73 por janela). Foram tomados os itens mais recentes de cada janela — A: 07/10–07/11 "
    "(9 itens), B: 08/11–25/11 (8 itens) e C: 26/11–06/12 (8 itens). Critério: bug, correção (fix) ou suporte = "
    "Ops/Toil; nova funcionalidade, pedido de feature, testes, CI, desempenho e tradução = Engenharia."
)

KANBAN = {
    "Backlog": [("ENG", 6647, "Auto Save Memo", "i"), ("OPS", 6529, "Fotos do picker não entram no memo", "i"),
                ("ENG", 6640, "Anexos Excalidraw editáveis", "i"), ("ENG", 6527, "Botão reblur/unblur fixo", "i")],
    "Em Progresso": [("OPS", 6720, "memo export failed (fix no PR #6721)", "i"), ("ENG", 6531, "PWA Web Share Target", "p"),
                     ("ENG", 6642, "QA Agent: testes gerados [NOT-READY]", "p"), ("OPS", 6725, "Timeout de IA local", "p")],
    "Em Revisão": [("OPS", 6721, "Export com media types inválidos", "p"), ("ENG", 6641, "SBOM nas imagens Docker", "p"),
                   ("OPS", 6724, "Copiar memo como texto puro", "p"), ("OPS", 6717, "Sugestão de tags ao editar", "p")],
    "Concluído": [("ENG", 6533, "Desenhos com @usememos/canvas", "p"), ("OPS", 6526, "Estado mais novo em mudanças simultâneas", "p"),
                  ("ENG", 6719, "Responder comentário específico", "p"), ("OPS", 6644, "Decodificar escapes em snippets", "p")],
}
FILL = {"OPS": "FDE8E6", "ENG": "E6F0FB"}


def kanban_rows(n_rows):
    cols = list(KANBAN.values())
    rows, fills = [], []
    for r in range(n_rows):
        row, frow = [], []
        for col in cols:
            tipo, num, tit, k = col[r]
            fn = pr if k == "p" else iss
            row.append(f"**[{tipo}]** " + fn(num) + f" — {tit}")
            frow.append(FILL[tipo])
        rows.append(row)
        fills.append(frow)
    return rows, fills


VALVULA = (
    "Não acionar agora. O excesso é marginal (52% contra 50%) e concentrado na janela C (88% Ops), logo após "
    "grandes entregas (modo offline " + pr(6679) + " e busca por IA " + pr(6695) + "), que geraram uma onda de "
    "correções. Nas janelas A e B a carga de Ops foi de 44% e 25%. Recomenda-se nova amostragem em 30 dias: se Ops "
    "continuar acima de 50%, aciona-se a válvula — o excedente de bugs volta aos autores das features e novas "
    "features ficam pausadas até a carga cair. Como no Memos os mantenedores são ao mesmo tempo Dev e Ops, a "
    "\"devolução\" já ocorre na prática: quem cria a feature corrige seus bugs."
)
SENSIBILIDADE = ("Observação: se as traduções i18n (" + pr(6648) + ", " + pr(6635) + ") fossem contadas como toil, "
                 "Ops subiria para 60% (Cenário 2).")

# ---------------------------------------------------------------- Etapa 4
SLI1 = ("**SLI 1 — Disponibilidade:** (requisições válidas a /api/* e /memos.api.* que não retornam 5xx ÷ total de "
        "requisições válidas) × 100, medido no proxy reverso/load balancer em janela móvel de 30 dias. "
        "Complemento: sonda sintética em /healthz a cada 30 s (retorna 503 se o banco não responde).")
SLI2 = ("**SLI 2 — Latência:** (requisições de leitura da timeline — GET /api/memos — respondidas em menos de 300 ms "
        "÷ total de leituras) × 100; para escrita (criar/editar memo) o limiar é 500 ms.")
SLO = ("**SLO interno:** 99,9% de disponibilidade mensal (SLI 1) e 95% das leituras abaixo de 300 ms (SLI 2).")
SLA = ("**SLA contratual:** 99,5% de disponibilidade mensal. Violação gera crédito de 10% da mensalidade abaixo de "
       "99,5% e de 25% abaixo de 99,0%. Hierarquia respeitada: SLO 99,9% ≥ SLA 99,5%.")
POR_QUE_100 = [
    "**Cadeia de dependências:** o usuário acessa o Memos por Wi-Fi, operadora, DNS, CDN e navegador, que já têm "
    "disponibilidade bem menor que 100%. Ele não percebe a diferença entre 99,99% e 100% do servidor, mas o custo "
    "de chegar lá é enorme.",
    "**Custo exponencial:** cada \"9\" adicional exige mais redundância (réplicas do banco, multi-região, failover "
    "automático) e mais plantão. Para um app de notas, o ganho não paga o investimento.",
    "**Travamento da inovação:** com 100% o Error Budget é zero; qualquer deploy é risco proibido, e o projeto "
    "teria de parar suas releases semanais. Toda mudança (inclusive migrações de banco como a do incidente #6603) "
    "carrega algum risco.",
]
SLI_JUST = {
    "sli1": "Reflete diretamente se o usuário consegue ler e salvar memos. 5xx indica falha do serviço; 4xx (erro "
            "do cliente) fica fora. O /healthz pega falhas do banco mesmo sem tráfego.",
    "sli2": "Timeline e editor são interativos: acima de ~300 ms a navegação parece lenta. Escrita tolera 500 ms "
            "por gravar anexos e recalcular payload (tags, links).",
    "slo": "99,9% = 43,2 min de falha por mês: margem para releases semanais e migrações, sem frustrar o usuário.",
    "sla": "0,4 p.p. abaixo do SLO dá folga para a equipe reagir antes da quebra contratual; penalidade em "
           "créditos escalonados.",
}

EB = {
    "budget": "Error Budget = 100% − 99,9% = **0,1%**",
    "min": "43.200 min × 0,001 = **43,2 minutos** de indisponibilidade permitidos em 30 dias",
    "sim": "0,40 × 43,2 = **17,28 min** (≈ 17 min 17 s) consumidos nos 7 primeiros dias; o esperado seria "
           "7/30 = 23,33% do budget (≈ 10,08 min)",
    "burn": "Burn Rate = 40% ÷ 23,33% = **1,71x** acima do ritmo sustentável (1,0x). Se continuar assim, o budget "
            "acaba no dia 17,5 do mês (30 ÷ 1,71).",
}
FREEZE = (
    "Ao atingir 100% do Error Budget: **Release Freeze** — congelamento de novas features até o início da próxima "
    "janela de 30 dias (ou até o SLI voltar ao SLO). Só entram correções de confiabilidade, patches de segurança e "
    "automações (testes de regressão, alertas, rollback). Toda mudança exige upgrade-smoke verde nos 4 bancos e "
    "canary por 24 h antes da stable. Postmortem obrigatório do que consumiu o budget; o freeze só é suspenso por "
    "decisão conjunta Dev + SRE registrada."
)
FREEZE_FAIXAS = [
    "Deploys normais pelo release.yml, canary releases (tag canary e -rc) e experimentos controlados permitidos; "
    "acompanhamento semanal do burn rate.",
    "Revisão reforçada de mudanças (2 aprovações em PRs que tocam store/migration), investigação do burn rate, "
    "rc obrigatório antes da stable e priorização de bugs de estabilidade no Kanban.",
    "Congelamento total de novas features; 100% do foco em correções de confiabilidade e automação; postmortem "
    "obrigatório; novas releases só para correções.",
]

ALERTAS = [
    ("/healthz retorna 503 por mais de 2 min ou taxa de HTTP 5xx > 5% em 5 min (banco inacessível ou serviço fora)",
     "Pager",
     "Impacto imediato e visível ao usuário, exige ação humana agora (failover/restart do banco) e queima o budget "
     "em minutos — atende à regra de ouro: urgente, acionável e real."),
    ("Container em crash loop após upgrade: migração falha na inicialização (ex.: Error 1054 Unknown column "
     "'IS_VISIBLE', " + iss(6603) + ")",
     "Pager",
     "Serviço 100% indisponível e sem autocorreção; a ação é clara (rollback para a tag anterior / restaurar "
     "backup). Sem humano, o downtime consome todo o budget."),
    ("Burn rate do Error Budget > 14,4x em 1 h (2% do budget mensal por hora)",
     "Pager",
     "Sintoma de degradação séria mesmo sem queda total; nesse ritmo o mês inteiro de budget acaba em ~2 dias."),
    ("Volume /var/opt/memos com 80% do disco ocupado (crescimento de anexos)",
     "Ticket",
     "Ainda não há impacto; exige ação planejada (expandir volume, mover anexos para S3) em horário comercial. "
     "Não deve acordar o plantonista."),
    ("Provedor de IA externo/local com timeouts nas sugestões de tags (ex.: HTTP 504 com Ollama, " + iss(6709) + ")",
     "Ticket",
     "Funcionalidade acessória: criar, ler e buscar memos continua funcionando. Correção pode esperar o próximo "
     "dia útil."),
    ("Pico de latência p95 > 300 ms por 1 min que normaliza sozinho / login SSO bem-sucedido / job stale.yml "
     "concluído",
     "Log",
     "Sem impacto relevante e sem ação humana necessária; fica registrado para análise de tendência, auditoria e "
     "postmortems."),
]
PLANTAO = [
    "**Regra de sustentabilidade:** no máximo **2 incidentes graves por turno de 12 h**. Cada incidente consome em "
    "média ~6 h entre mitigação, investigação da causa raiz, postmortem e ações preventivas; 2 × 6 h = 12 h, isto "
    "é, o turno inteiro. Por isso só o que é urgente, acionável e afeta usuários vira Pager — o resto vai para "
    "Ticket ou Log (regra de ouro do pager).",
    "**Quando o limite é excedido:** o plantonista passa a só \"apagar incêndio\", sem tempo para corrigir causas; "
    "surgem fadiga de alertas (alertas ignorados), decisões ruins por cansaço, burnout e queda da qualidade — mais "
    "incidentes no turno seguinte. A resposta SRE é: escalar para um segundo plantonista, revisar e reduzir alertas "
    "ruidosos, acionar a válvula de segurança (devolver carga de Ops aos devs) e, se o budget acabar, o Release "
    "Freeze.",
    "**Proposta para o Memos:** rodízio de 2 pessoas (primário/secundário) em turnos de 12 h, runbook para os 3 "
    "alertas de Pager acima e revisão semanal do volume de páginas.",
]

# ---------------------------------------------------------------- Etapa 5
PM_META = {
    "titulo": iss(6603, "#6603 — 26.11.1 release still fails the 26.11 MySQL/MariaDB migration with "
                        "Unknown column 'IS_VISIBLE'"),
    "link": f"[{R}/issues/6603]({R}/issues/6603) (correções: {R}/pull/6571 e {R}/pull/6572)",
    "abertura": "22/11/2026 — 06:05 UTC (primeira detecção: PR #6571 em 16/11/2026 — 04:40 UTC)",
    "fechamento": "23/11/2026 — 01:14 UTC (correção publicada na 26.11.2 em 22/11/2026 — 09:02 UTC)",
    "mttr": "Issue #6603: 19 h 09 min (abertura → fechamento). Fim a fim: ~6 dias e 4 h da primeira detecção até a "
            "versão stable corrigida; a correção em si ficou pronta na main em 8 h 33 min.",
    "sev": "Sev-2 Alto — indisponibilidade total, mas só para instâncias com MariaDB; havia contorno manual.",
}
PM_RESUMO = (
    "A versão 26.11.1 do Memos (tag de 16/11/2026) incluiu a migração "
    "store/migration/mysql/26.11/00__add_attachment_memo_index.sql, trazida pelo " + pr(6536) + " para criar um "
    "índice de anexos. A migração consultava a coluna IS_VISIBLE de information_schema.STATISTICS, que existe no "
    "MySQL 8 mas não no MariaDB. Em instâncias MariaDB (driver mysql), o upgrade falhava com Error 1054 \"Unknown "
    "column 'IS_VISIBLE'\" e o processo encerrava antes de servir HTTP. A falha foi reportada e corrigida na main no "
    "mesmo dia (" + pr(6571) + " e " + pr(6572) + "), mas como nenhuma versão foi cortada, as tags Docker stable e "
    "26.11 continuaram apontando para a versão quebrada até a 26.11.2 (22/11), registrada na " + iss(6603) + "."
)
PM_IMPACTO = [
    "**Quem foi afetado:** operadores com banco MariaDB (ex.: 11.4.13) que atualizaram de 26.10.x para 26.11.1 ou "
    "usavam as tags móveis :stable / :26.11. SQLite (padrão), MySQL 8 e PostgreSQL não foram afetados.",
    "**Duração:** janela de exposição de ~6 dias e 8 h (de 16/11 01:01 UTC até 22/11 09:02 UTC). Para cada "
    "instância atingida, indisponibilidade total desde o upgrade até o rollback manual para 26.11.0 ou a migração "
    "para canary/26.11.2.",
    "**Efeito percebido:** container em crash loop, aplicação inacessível — notas, API, integrações e MCP fora. "
    "Em SLO de 99,9% (43,2 min/mês), uma única hora de queda já consome 139% do Error Budget.",
    "**Dados:** sem corrupção — a falha ocorria antes de qualquer DDL, então o schema permanecia em 26.10. Houve 2 "
    "relatos públicos (PR #6571 e issue #6603), cada um com 1 comentário.",
]
PM_CRONO = [
    ("15/11 03:44", "Merge do " + pr(6536) + " (perf: índice de anexos por memo) com a migração 26.11 que consulta "
                    "IS_VISIBLE. CI verde: a matriz testava SQLite, MySQL e PostgreSQL, mas não MariaDB."),
    ("16/11 01:01", "Tag " + tag("26.11.1") + " criada; o " + wf("release.yml") + " publica binários e imagens e move "
                    "as tags :26.11 e :stable."),
    ("16/11 04:40", "Detecção: usuária com MariaDB abre o " + pr(6571) + " relatando falha de startup por Unknown "
                    "column 'IS_VISIBLE' e propõe remover a cláusula."),
    ("16/11 13:13", "Causa raiz confirmada e " + pr(6571) + " mergeado na main."),
    ("16/11 15:03", "Merge do " + pr(6572) + ": MariaDB 11.4.13 vira 4º alvo de testes no backend-tests e "
                    "upgrade-smoke; migração simplificada para CREATE INDEX."),
    ("22/11 06:05", "Abertura da " + iss(6603) + ": 26.11.1 continua quebrada porque a correção não está em nenhuma "
                    "tag; contorno sugerido: fixar 26.11.0 ou usar canary."),
    ("22/11 09:02", "Tag " + tag("26.11.2") + " com a correção; upgrade-smoke verde no MariaDB."),
    ("23/11 01:14", "Mantenedor reproduz no MariaDB 11.4.13, confirma upgrade sem reparo manual na 26.11.2 e fecha a "
                    "issue."),
]
PM_CAUSA = [
    "**Causa técnica:** a migração usou um recurso exclusivo do MySQL 8 (coluna IS_VISIBLE em "
    "information_schema.STATISTICS); o MariaDB expõe essa informação como IGNORED. O projeto suporta MariaDB pelo "
    "mesmo driver \"mysql\", então o SQL precisava ser compatível com os dois.",
    "**Falha de teste (processo):** a matriz de CI ( " + wf("backend-tests.yml") + " e " + wf("upgrade-smoke.yml")
    + ") cobria sqlite, mysql e postgres, mas não MariaDB — um banco oficialmente usado ficou sem validação "
    "automática. O filtro de caminhos do backend-tests também não incluía store/migration/** (corrigido no #6572).",
    "**Falha de processo de release:** o corte de versão é manual. Com a correção na main em 16/11, não havia "
    "gatilho para um patch imediato, e as tags móveis :stable/:26.11 continuaram servindo a imagem defeituosa por 6 "
    "dias.",
    "**Falta de mitigação automática:** a falha de migração derruba o processo sem rollback e sem mensagem "
    "orientando o operador; não há gate de promoção canary → stable com tempo de observação.",
]
PM_ACOES = [
    ("Manter MariaDB como alvo permanente na matriz de testes de store e upgrade-smoke (já feito no #6572) e "
     "estender para versões LTS suportadas", "Prevenção", "Dev / QA", "Alta"),
    ("Política de hotfix: PR com label release-blocker mergeado dispara corte automático de patch (YY.MM.N+1) pelo "
     "release.yml", "Mitigação", "DevOps / SRE", "Alta"),
    ("Gate de promoção: imagem só recebe :stable após 24–48 h como canary/-rc sem relatos de falha de startup",
     "Prevenção", "DevOps / SRE", "Média"),
    ("Alerta de crash loop/falha de migração no boot (Pager) + backup automático do schema antes de migrar e "
     "rollback documentado em runbook", "Detecção", "SRE", "Alta"),
    ("Checklist de revisão de PR: migrações não podem usar colunas/funções específicas de um só SGBD; lint de SQL "
     "no CI", "Processo", "Equipe", "Média"),
]
PM_LICOES = (
    ["Detecção rápida pela comunidade (horas após a tag).",
     "Correção na main em 8 h 33 min, já acompanhada de testes de regressão e documento de design "
     "([mariadb-compatibility-testing.md](" + R + "/blob/main/docs/design/mariadb-compatibility-testing.md)).",
     "O relato trouxe contorno (fixar 26.11.0) e reprodução clara."],
    ["Cobrir no CI todos os bancos oficialmente suportados.",
     "Encurtar o tempo entre correção na main e release stable (6 dias).",
     "Evitar que tags móveis (:stable) apontem para versão com defeito conhecido."],
    ["A falha ocorria antes de qualquer DDL: nenhum dado foi corrompido e não foi preciso reparar o banco.",
     "SQLite, o banco padrão da maioria das instalações, não foi afetado.",
     "26.11.0 não tinha a migração, então o rollback era simples."],
)
