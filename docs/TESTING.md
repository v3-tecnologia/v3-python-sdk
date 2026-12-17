# Testing Guide

## Test Strategy

Tests use a fake API (`httpx.MockTransport`), so they need no network or credentials.

## Running Tests

### Run all tests
```bash
uv run pytest
```

### Run a specific file
```bash
uv run pytest tests/unit/test_auth.py
```

### Generate coverage report
```bash
uv run pytest --cov --cov-report=html
# Coverage report: htmlcov/index.html
```

## Test Categories

| Path | Covers |
|---|---|
| `tests/unit/` | auth and order payloads in isolation |
| `tests/integration/test_client.py` | full flow through `V3Client`: success and errors |
| `tests/fixtures/orders.json` | expected payload for each command |

## Mocking Strategy

`tests/conftest.py` provides:

- `FakeApi`: answers the token and API calls with configurable responses (or exceptions) and records every request.
- `make_client(api)`: builds a `V3Client` wired to a `FakeApi`.

```python
api = FakeApi(token=httpx.Response(401))
result = await make_client(api).device("d1").orders.apply(Reboot())
assert result == Failure("Authentication failed: HTTP 401")
```

## Continuous Integration

`.github/workflows/ci.yml` runs lint, format check, mypy, and tests on Python 3.10 (the minimum supported version).

## Test Coverage Goals

Minimum 80%, enforced by `fail_under` in `pyproject.toml`.
