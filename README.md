
# Finanças Pessoais

Projeto desenvolvido com Django e Django REST Framework na qual consiste em gerenciar receitas e despesas pessoais.

## Funcionalidades

- Cadastro de receitas e despesas.
- Consulta, edição e exclusão de transações.
- Filtros por tipo, categoria e mês.
- Cálculo automático de receitas, despesas e saldo.
- Validação dos dados cadastrados.
- Painel administrativo.

## Tecnologias utilizadas

- Python
- Django
- Django REST Framework
- SQLite
- Visual Studio Code

## Como executar o projeto

Pré-requisitos: Python 3.10+ e Git

1. Clone o repositório.
2. Crie um ambiente virtual:

   python -m venv venv

3. Ative o ambiente virtual:

   -Windows: venv\Scripts\activate
   -Linux/MacOS: source venv/bin/activate

4. Instale as dependências:

   pip install -r requirements.txt

5. Execute as migrações:

   python manage.py migrate

6. Inicie o servidor:

   python manage.py runserver

7. Acesse:

   http://127.0.0.1:8000/api/transacoes/

## Endpoints principais

| Método | Endpoint | Função |
|---|---|---|
| GET | /api/transacoes/ | Listar |
| POST | /api/transacoes/ | Cadastrar |
| GET | /api/transacoes/id/ | Consultar |
| PUT | /api/transacoes/id/ | Atualizar |
| PATCH | /api/transacoes/id/ | Atualizar parcialmente |
| DELETE | /api/transacoes/id/ | Excluir |
| GET | /api/transacoes/saldo/ | Consultar saldo |
| GET | /api/despesas/ | Listar despesas |
