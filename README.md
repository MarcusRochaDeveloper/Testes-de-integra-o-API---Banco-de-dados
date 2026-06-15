# Teste de Integracao entre API e Banco de Dados com Pytest

Projeto pratico que demonstra como construir e testar um sistema de cadastro de usuarios
utilizando uma API RESTful (FastAPI) integrada a um banco de dados relacional (SQLite com
SQLAlchemy). O foco principal esta na escrita de testes de integracao robustos com Pytest,
garantindo que o fluxo completo de dados — desde a requisicao HTTP ate a persistencia no
banco — funcione corretamente.

---

## Sumario

- [Objetivos de aprendizagem](#objetivos-de-aprendizagem)
- [Pre-requisitos](#pre-requisitos)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Configuracao do ambiente](#configuracao-do-ambiente)
- [Arquitetura da aplicacao](#arquitetura-da-aplicacao)
  - [Camada de banco de dados (database.py)](#camada-de-banco-de-dados-databasepy)
  - [Camada da API (main.py)](#camada-da-api-mainpy)
  - [Camada de testes (test_main.py)](#camada-de-testes-test_mainpy)
- [Endpoints da API](#endpoints-da-api)
- [Executando a aplicacao](#executando-a-aplicacao)
- [Executando os testes](#executando-os-testes)
- [Detalhamento dos testes](#detalhamento-dos-testes)
  - [Fixtures](#fixtures)
  - [Cenarios de sucesso](#cenarios-de-sucesso)
  - [Cenarios de falha](#cenarios-de-falha)
  - [Casos de borda](#casos-de-borda)
  - [Fluxo completo de integracao](#fluxo-completo-de-integracao)
- [Conceitos-chave abordados](#conceitos-chave-abordados)
- [Referencias](#referencias)

---

## Objetivos de aprendizagem

- Configurar um ambiente de desenvolvimento e teste para uma API Python com banco de dados.
- Implementar uma API RESTful com operacoes CRUD utilizando FastAPI e SQLAlchemy.
- Utilizar fixtures do Pytest para gerenciar o ciclo de vida do banco de dados em testes de integracao.
- Escrever testes de integracao que validam a comunicacao entre a API e o banco de dados.
- Testar cenarios de sucesso, falha e casos de borda em um contexto de integracao.

---

## Pre-requisitos

- Python 3.10 ou superior instalado no sistema.
- Conhecimento basico de Python e programacao orientada a objetos.
- Familiaridade com Pytest (conceitos de fixtures, assertions e organizacao de testes).
- Conhecimento basico de APIs REST e metodos HTTP (GET, POST, PUT, DELETE).
- Pip ou outro gerenciador de pacotes Python.

---

## Estrutura do projeto

```
.
├── database.py        # Configuracao do banco de dados e modelo ORM
├── main.py            # Aplicacao FastAPI com endpoints CRUD
├── test_main.py       # Suite de testes de integracao
├── requirements.txt   # Dependencias do projeto
└── README.md          # Este arquivo
```

| Arquivo          | Responsabilidade                                                  |
|------------------|-------------------------------------------------------------------|
| `database.py`    | Engine do SQLAlchemy, fabrica de sessoes, modelo `User`, `get_db` |
| `main.py`        | Schemas Pydantic, endpoints REST, validacao de entrada            |
| `test_main.py`   | Fixtures de teste, classes de teste organizadas por operacao CRUD |
| `requirements.txt` | Lista de dependencias com versoes fixas                        |

---

## Configuracao do ambiente

### 1. Clonar o repositorio

```bash
git clone <https://github.com/MarcusRochaDeveloper/Testes-de-integra-o-API---Banco-de-dados.git>
cd Testes-de-integra-o-API---Banco-de-dados
```

### 2. Criar e ativar o ambiente virtual

No Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

No Linux ou macOS:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar as dependencias

```bash
pip install -r requirements.txt
```

### Dependencias utilizadas

| Pacote            | Finalidade                                              |
|-------------------|---------------------------------------------------------|
| `fastapi`         | Framework web para construcao da API RESTful            |
| `uvicorn`         | Servidor ASGI para executar a aplicacao FastAPI          |
| `sqlalchemy`      | ORM para mapeamento objeto-relacional e acesso ao banco |
| `pydantic[email]` | Validacao de dados de entrada, incluindo e-mails        |
| `python-multipart`| Suporte a formularios multipart no FastAPI              |
| `pytest`          | Framework de testes                                     |
| `httpx`           | Cliente HTTP assincrono, utilizado pelo TestClient       |

---

## Arquitetura da aplicacao

A aplicacao segue uma arquitetura em camadas com separacao clara de responsabilidades.

```
Requisicao HTTP
      |
      v
  [FastAPI - main.py]
      |  Validacao via Pydantic
      |  Roteamento de endpoints
      v
  [SQLAlchemy - database.py]
      |  Mapeamento ORM
      |  Gerenciamento de sessoes
      v
  [SQLite - users.db]
      Persistencia de dados
```

### Camada de banco de dados (database.py)

Este modulo encapsula toda a configuracao de acesso a dados:

- **Engine**: Conexao com SQLite configurada com `check_same_thread=False` para compatibilidade com FastAPI.
- **SessionLocal**: Fabrica de sessoes do SQLAlchemy para criar sessoes independentes por requisicao.
- **Base**: Classe base declarativa da qual todos os modelos ORM herdam.
- **Modelo User**: Tabela `users` com colunas `id`, `name`, `email` (unico) e `age` (opcional).
- **get_db()**: Generator function usada como dependencia do FastAPI. Cria uma sessao, a fornece ao endpoint e garante seu fechamento ao final.

### Camada da API (main.py)

Define a interface HTTP da aplicacao:

- **Schemas Pydantic**: `UserCreate`, `UserUpdate` e `UserResponse` controlam a validacao de entrada e a serializacao de saida.
- **Validacoes**: Nome obrigatorio (1 a 100 caracteres), e-mail em formato valido e unico, idade entre 0 e 150 (opcional).
- **Endpoints**: CRUD completo mapeado para os metodos HTTP padrao.
- **Tratamento de erros**: Respostas HTTP adequadas (201, 204, 400, 404, 422) com mensagens descritivas.

### Camada de testes (test_main.py)

Suite de testes de integracao que valida o comportamento da aplicacao de ponta a ponta:

- Utiliza um banco de dados separado (`test_users.db`) para nao interferir nos dados de producao.
- As tabelas sao criadas antes de cada teste e removidas ao final, garantindo isolamento.
- A dependencia `get_db` e substituida (override) para apontar para o banco de teste.
- Verificacoes sao feitas tanto via resposta HTTP quanto via consulta direta ao banco.

---

## Endpoints da API

### POST /users/

Cria um novo usuario.

**Corpo da requisicao (JSON):**

```json
{
  "name": "Maria Silva",
  "email": "maria@example.com",
  "age": 30
}
```

**Resposta de sucesso (201 Created):**

```json
{
  "id": 1,
  "name": "Maria Silva",
  "email": "maria@example.com",
  "age": 30
}
```

**Erros possiveis:**
- `400 Bad Request`: E-mail ja cadastrado.
- `422 Unprocessable Entity`: Dados de entrada invalidos (formato de e-mail, nome vazio, idade fora do intervalo).

---

### GET /users/

Lista todos os usuarios com suporte a paginacao.

**Parametros de query (opcionais):**
- `skip` (int, padrao 0): Quantidade de registros a pular.
- `limit` (int, padrao 100): Quantidade maxima de registros retornados.

**Resposta de sucesso (200 OK):**

```json
[
  {
    "id": 1,
    "name": "Maria Silva",
    "email": "maria@example.com",
    "age": 30
  }
]
```

---

### GET /users/{user_id}

Busca um usuario pelo ID.

**Resposta de sucesso (200 OK):**

```json
{
  "id": 1,
  "name": "Maria Silva",
  "email": "maria@example.com",
  "age": 30
}
```

**Erros possiveis:**
- `404 Not Found`: Usuario nao encontrado.

---

### PUT /users/{user_id}

Atualiza os dados de um usuario existente. Apenas os campos enviados serao alterados.

**Corpo da requisicao (JSON) — todos os campos sao opcionais:**

```json
{
  "name": "Maria Oliveira",
  "age": 31
}
```

**Resposta de sucesso (200 OK):**

```json
{
  "id": 1,
  "name": "Maria Oliveira",
  "email": "maria@example.com",
  "age": 31
}
```

**Erros possiveis:**
- `400 Bad Request`: Novo e-mail ja esta em uso por outro usuario.
- `404 Not Found`: Usuario nao encontrado.

---

### DELETE /users/{user_id}

Remove um usuario do banco de dados.

**Resposta de sucesso:** `204 No Content` (sem corpo de resposta).

**Erros possiveis:**
- `404 Not Found`: Usuario nao encontrado.

---

## Executando a aplicacao

Para iniciar o servidor de desenvolvimento:

```bash
uvicorn main:app --reload
```

A API estara disponivel em `http://127.0.0.1:8000`.

A documentacao interativa (Swagger UI) pode ser acessada em `http://127.0.0.1:8000/docs`.

---

## Executando os testes

### Executar todos os testes

```bash
pytest test_main.py -v
```

### Executar com saida detalhada e cobertura de print

```bash
pytest test_main.py -v -s
```

### Executar uma classe de teste especifica

```bash
pytest test_main.py::TestCreateUser -v
```

### Executar um teste individual

```bash
pytest test_main.py::TestCreateUser::test_create_user_success -v
```

### Executar com relatorio de cobertura (requer pytest-cov)

```bash
pip install pytest-cov
pytest test_main.py -v --cov=. --cov-report=term-missing
```

---

## Detalhamento dos testes

Os testes estao organizados em cinco classes, cada uma cobrindo um aspecto do sistema.

### Fixtures

As fixtures gerenciam o ciclo de vida do banco de dados e do cliente de teste:

| Fixture        | Escopo     | Finalidade                                                       |
|----------------|------------|------------------------------------------------------------------|
| `db_session`   | `function` | Cria e destroi as tabelas a cada teste. Fornece uma sessao limpa.|
| `client`       | `function` | Fornece um `TestClient` do FastAPI com o banco de teste injetado.|
| `sample_user`  | `function` | Dicionario com dados validos de um usuario para reuso.           |
| `another_user` | `function` | Segundo usuario para testes que exigem multiplos registros.      |

A tecnica central e o **dependency override**: a fixture `client` substitui a funcao
`get_db` da aplicacao pela versao de teste, redirecionando todas as operacoes de banco
para o SQLite de teste.

### Cenarios de sucesso

| Teste                                  | O que valida                                                         |
|----------------------------------------|----------------------------------------------------------------------|
| `test_create_user_success`             | Criacao retorna 201, dados corretos e registro existe no banco       |
| `test_create_user_without_age`         | Idade e opcional e retorna `null` quando omitida                     |
| `test_list_users_with_data`            | Listagem retorna todos os usuarios cadastrados                       |
| `test_list_users_pagination`           | Parametros `skip` e `limit` controlam a paginacao                    |
| `test_get_user_by_id`                  | Busca por ID retorna o usuario correto                               |
| `test_update_user_name`               | Atualizacao parcial do nome persiste no banco                        |
| `test_update_user_email`              | Atualizacao do e-mail funciona corretamente                          |
| `test_delete_user_success`            | Exclusao retorna 204 e o registro e removido do banco                |

### Cenarios de falha

| Teste                                  | O que valida                                                         |
|----------------------------------------|----------------------------------------------------------------------|
| `test_create_user_duplicate_email`     | E-mail duplicado retorna 400                                         |
| `test_create_user_invalid_email`       | E-mail com formato invalido retorna 422                              |
| `test_create_user_empty_name`          | Nome vazio retorna 422                                               |
| `test_create_user_missing_required_fields` | Requisicao sem campos obrigatorios retorna 422                   |
| `test_get_user_not_found`              | Busca por ID inexistente retorna 404                                 |
| `test_update_user_duplicate_email`     | Atualizar para e-mail ja em uso retorna 400                          |
| `test_update_user_not_found`           | Atualizar usuario inexistente retorna 404                            |
| `test_delete_user_not_found`           | Excluir usuario inexistente retorna 404                              |

### Casos de borda

| Teste                                  | O que valida                                                         |
|----------------------------------------|----------------------------------------------------------------------|
| `test_create_user_negative_age`        | Idade negativa e rejeitada (422)                                     |
| `test_create_user_age_above_limit`     | Idade acima de 150 e rejeitada (422)                                 |
| `test_list_users_empty`                | Listagem com banco vazio retorna lista vazia (nao erro)              |
| `test_delete_user_then_get`            | Apos exclusao, buscar o mesmo usuario retorna 404                    |

### Fluxo completo de integracao

| Teste                                     | O que valida                                                      |
|-------------------------------------------|-------------------------------------------------------------------|
| `test_full_crud_cycle`                    | Ciclo completo: criar, ler, atualizar, ler, excluir, confirmar    |
| `test_multiple_users_isolation`           | Operacoes em um usuario nao afetam outros registros               |
| `test_database_persistence_across_requests`| Dados persistem entre multiplas requisicoes na mesma sessao      |

---

## Conceitos-chave abordados

### Teste de integracao versus teste unitario

Testes unitarios validam funcoes ou metodos isoladamente, geralmente com mocks para dependencias externas. Testes de integracao, por outro lado, validam a interacao real entre componentes do sistema. Neste projeto, os testes verificam o fluxo completo: requisicao HTTP, validacao Pydantic, logica do endpoint, operacao no banco de dados via SQLAlchemy e resposta HTTP.

### Dependency Injection e Override

O FastAPI permite substituir dependencias em tempo de teste atraves do dicionario `app.dependency_overrides`. Isso possibilita redirecionar a funcao `get_db` para um banco de dados de teste sem alterar o codigo de producao.

### Isolamento de testes

Cada teste opera sobre um banco de dados limpo. As tabelas sao criadas no `setup` (via `create_all`) e removidas no `teardown` (via `drop_all`) de cada funcao de teste, eliminando efeitos colaterais entre execucoes.

### Verificacao em duas camadas

Os testes mais rigorosos verificam o resultado em duas camadas:
1. **Resposta HTTP**: Confirma que o status code e o corpo da resposta estao corretos.
2. **Consulta direta ao banco**: Confirma que os dados foram realmente persistidos ou removidos, eliminando a possibilidade de a API retornar dados em cache ou em memoria.

---

## Referencias

- Documentacao do FastAPI: https://fastapi.tiangolo.com/
- Documentacao do SQLAlchemy: https://docs.sqlalchemy.org/
- Documentacao do Pytest: https://docs.pytest.org/
- Documentacao do Pydantic: https://docs.pydantic.dev/
- Documentacao do HTTPX: https://www.python-httpx.org/
