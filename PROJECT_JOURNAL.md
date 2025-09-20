# PROJECT_JOURNAL.md — GMO (Gestão Matricial de Orçamento)

Este diário registra, em ordem cronológica, as decisões, mudanças e passos para erguer o projeto Django + MySQL + Tailwind. Serve como referência para manutenção futura e onboarding de novas pessoas.

## Linha do Tempo (Cronologia)

- Dia 1
  - Criação do ambiente virtual e instalação de dependências base: Django 5.x, mysqlclient, pandas, openpyxl, django-environ.
  - Startproject orcamento_site; criação dos apps core, udget, eports.
  - Configuração de .env e settings.py para MySQL via django-environ.
  - Modelagem inicial:
    - core: CostCenter (hierárquico), Account, ImportedFile, ActualExpense (com unicidade por hash), UserStatusLog.
    - udget: BudgetVersion, BudgetLine (linhas por CC/Conta/Mês).
  - Admin Django habilitado para os modelos principais.
  - Templates base com Tailwind CDN + navbar inicial.
  - Views iniciais: dashboard, CRUDs simples (CC/Conta), importação (upload + pré-validação + confirmação em transação), builder de orçamento (matriz e CSV in/out), relatório Orçado vs Realizado (tabela + Chart.js via CDN).
  - Testes mínimos (core/tests.py) para validação de importação e unicidade de despesas.

- Dia 2
  - Integração de login/logout com templates (egistration/login.html).
  - Correções de mensagens (middleware e context processor do Django).
  - Fluxo de primeiro acesso: senha provisória orcamento123 e força de troca de senha ao logar (middleware + view de password change).
  - Envio de e-mail (SendGrid) configurável via .env; teste de envio OK.
  - Ajustes visuais nos formulários (Tailwind), foco automático, inputs com borda.
  - Navbar com dropdown “Configurar”.

- Dia 3
  - Ajustes de segurança: ordenação correta de MessageMiddleware antes do middleware customizado.
  - Revisões de encoding UTF-8 em templates (evitar UnicodeDecodeError).
  - Criação de UserProfile.must_change_password (com sinal) para rastrear troca obrigatória.
  - Correções no template de troca de senha (field help-text, labels, layout).

- Dia 4
  - RBAC (Grupos) introduzido:
    - App ccounts + comando seed_roles para criar grupos: dmin (todas), gestor_orcamento (add/change/view nas entidades de orçamento e importação), operacional (view-only).
    - Middleware ReadOnlyGroupBlockMiddleware bloqueando POST para operacional.
    - udget liberado para admin e gestores.
    - Context processor ole_flags expõe is_admin_role, is_gestor_role, is_operacional_role aos templates.
  - Navbar condicional por papel (admin/gestor/operacional).
  - Formulário de criação de usuário atualizado para papéis: Admin, Gestor Orçamento, Operacional (mantida compatibilidade com papel legado "Operator").
  - Testes de RBAC: operacional recebe 403 em POST; gestor consegue criar orçamento.

## Decisões Técnicas (Por quê)

- Django 5.x + MySQL 8: estabilidade, eco‑sistema robusto e drivers maduros (mysqlclient).
- Configurações via .env com django-environ: isolamento de secrets/credenciais e alternância entre ambientes.
- Tailwind via CDN (dev): velocidade de iteração; nota para migrar para build com Tailwind CLI no futuro.
- Importação de realizado: pandas/openpyxl para parsing robusto (CSV/XLSX), normalização de colunas e validações de referências (CC/Conta).
- Deduplicação de despesas: ActualExpense + UniqueConstraint por (source_file, original_row_hash) evita reprocessamento.
- Força de troca de senha no primeiro acesso: perfil UserProfile.must_change_password + ForcePasswordChangeLoginView e middleware — reduz risco de uso prolongado de senhas provisórias.
- RBAC com grupos nativos do Django (Group/Permission): mantém compatibilidade com Admin e granularidade por app/modelo; command seed_roles facilita reproduzir em qualquer ambiente.
- Read-only para operacional via middleware: proteção transversal a rotas POST, sem duplicar lógica em todas as views.
- Chart.js via CDN para relatório: leve e suficiente para MVP.

## Dependências (Instalação)

- Python 3.12+ (funcionando também com 3.13.x)
- Pip packages (arquivo equirements.txt):
  - Django, mysqlclient, pandas, openpyxl, django-environ, asgiref, sqlparse, tzdata
- Frontend/CDN:
  - Tailwind CSS (CDN)
  - Chart.js (CDN)
- E-mail (opcional dev/prod):
  - SendGrid via SMTP (EMAIL_HOST=smtp.sendgrid.net, EMAIL_HOST_USER=apikey, EMAIL_HOST_PASSWORD=<API_KEY>, EMAIL_PORT=587, EMAIL_USE_TLS=True)

## Estrutura Relevante

- Projeto Django: orcamento_site/
  - settings.py: .env, MySQL, middleware (mensagens, force password, read-only), context processors, e-mail
  - urls.py: rotas auth (login/logout, troca/reset de senha), core/budget/reports
- App core/
  - models.py: CostCenter, Account, ImportedFile, ActualExpense, UserStatusLog, UserProfile
  - iews.py: dashboard, gestão de usuários (criar/trocar papel/ativar/desativar), CRUDs, importação
  - services/importers.py: leitura/normalização/validação de arquivos
  - middleware.py: ForcePasswordChangeMiddleware
  - eadonly_middleware.py: ReadOnlyGroupBlockMiddleware
  - orms.py: CreateUserForm, FirstAccessPasswordChangeForm; formulários de CC/Conta/Importação
  - 	emplates/core/*: páginas de CRUD, usuários, importação, dashboard
- App udget/
  - models.py: BudgetVersion, BudgetLine
  - iews.py: lista/criação/edição (matriz), import/export CSV
  - 	emplates/budget/*: views da versão e edição
- App eports/
  - iews.py: relatório Orçado vs Realizado
  - 	emplates/reports/*: tabela + gráfico
- App ccounts/
  - management/commands/seed_roles.py: criação de grupos e permissões
  - context_processors.py: flags de papel para templates

## Como Reproduzir (Resumo)

1. Criar .env (exemplo):
   - DB_NAME, DB_USER, DB_PASSWORD, DB_HOST=127.0.0.1, DB_PORT=3306
   - EMAIL_* (se for testar envio), DEFAULT_FROM_EMAIL
2. Instalar deps e migrar:
   - python -m venv .venv
   - ./.venv/Scripts/activate
   - pip install -r requirements.txt
   - python manage.py migrate
3. Criar superusuario: python manage.py createsuperuser
4. Seed de grupos/permissões: python manage.py seed_roles
5. Rodar: python manage.py runserver

## Próximos Passos (Mini-Roadmap)

- UI e UX
  - Migração do Tailwind CDN para build com Tailwind CLI + purge.
  - Navbar: destacar rota ativa e estado por papel (badges).
  - Tabelas: paginação, ordenação client-side, export CSV dos relatórios.

- Orçamento & importação
  - Editor matricial com grid/atalhos (copiar/colar, somatórios por linha/coluna).
  - Regras de negócio adicionais (travas por período/versão, aprovação de versão).
  - Logs de importação mais detalhados (contagem por status, preview com paginação).

- Segurança & auditoria
  - Auditoria de login (sucesso/falha) via logging; opcional django-axes para rate-limit.
  - MFA/2FA (opcional) e políticas de senha avançadas.

- DevOps & qualidade
  - CI (linters uff/flake8, lack, testes).
  - Pré-commit hooks.
  - Containerização (Docker Compose com MySQL) e scripts de bootstrap multiplataforma.
  - Integração de storage para estáticos (Whitenoise em dev/prod simples).

- Banco & performance
  - Índices para colunas de busca (código/nomes) e datas.
  - Otimização de queries nas telas com muitas relações.

## Observações

- O projeto mantém compatibilidade com o papel legado "Operator"; a UI expõe Admin/Gestor/Operacional. Em seed, tanto "gestor_orcamento" quanto "operacional" são criados.
- Para produção, configure ALLOWED_HOSTS, CSRF_TRUSTED_ORIGINS, e backends de e-mail/estáticos conforme ambiente.
- Os templates e middleware estão em UTF‑8; ao editar com ferramentas no Windows, manter encoding UTF‑8 para evitar erros de decodificação.

## Lições Aprendidas & Pitfalls

- Mensagens (MessageMiddleware)
  - O middleware de mensagens precisa vir antes do middleware customizado; caso contrário, `MessageFailure` ao usar `messages.*`.
- Encoding UTF‑8 (sem BOM)
  - Templates salvos com ANSI/Latin1 ou com BOM causaram `UnicodeDecodeError` e `SyntaxError` em alguns arquivos. Padronize UTF‑8 (sem BOM) para `.py` e `.html`.
- Logout por GET (405)
  - A view padrão de logout aceita apenas POST. Use `<form method="post">` com `csrf_token`.
- MySQL
  - 1045 (Access denied): conferir `DB_USER/DB_PASSWORD` no `.env`.
  - 1049 (Unknown database): criar `orcamento_db` antes de migrar.
- SendGrid
  - Se `EMAIL_HOST/PORT` não carregarem do `.env`, Django usa `localhost:25` e retorna `ConnectionRefused`. Ajuste `.env` e reinicie o server.
- PowerShell ExecutionPolicy
  - `Activate.ps1` pode ser bloqueado; alternativa: usar `\.venv\Scripts\python.exe manage.py runserver` sem ativar o venv.
- TestClient e DisallowedHost
  - Em testes, defina `HTTP_HOST='127.0.0.1'` ao instanciar `Client()` para evitar erro de host.
- Dropdown hover
  - Use `absolute top-full` e `group-hover:block` para evitar “vão” entre botão e menu.

## Matriz de Acesso (RBAC)

- Admin
  - Acesso total (Admin Django), CRUD de usuários, orçamento, importação e relatórios.
- Gestor Orçamento
  - Importar realizado, criar/editar orçamento, acessar relatórios.
- Operacional
  - Only view: relatórios (bloqueio de POST via middleware read‑only).

## Checklist de Produção (resumo)

- Defina `ALLOWED_HOSTS` e `CSRF_TRUSTED_ORIGINS`.
- Configure SMTP real (SendGrid/SES) e `DEFAULT_FROM_EMAIL`.
- Aplique HTTPS e variáveis seguras (`DEBUG=False`).
- Migre banco e crie superusuário; rode `seed_roles`.
- Ative logs (tentativas de login/requisições) e backups do banco.

## Referências Cruzadas

- RBAC e grupos: `accounts/management/commands/seed_roles.py`, `core/utils.py`.
- Navbar condicional: `accounts/context_processors.py`, `templates/base.html`.
- Fluxo de troca de senha: `core/forms.py` (FirstAccessPasswordChangeForm), `core/middleware.py`, `core/views.py`.
- Importação: `core/services/importers.py`, `core/views.py` (ExpenseImportView).

