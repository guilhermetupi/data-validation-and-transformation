# Data Validation and Transformation

Projeto de estudo -- Fase 1 do roadmap de engenharia de dados.

## Objetivo

Praticar validacao e transformacao de dados utilizando **Pydantic** para schemas e **HTTPx** para consumo de APIs.

## Stack

- **Python 3.13+**
- **Pydantic 2.x** -- validacao de dados via type hints
- **HTTPx** -- cliente HTTP com suporte a async e HTTP/2
- **pytest-httpserver** -- servidor HTTP mockado para testes de integracao
- **uv** -- gerenciador de pacotes e ambientes

## Estrutura

```
.
├── src/
│   └── data_validation_and_transformation/
│       ├── __init__.py
│       ├── main.py                # Entry point: orquestra o pipeline
│       ├── post.py                # Modelo Pydantic (Post)
│       ├── fetch_posts.py         # Busca dados da API
│       ├── filter_posts.py        # Filtra lista de posts (usa validate_post)
│       ├── args_parse.py          # CLI (argparse)
│       └── write_csv.py           # Escrita do CSV
├── tests/
│   ├── test_post.py
│   ├── test_args_parse.py
│   ├── test_fetch_posts.py
│   ├── test_filter_posts.py
│   ├── test_write_csv.py
│   └── test_integration.py  # Testes de integracao com pytest-httpserver
├── pyproject.toml
└── README.md
```

## Instalacao

```bash
uv sync
```

## Uso da CLI

O programa e executado via `uv run` e aceita dois argumentos opcionais:

### Uso basico (valores padrao)

```bash
uv run data-validation-and-transformation
```

Comportamento padrao:
- Busca todos os posts de `https://jsonplaceholder.typicode.com/posts`
- Valida cada post contra o schema Pydantic
- Ignora posts invalidos silenciosamente
- Exporta o resultado para `./posts.csv`

### Caminho de saida customizado

```bash
uv run data-validation-and-transformation --output ./data/resultado.csv
```

Cria o diretorio `data/` automaticamente se ele nao existir e escreve o CSV no caminho informado.

### Limitar quantidade de itens

```bash
uv run data-validation-and-transformation --max-items 5
```

Retorna apenas os 5 primeiros posts validos.

### Ambos os parametros juntos

```bash
uv run data-validation-and-transformation --output ./relatorio.csv --max-items 10
```

### Ajuda

```bash
uv run data-validation-and-transformation --help
```

Exibe:

```
usage: Data Validation and Transformation CLI [-h] [--output OUTPUT] [--max-items MAX_ITEMS]

Data Validation and Transformation CLI

options:
  -h, --help            show this help message and exit
  --output OUTPUT       Output path
  --max-items MAX_ITEMS Max number of items
```

## Fluxo da aplicacao

```
API (JSONPlaceholder)
         |
         v
   fetch_posts()          -- requisicao HTTP GET via httpx
         |
         v
   filter_posts()         -- itera sobre a lista bruta
         |
         +-- validate_post() -- valida cada dict contra Post (Pydantic)
         |                     (posts invalidos sao ignorados)
         v
   args_parse()           -- le --output e --max-items da CLI
         |
         v
   write_csv()            -- escreve CSV com cabecalho userId, id, title, body
         |
         v
   posts.csv              -- arquivo de saida
```

Pipeline resumida:

```
fetch_posts() --> filter_posts() --> write_csv() --> posts.csv
                     |                   |
                validate_post()     args_parse()
```

## Testes

```bash
uv run pytest tests/ -v
```

57 testes cobrindo todos os modulos:

- **Validacao do modelo Pydantic** (33 testes) -- `test_post.py`: criacao, tipos invalidos, valores negativos, campos obrigatorios, frozen, imutabilidade, representacao string, igualdade entre instancias
- **Validacao individual** (2 testes) -- `test_filter_posts.py` / `TestValidatePost`: `validate_post()` aceita dict valido e rejeita dict invalido com `ValidationError`
- **Filtro e validacao de dados** (5 testes) -- `test_filter_posts.py` / `TestFilterPosts`: lista vazia, `None`, todos validos, lista mista, todos invalidos
- **Escrita de CSV** (4 testes) -- `test_write_csv.py`: criacao de diretorios-pai, conteudo correto, lista vazia
- **Parsing de argumentos CLI** (4 testes) -- `test_args_parse.py`: valores padrao, caminho customizado, `--max-items`, ambos parametros
- **Fetch HTTP com mocking** (3 testes) -- `test_fetch_posts.py`: requisicao bem-sucedida, resposta nao-lista, erro HTTP via `unittest.mock.patch`
- **Testes de integracao com pytest-httpserver** (4 testes) -- `test_integration.py`: servidor HTTP local mockado validando o pipeline completo (happy path, resposta HTML, JSON nao-lista, posts invalidos)

### Testes de integracao com pytest-httpserver

O `pytest-httpserver` permite simular uma API HTTP real sem fazer requisicoes de rede externa. O funcionamento e:

1. O fixture `httpserver` do `pytest-httpserver` levanta um servidor HTTP local em uma porta efemera durante a execucao do teste
2. O teste configura uma resposta esperada com `httpserver.expect_request()` e `.respond_with_json()`
3. O codigo sob teste recebe a URL do servidor local (via injecao de dependencia ou `monkeypatch`)
4. Ao final do teste o servidor e automaticamente derrubado

Isso elimina a dependencia de rede externa (JSONPlaceholder) e torna os testes deterministicos e rapidos.

## Conceitos abordados

- Modelagem de dados com Pydantic (`BaseModel`, `Field`)
- Validacao e tratamento de erros (`model_validate`, `ValidationError`)
- Chamadas HTTP com HTTPx e mocking com `unittest.mock.patch`
- Pipeline ETL: extrair -> validar -> transformar -> exportar
- Testes automatizados com pytest (`tmp_path`, `pytest.raises`, `MonkeyPatch`)
- Testes de integracao com `pytest-httpserver` (servidor HTTP mockado em memoria)
