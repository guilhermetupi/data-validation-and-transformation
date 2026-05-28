# Data Validation and Transformation

Projeto de estudo — Fase 1 do roadmap de engenharia de dados.

## Objetivo

Praticar validação e transformação de dados utilizando **Pydantic** para schemas e **HTTPx** para consumo de APIs.

## Stack

- **Python 3.13+**
- **Pydantic 2.x** — validação de dados via type hints
- **HTTPx** — cliente HTTP com suporte a async e HTTP/2
- **uv** — gerenciador de pacotes e ambientes

## Estrutura

```
.
├── src/
│   └── data_validation_and_transformation/
│       ├── __init__.py
│       ├── main.py
│       ├── post.py             # Modelo Pydantic
│       ├── fetch_posts.py      # Busca dados da API
│       ├── filter_posts.py     # Valida e filtra posts
│       ├── args_parse.py       # CLI (argparse)
│       └── write_csv.py        # Escrita do CSV
├── tests/
│   ├── test_post.py
│   ├── test_args_parse.py
│   ├── test_fetch_posts.py
│   ├── test_filter_posts.py
│   └── test_write_csv.py
├── pyproject.toml
└── README.md
```

## Instalação

```bash
uv sync
```

## Execução

```bash
uv run data-validation-and-transformation --output ./posts.csv --max-items 10
```

## Testes

```bash
uv run pytest tests/ -v
```

51 testes cobrindo todos os módulos:
- Validação do modelo Pydantic (33 testes)
- Filtro e validação de dados (5 testes)
- Escrita de CSV (4 testes)
- Parsing de argumentos CLI (4 testes)
- Fetch HTTP com mocking (3 testes)
- Cobertura adicional de tipos, igualdade e representação

## Conceitos abordados

- Modelagem de dados com Pydantic (`BaseModel`, `Field`)
- Validação e tratamento de erros (`model_validate`, `ValidationError`)
- Chamadas HTTP com HTTPx e mocking com `unittest.mock.patch`
- Pipeline ETL: extrair → validar → transformar → exportar
- Testes automatizados com pytest (`tmp_path`, `pytest.raises`, `MonkeyPatch`)
