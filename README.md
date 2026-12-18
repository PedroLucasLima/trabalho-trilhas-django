# Finanças Pessoais — Grupo 31

API REST com **Django** e **Django REST Framework** para gerenciar receitas e despesas pessoais.

- **Entrega 1:** CRUD de transações com SQLite.
- **Entrega 2 (esta):** banco **MySQL 8.0 em Docker** e 3 novas entidades ligadas às transações: **Categoria**, **Conta** e **Orçamento**.

## Integrantes do grupo

- Pedro Lucas Lima Silva
- Augusto Gabriel Miranda Espíndola
- Wemerson Chagas de Miranda
- Georges Pereira Paiva
- Alexandre Pereira

## Funcionalidades

- Cadastro, consulta, edição e exclusão de transações, categorias, contas e orçamentos.
- Cada transação pertence a uma categoria e a uma conta (chaves estrangeiras).
- Filtros por tipo, categoria, conta e mês.
- Saldo geral, saldo por conta e relatório por categoria com comparação ao orçamento do mês.
- Proteção contra apagar categoria/conta que ainda tem transações (erro **409**).
- Validação dos dados cadastrados e painel administrativo.

## Tecnologias

Python 3 · Django · Django REST Framework · MySQL 8.0 · Docker Compose · mysqlclient · python-dotenv

---

## Como executar do zero

Pré-requisitos: **Git**, **Python 3.10+** e **Docker** com Docker Compose.
Não instale o MySQL na máquina: ele roda só no container.

> No Windows/Linux, o `mysqlclient` costuma instalar direto por wheel. Se der erro de compilação no Linux, instale antes
> `sudo apt install pkg-config libmysqlclient-dev build-essential python3-dev`.

```bash
# 1. Clonar o repositório
git clone https://github.com/PedroLucasLima/trabalho-trilhas-django.git
cd trabalho-trilhas-django

# 2. Criar o .env e preencher as senhas
cp .env.example .env          # Windows (PowerShell): copy .env.example .env

# 2.1 Gerar uma SECRET_KEY exclusiva e substituir o valor no .env
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
# Copie o resultado para SECRET_KEY no .env. Nunca publique esse arquivo.

# 3. Subir o MySQL no Docker
docker compose up -d
docker compose ps             # aguarde o STATUS ficar "healthy"

# 4. Criar e ativar o ambiente virtual
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 5. Instalar as dependências
pip install -r requirements.txt

# 6. Criar as tabelas
python manage.py migrate

# 7. (Opcional) Carregar dados de exemplo
python manage.py loaddata dados_exemplo

# 8. Criar um superusuário para o admin (a senha é pedida no terminal)
python manage.py createsuperuser

# 9. Rodar o servidor
python manage.py runserver
```

Acesse:

- API: http://127.0.0.1:8000/api/
- Admin: http://127.0.0.1:8000/admin/

### Testes

```bash
python manage.py test
python manage.py makemigrations --check   # não deve acusar mudanças pendentes
```

O Django cria um banco temporário `test_<nome>` para rodar os testes. Como a aplicação **não usa o root**, o script
`docker/init/01-permissoes-teste.sh` libera para o usuário da aplicação apenas bancos com prefixo `test_`.
Esse script roda **só na primeira criação do volume**. Se o volume já existia antes, recrie-o
(`docker compose down -v` apaga os dados do banco) ou rode o `GRANT` manualmente como root.

### Variáveis de ambiente (`.env`)

Um único `.env` serve ao Docker Compose (`MYSQL_*`) e ao Django (`DB_*`). O `.env` **não** é versionado; o `.env.example` é. A variável `SECRET_KEY` é obrigatória e deve ser exclusiva por ambiente. Não reutilize nem publique a chave que estava anteriormente fixa no código: considere-a exposta e gere uma nova.

| Variável | Uso |
|---|---|
| `MYSQL_ROOT_PASSWORD` | Senha do root, usada só pelo container (a aplicação nunca usa o root) |
| `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD` | Banco e usuário criados no container |
| `MYSQL_PORT` | Porta publicada no host |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | Conexão usada pelo Django (devem bater com os `MYSQL_*`) |
| `SECRET_KEY` | Chave criptográfica exclusiva do Django, gerada localmente e mantida em segredo |

---

## Diagrama ER

```mermaid
erDiagram
    CATEGORIA ||--o{ TRANSACAO : "classifica (PROTECT)"
    CONTA ||--o{ TRANSACAO : "movimenta (PROTECT)"
    CATEGORIA ||--o{ ORCAMENTO : "tem limite (CASCADE)"

    CATEGORIA {
        bigint id PK
        varchar nome UK
        varchar descricao
        varchar cor
        boolean ativa
        datetime criada_em
    }
    CONTA {
        bigint id PK
        varchar nome UK
        varchar tipo
        varchar banco
        decimal saldo_inicial
        boolean ativa
    }
    ORCAMENTO {
        bigint id PK
        bigint categoria_id FK
        date mes
        decimal valor_limite
        varchar observacao
        boolean ativo
    }
    TRANSACAO {
        bigint id PK
        varchar descricao
        decimal valor
        varchar tipo
        bigint categoria_id FK
        bigint conta_id FK
        date data
        boolean pago
    }
```

## Entidades e relacionamentos

| Entidade | Campos próprios | Relacionamento | `on_delete` | `related_name` | Motivo |
|---|---|---|---|---|---|
| **Categoria** | `nome` (único), `descricao`, `cor`, `ativa`, `criada_em` | — | — | — | — |
| **Conta** | `nome` (único), `tipo`, `banco`, `saldo_inicial`, `ativa` | — | — | — | — |
| **Orçamento** | `mes`, `valor_limite`, `observacao`, `ativo` | N:1 com Categoria | `CASCADE` | `orcamentos` | Um orçamento não faz sentido sem a categoria; se ela for apagada, os limites dela vão junto. |
| **Transação** *(recurso principal)* | `descricao`, `valor`, `tipo`, `data`, `pago` | N:1 com Categoria | `PROTECT` | `transacoes` | Apagar a categoria apagaria o histórico financeiro. O banco recusa e a API responde 409. |
| | | N:1 com Conta | `PROTECT` | `transacoes` | Mesmo motivo: uma conta com movimentações não pode sumir. |

Restrições no banco:

- `Categoria.nome` e `Conta.nome` são `UNIQUE`.
- `Orcamento`: `UniqueConstraint(categoria, mes)` (um orçamento por categoria em cada mês) e `CheckConstraint(valor_limite > 0)`.
- Todos os models têm `__str__` e `Meta.ordering`.

---

## Endpoints

| Método | Endpoint | Função |
|---|---|---|
| GET / POST | `/api/transacoes/` | Listar / cadastrar transações |
| GET / PUT / PATCH / DELETE | `/api/transacoes/{id}/` | Consultar / atualizar / excluir |
| GET | `/api/transacoes/saldo/` | Total de receitas, despesas e saldo geral |
| GET | `/api/despesas/` | Listar só as despesas |
| GET / POST | `/api/categorias/` | Listar / cadastrar categorias |
| GET / PUT / PATCH / DELETE | `/api/categorias/{id}/` | Consultar / atualizar / excluir (409 se em uso) |
| GET / POST | `/api/contas/` | Listar / cadastrar contas |
| GET / PUT / PATCH / DELETE | `/api/contas/{id}/` | Consultar / atualizar / excluir (409 se em uso) |
| GET | `/api/contas/{id}/saldo/` | Saldo atual da conta (saldo inicial + receitas − despesas) |
| GET / POST | `/api/orcamentos/` | Listar / cadastrar orçamentos |
| GET / PUT / PATCH / DELETE | `/api/orcamentos/{id}/` | Consultar / atualizar / excluir |
| GET | `/api/resumo/` | Relatório por categoria (`annotate` com `Count`/`Sum`) |

### Filtros (query string)

| Endpoint | Filtros |
|---|---|
| `/api/transacoes/` e `/api/transacoes/saldo/` | `?tipo=despesa` · `?categoria=1` (id) · `?conta=2` (id) · `?mes=2026-11` |
| `/api/orcamentos/` | `?categoria=1` (id) · `?mes=2026-11` |
| `/api/resumo/` | `?mes=2026-11` (compara com o orçamento do mês) |

Filtros inválidos (`?tipo=entrada`, `?categoria=abc`, `?mes=2026-13`) devolvem **400** com mensagem. Os filtros da rota de transações atuam na listagem e no saldo geral; consultas e alterações por ID não são afetadas por query strings de filtro.

### Exemplos de JSON

**Categoria** — `POST /api/categorias/`

```json
{
  "nome": "Alimentação",
  "descricao": "Mercado, feira e restaurantes",
  "cor": "#E67E22",
  "ativa": true
}
```

**Conta** — `POST /api/contas/`

```json
{
  "nome": "Conta Corrente",
  "tipo": "corrente",
  "banco": "Banco do Brasil",
  "saldo_inicial": "1500.00",
  "ativa": true
}
```

`tipo`: `corrente`, `poupanca`, `carteira` ou `cartao`.

**Orçamento** — `POST /api/orcamentos/` (`mes` é sempre o dia 1)

```json
{
  "categoria": 1,
  "mes": "2026-11-01",
  "valor_limite": "600.00",
  "observacao": "Meta de gastos com comida",
  "ativo": true
}
```

**Transação** (recurso principal, com as chaves estrangeiras) — `POST /api/transacoes/`

```json
{
  "descricao": "Compras do mês",
  "valor": "420.75",
  "tipo": "despesa",
  "categoria": 1,
  "conta": 1,
  "data": "2026-11-07",
  "pago": true
}
```

Resposta (`201`): além dos ids, devolve `categoria_nome` e `conta_nome` (somente leitura).

```json
{
  "id": 2,
  "descricao": "Compras do mês",
  "valor": "420.75",
  "tipo": "despesa",
  "categoria": 1,
  "categoria_nome": "Alimentação",
  "conta": 1,
  "conta_nome": "Conta Corrente",
  "data": "2026-11-07",
  "pago": true
}
```

**Relatório** — `GET /api/resumo/?mes=2026-11`

```json
{
  "mes": "2026-11",
  "categorias": [
    {
      "categoria": 1,
      "categoria_nome": "Alimentação",
      "quantidade_transacoes": 2,
      "total_receitas": "0.00",
      "total_despesas": "630.75",
      "orcamento_limite": "600.00",
      "orcamento_estourado": true
    }
  ]
}
```

### Erros

| Situação | Status | Exemplo de resposta |
|---|---|---|
| FK com id inexistente | 400 | `{"categoria": ["Categoria com id 999 não existe."]}` |
| Valor ou campo inválido | 400 | `{"valor": ["O valor deve ser maior que zero."]}` |
| Nome de categoria/conta repetido | 400 | `{"nome": ["Já existe uma categoria com este nome."]}` |
| Orçamento repetido no mês | 400 | `{"non_field_errors": ["Já existe um orçamento para esta categoria neste mês."]}` |
| Registro inexistente | 404 | `{"detail": "No Transacao matches the given query."}` |
| Método não permitido | 405 | `{"detail": "Method \"PUT\" not allowed."}` |
| Apagar registro em uso (`PROTECT`) | **409** | `{"detail": "Não é possível apagar este registro porque ele está em uso por 2 transações. Remova ou altere esses registros antes de apagá-lo."}` |

O 409 é produzido por um *exception handler* (`transacoes/exceptions.py`) que captura o `ProtectedError`
do Django. Sem ele a API devolveria 500.

---

## Banco de dados no DBeaver

Conexão: host `127.0.0.1`, porta `3306`, banco e usuário definidos no `.env` (**não** use o root).
Se aparecer `Public Key Retrieval is not allowed`, ative `allowPublicKeyRetrieval=true` nas propriedades do driver.

As imagens abaixo são os arquivos atualmente versionados em `docs/img/`. Não há um print separado da tela de conexão do DBeaver; por isso, ele não é listado como evidência.

### Diagrama ER - Entidades do Projeto
![Diagrama ER Transacoes](docs/img/diagrama-er-transacoes.png)

### Diagrama ER - Autenticação Django
![Diagrama ER Auth](docs/img/diagrama-er-auth.png)

### Tabelas no MySQL
![Tabelas no MySQL](docs/img/tabelas-mysql.png)

---

## Extras

**Dados de exemplo** (fixture com 6 categorias, 3 contas, 4 orçamentos e 8 transações):

```bash
python manage.py loaddata dados_exemplo
```

**Backup e restauração** (o `mysqldump` roda dentro do container):

```bash
# Backup
docker compose exec -T db sh -c 'mysqldump -uroot -p"$MYSQL_ROOT_PASSWORD" "$MYSQL_DATABASE"' > backup.sql

# Restauração
docker compose exec -T db sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" "$MYSQL_DATABASE"' < backup.sql
```

**Admin:** as 3 novas entidades têm `list_display`, `list_filter` e `search_fields`, com *inlines* (orçamentos e transações dentro da categoria; transações dentro da conta).

**Migrations:** a `0002` cria as tabelas, a `0003` converte o texto livre de categoria da Entrega 1 em registros de `Categoria` (e cria a "Conta principal" para as transações antigas) e a `0004` torna as chaves estrangeiras obrigatórias. Quem já tinha dados da Entrega 1 não perde nada.

## Estrutura

```
.
├── config/                  # settings (MySQL via .env), urls
├── transacoes/
│   ├── models.py            # Categoria, Conta, Orcamento, Transacao
│   ├── serializers.py
│   ├── views.py             # ViewSets, filtros, resumo
│   ├── exceptions.py        # PROTECT -> 409
│   ├── admin.py
│   ├── tests.py
│   ├── fixtures/dados_exemplo.json
│   └── migrations/
├── docker/init/             # script de permissões para o banco de testes
├── docker-compose.yml
├── .env.example
└── requirements.txt
```
