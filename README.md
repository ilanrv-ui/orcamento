# GMO - Gestao Matricial de Orcamento

Projeto Django para controle orcamentario com integracao de dados realizados via arquivos do Protheus e construcao de orcamentos matriciais.

## Requisitos

- Python 3.12+
- MySQL 8 (local)
- Pip e virtualenv

## Setup rapido

1. Clone o repositorio e acesse a pasta orcamento.
2. Crie o ambiente virtual e instale dependencias:

   `powershell
   python -m venv .venv
   .\.venv\Scripts\Activate
   pip install -r requirements.txt
   `

3. Crie um banco MySQL vazio e um usuario com permissao de leitura/escrita:

   `sql
   CREATE DATABASE orcamento_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   CREATE USER 'orcamento'@'localhost' IDENTIFIED BY 'senha_segura';
   GRANT ALL PRIVILEGES ON orcamento_db.* TO 'orcamento'@'localhost';
   FLUSH PRIVILEGES;
   `

4. Copie o arquivo .env.example para .env e ajuste as credenciais:

   `powershell
   Copy-Item .env.example .env
   `

5. Execute as migracoes e crie um superusuario:

   `powershell
   .\.venv\Scripts\python manage.py migrate
   .\.venv\Scripts\python manage.py createsuperuser
   `

6. Rode o servidor de desenvolvimento:

   `powershell
   .\.venv\Scripts\python manage.py runserver
   `

Acesse http://127.0.0.1:8000/ para utilizar o sistema.

## Estrutura de apps

- core: autenticacao, usuarios, centros de custo, contas e importacao de despesas.
- udget: versoes de orcamento, edicao matricial e importacao/exportacao CSV.
- 
eports: relatorio Orcado vs Realizado com tabela e grafico.

## Importacao de despesas (CSV/XLSX)

Campos esperados (cabecalhos case insensitive):

| Campo                 | Obrigatorio | Observacao                           |
|-----------------------|-------------|---------------------------------------|
| data                | Sim         | Aceita formatos dd/mm/yyyy ou iso     |
| centro_custo_codigo | Sim         | Deve existir e estar ativo            |
| conta_codigo        | Sim         | Deve existir e estar ativa            |
| alor               | Sim         | Numerico, separador decimal , ou .|
| historico           | Nao         | Descricao da despesa                  |
| documento           | Nao         | Numero do documento                   |

Duplicidades sao evitadas por source_file + original_row_hash.

## Tailwind CSS

Durante o desenvolvimento a interface usa o CDN do Tailwind (ase.html).
Para montar um build proprio no futuro: instale Node, adicione 	ailwind.config.js, configure 
pm install -D tailwindcss e gere os assets via 
px tailwindcss -i ./static/src/tailwind.css -o ./static/dist/tailwind.css --watch.

## Testes

Os testes cobrem validacao de importacao e unicidade dos lancamentos:

`powershell
.\.venv\Scripts\python manage.py test
`

Certifique-se de que o MySQL esta em execucao e acessivel conforme configurado no .env antes de rodar os testes.

## Gestao de usuarios

- Criacoes de usuarios no painel exigem email.
- O sistema envia automaticamente a senha provisoria (padrao orcamento123) para o email informado.
- No primeiro login o usuario e redirecionado para definir uma nova senha antes de continuar.


## RBAC (Grupos e Permissões)

- Admin: acesso total; gerencia usuários e orçamento.
- Gestor Orçamento: importar realizado; criar/editar orçamento; ver relatórios.
- Operacional: apenas leitura (relatórios). Middleware bloqueia POST.

Comando para criar grupos/permissões:

```powershell
.\.venv\Scripts\python.exe manage.py seed_roles
```

Consulte também `PROJECT_JOURNAL.md` para histórico técnico e decisões.

## Matriz de Acesso por Rota

| Rota (exemplo)                                   | Admin | Gestor Orçamento | Operacional |
|--------------------------------------------------|:-----:|:----------------:|:-----------:|
| `/` (Dashboard)                                  |  ✔️    |        ✔️         |     ✔️       |
| `/accounts/login/`, `/accounts/logout/`          |  ✔️    |        ✔️         |     ✔️       |
| `/accounts/password-change/`                     |  ✔️    |        ✔️         |     ✔️ (se logado) |
| `/accounts/password-reset/…`                     |  ✔️    |        ✔️         |     ✔️       |
| `/admin/` (Django Admin)                         |  ✔️    |        ❌         |     ❌       |
| `/users/` (Gerenciar usuários)                   |  ✔️    |        ❌         |     ❌       |
| `/users/<id>/toggle|role|delete/`                |  ✔️    |        ❌         |     ❌       |
| `/cost-centers/` (+ add/edit)                    |  ✔️    |        ❌         |     ❌       |
| `/accounts/` (contas contábeis + add/edit)       |  ✔️    |        ❌         |     ❌       |
| `/import/expenses/`                              |  ✔️    |        ✔️         |     ❌       |
| `/budget/versions/` (lista)                      |  ✔️    |        ✔️         |     ❌       |
| `/budget/versions/add`                           |  ✔️    |        ✔️         |     ❌       |
| `/budget/versions/<pk>/` (detalhe)               |  ✔️    |        ✔️         |     ❌       |
| `/budget/versions/<pk>/edit|import|export/`      |  ✔️    |        ✔️         |     ❌       |
| `/reports/budget-vs-actual/`                     |  ✔️    |        ✔️         |     ✔️       |

Observações:
- O middleware `core.readonly_middleware.ReadOnlyGroupBlockMiddleware` bloqueia POST/PUT/PATCH/DELETE para o grupo **operacional**, mesmo que a rota apareça.
- Se algum acesso não bater com o esperado, verifique os grupos do usuário e rode `python manage.py seed_roles` novamente.
- Para refletir a linha acima (operacional acessa relatórios), a view dos relatórios deve permitir `operacional`. Se necessário, ajusto `reports/views.py` para usar uma checagem que aceite `is_operational` além de `is_operator`/admin.

## Troubleshooting Rápido

- Mensagens/alerts não aparecem ou dão erro `MessageFailure`:
  - Garanta `django.contrib.messages.middleware.MessageMiddleware` antes dos seus middlewares customizados.
- Tela de login quebra com `UnicodeDecodeError`:
  - Salve templates `.html` em **UTF‑8** (sem BOM). No Windows, evite ANSI/Latin1.
- Logout retorna 405 (método não permitido):
  - Use `<form method="post">` com `{% csrf_token %}` para a rota de logout.
- MySQL 1045 (Access denied):
  - Revise `DB_USER/DB_PASSWORD` no `.env` e teste `mysql -u <user> -p -h 127.0.0.1`.
- MySQL 1049 (Unknown database):
  - Crie o DB (`CREATE DATABASE orcamento_db ...`) antes de `migrate`.
- E‑mail `ConnectionRefusedError` em `localhost:25`:
  - Faltam variáveis SMTP no `.env` (ex.: SendGrid). Após ajustar, reinicie o servidor.
- PowerShell não ativa venv (`ExecutionPolicy`):
  - Rode comandos via `./.venv/Scripts/python.exe manage.py ...` sem ativar, ou ajuste a política.
- TestClient falha com `DisallowedHost: testserver`:
  - Passe `HTTP_HOST='127.0.0.1'` ao instanciar `Client()` nos testes.
- Dropdown de menu some ao mover o mouse:
  - Use `absolute top-full` e `group-hover:block` e remova espaços entre botão e menu.
