# Data Validation and Transformation

Study project -- Phase 1 of the data engineering roadmap.

## Objective

Practice data validation and transformation using **Pydantic** for schemas and **HTTPx** for API consumption.

## Stack

- **Python 3.13+**
- **Pydantic 2.x** -- data validation via type hints
- **HTTPx** -- HTTP client with async and HTTP/2 support
- **pytest-httpserver** -- mocked HTTP server for integration tests
- **uv** -- package and environment manager

## Structure

```
.
├── src/
│   └── data_validation_and_transformation/
│       ├── __init__.py
│       ├── main.py                # Entry point: orchestrates the pipeline
│       ├── post.py                # Pydantic model (Post)
│       ├── fetch_posts.py         # Fetches data from the API
│       ├── filter_posts.py        # Filters the post list (uses validate_post)
│       ├── args_parse.py          # CLI (argparse)
│       └── write_csv.py           # CSV writing
├── tests/
│   ├── test_post.py
│   ├── test_args_parse.py
│   ├── test_fetch_posts.py
│   ├── test_filter_posts.py
│   ├── test_write_csv.py
│   └── test_integration.py  # Integration tests with pytest-httpserver
├── pyproject.toml
└── README.md
```

## Installation

```bash
uv sync
```

## CLI Usage

The program is executed via `uv run` and accepts two optional arguments:

### Basic usage (default values)

```bash
uv run data-validation-and-transformation
```

Default behavior:
- Fetches all posts from `https://jsonplaceholder.typicode.com/posts`
- Validates each post against the Pydantic schema
- Silently ignores invalid posts
- Exports the result to `./posts.csv`

### Custom output path

```bash
uv run data-validation-and-transformation --output ./data/results.csv
```

Automatically creates the `data/` directory if it doesn't exist and writes the CSV to the specified path.

### Limit item count

```bash
uv run data-validation-and-transformation --max-items 5
```

Returns only the first 5 valid posts.

### Both parameters together

```bash
uv run data-validation-and-transformation --output ./report.csv --max-items 10
```

### Help

```bash
uv run data-validation-and-transformation --help
```

Displays:

```
usage: Data Validation and Transformation CLI [-h] [--output OUTPUT] [--max-items MAX_ITEMS]

Data Validation and Transformation CLI

options:
  -h, --help            show this help message and exit
  --output OUTPUT       Output path
  --max-items MAX_ITEMS Max number of items
```

## Application Flow

```
API (JSONPlaceholder)
         |
         v
   fetch_posts()          -- HTTP GET request via httpx
         |
         v
   filter_posts()         -- iterates over the raw list
         |
         +-- validate_post() -- validates each dict against Post (Pydantic)
         |                     (invalid posts are ignored)
         v
   args_parse()           -- reads --output and --max-items from CLI
         |
         v
   write_csv()            -- writes CSV with header userId, id, title, body
         |
         v
   posts.csv              -- output file
```

Pipeline summary:

```
fetch_posts() --> filter_posts() --> write_csv() --> posts.csv
                     |                   |
                validate_post()     args_parse()
```

## Tests

```bash
uv run pytest tests/ -v
```

57 tests covering all modules:

- **Pydantic model validation** (33 tests) -- `test_post.py`: creation, invalid types, negative values, required fields, frozen, immutability, string representation, instance equality
- **Individual validation** (2 tests) -- `test_filter_posts.py` / `TestValidatePost`: `validate_post()` accepts valid dict and rejects invalid dict with `ValidationError`
- **Data filtering and validation** (5 tests) -- `test_filter_posts.py` / `TestFilterPosts`: empty list, `None`, all valid, mixed list, all invalid
- **CSV writing** (4 tests) -- `test_write_csv.py`: parent directory creation, correct content, empty list
- **CLI argument parsing** (4 tests) -- `test_args_parse.py`: default values, custom path, `--max-items`, both parameters
- **HTTP fetch with mocking** (3 tests) -- `test_fetch_posts.py`: successful request, non-list response, HTTP error via `unittest.mock.patch`
- **Integration tests with pytest-httpserver** (4 tests) -- `test_integration.py`: mocked local HTTP server validating the full pipeline (happy path, HTML response, non-list JSON, invalid posts)

### Integration tests with pytest-httpserver

`pytest-httpserver` allows simulating a real HTTP API without making external network requests. Here's how it works:

1. The `httpserver` fixture from `pytest-httpserver` spins up a local HTTP server on an ephemeral port during test execution
2. The test configures an expected response using `httpserver.expect_request()` and `.respond_with_json()`
3. The code under test receives the local server URL (via dependency injection or `monkeypatch`)
4. The server is automatically torn down at the end of the test

This eliminates the dependency on external networks (JSONPlaceholder) and makes tests deterministic and fast.

## Concepts Covered

- Data modeling with Pydantic (`BaseModel`, `Field`)
- Validation and error handling (`model_validate`, `ValidationError`)
- HTTP calls with HTTPx and mocking with `unittest.mock.patch`
- ETL pipeline: extract -> validate -> transform -> export
- Automated testing with pytest (`tmp_path`, `pytest.raises`, `MonkeyPatch`)
- Integration testing with `pytest-httpserver` (in-memory mocked HTTP server)
