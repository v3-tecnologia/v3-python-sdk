# Development Guide

## Prerequisites

- Python 3.10+
- [uv](https://docs.astral.sh/uv/)

## Local Setup

```bash
# Clone the repository
git clone https://github.com/v3-tecnologia/v3-python-sdk
cd v3-python-sdk

# Install dependencies
uv sync

# Run all tests
uv run pytest --cov

# Build artifacts
uv build
```

## Project Structure

```
src/v3_sdk/
├── v3_client.py   # V3ClientFactory, V3Client, Device
├── core/          # config.py, result.py, exceptions.py
├── auth/          # oauth2.py, credentials.py
├── http/          # client.py (abstractions), async_client.py (httpx)
└── api/           # orders/, management/, media/
tests/
├── conftest.py    # fake API
├── unit/
├── integration/
└── fixtures/
```

## Running Examples

```bash
V3_TENANT=... V3_SECRET=... V3_ENVIRONMENT=SANDBOX V3_DEVICE_ID=... \
  uv run python examples/basic_usage.py
```

## Coding Guidelines

### Python Version
Code must run on Python 3.10. Test with `uv run --python 3.10 pytest`.

### Style & Standards
- `uv run ruff format .` and `uv run ruff check .`
- `uv run mypy src tests` (strict mode)
- Line length: 88

### Error Handling
Return a `Result` instead of raising. Network, auth, and API errors become `Failure`; invalid input becomes `ValidationErrors`.

### Testing
Minimum 80% coverage. See [docs/TESTING.md](docs/TESTING.md).

## Module Responsibilities

### core
Environments, `V3Config`, `Result`, exceptions.

### http
`HttpClient` and `AccessTokenProvider` abstractions; `AsyncHttpClient` sends requests with the bearer token.

### auth
OAuth2 client credentials (`POST /v1/auth/token`) with token caching.

### api.orders
Typed commands (`models.py`) and endpoints (`client.py`).

### v3_client
Public entry point: `V3ClientFactory`, `V3Client`, `Device`.

## Adding New Features

### Adding a New Command
See [docs/ADDING_COMMANDS.md](docs/ADDING_COMMANDS.md).

### Adding a New API Module
1. Create `src/v3_sdk/api/<name>/` with `models.py` and `client.py`.
2. Depend on `HttpClient`, not on `AsyncHttpClient`.
3. Expose it from `V3Client`.

## Continuous Integration

`.github/workflows/ci.yml` runs lint, format check, mypy, and tests on Python 3.10 (the minimum supported version).

Run the same checks locally before opening a PR:

```bash
uv run ruff check . && uv run ruff format --check . && uv run mypy src tests && uv run pytest --cov
```

## Troubleshooting

### `ModuleNotFoundError: v3_sdk`
Run commands with `uv run`, or select `.venv/bin/python` as the interpreter in your IDE.

### Imports not resolved in VS Code
Run **Python: Select Interpreter** and choose `.venv/bin/python`, then **Developer: Reload Window**.
