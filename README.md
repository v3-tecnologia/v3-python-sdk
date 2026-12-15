# V3 Python SDK

An async, modular Python SDK for the V3 API. Python port of the [V3 Java SDK](https://github.com/v3-tecnologia/v3-java-sdk).

## Features

- **Async-first**: built on `httpx` and `async`/`await`
- **Result Pattern**: type-safe error handling with `Success | Failure | ValidationErrors`
- **Typed Commands**: one `pydantic` model per order type, validated before sending
- **Modular Design**: separate packages for core, auth, HTTP, and APIs
- **Minimal Dependencies**: `httpx`, `pydantic`, `typing-extensions`
- **Python 3.10+**
- **Tenant-Aware**: builds URLs from the environment (PRODUCTION, SANDBOX, DEVELOPMENT) and tenant

## Quick Start

### Installation

Not yet published to PyPI. Install from GitHub:

```bash
uv add git+https://github.com/v3-tecnologia/v3-python-sdk
```

### Basic Usage

```python
import asyncio
import os

from v3_sdk import Failure, Success, V3ClientFactory, V3Environment, ValidationErrors
from v3_sdk.api.orders import Reboot


async def main() -> None:
    async with V3ClientFactory.create(
        tenant=os.environ["V3_TENANT"],
        secret=os.environ["V3_SECRET"],
        environment=V3Environment.PRODUCTION,
    ) as client:
        device = client.device("device-001")
        result = await device.orders.apply(Reboot())

    match result:
        case Success(value):
            print(f"Created: {value.id}")
        case Failure(error):
            print(f"Error: {error}")
        case ValidationErrors(errors):
            print(f"Validation: {errors}")


asyncio.run(main())
```

## Architecture

| Layer | Java | Python |
|---|---|---|
| Core | `v3-sdk-core` | `v3_sdk.core` |
| HTTP | `v3-sdk-http` | `v3_sdk.http` |
| Auth | `v3-sdk-auth` | `v3_sdk.auth` |
| APIs | `v3-sdk-api-*` | `v3_sdk.api.*` |
| Public SDK | `v3-java-sdk` | `v3_sdk` |

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Documentation

### Quick References
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md): common snippets

### Getting Started
- [docs/GUIDE.md](docs/GUIDE.md): usage guide
- [examples/](examples/): runnable examples

### Extension & Development
- [DEVELOPMENT.md](DEVELOPMENT.md): local setup and workflow
- [docs/ADDING_COMMANDS.md](docs/ADDING_COMMANDS.md): adding new order types
- [docs/TESTING.md](docs/TESTING.md): testing strategy
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): layers and request flow

## Development

```bash
uv sync
uv run pytest --cov
```

See [DEVELOPMENT.md](DEVELOPMENT.md).

## Project Structure

```
src/v3_sdk/
├── v3_client.py     # V3ClientFactory, V3Client, Device
├── core/            # config, Result, exceptions
├── auth/            # OAuth2 client credentials + token cache
├── http/            # HTTP abstractions + httpx implementation
└── api/
    ├── orders/      # typed commands and Orders API
    ├── management/  # scaffold
    └── media/       # scaffold
```

## Key Concepts

### Typed Commands

Each order type is a `pydantic` model. Invalid data is rejected before any request:

```python
RequestVideo(cam="0", start="2026-01-15T12:00:00Z", end="2026-01-15T12:01:00Z")
```

### Result Pattern

Every API call returns `Result[T] = Success[T] | Failure | ValidationErrors`. API errors never raise exceptions.

## Testing

```bash
uv run pytest --cov
```

Minimum coverage: 80%. See [docs/TESTING.md](docs/TESTING.md).

## SDK Clients

### Orders API
Send orders to a device or fleet and query their status. 13 typed commands.

### Management API
Scaffold, not implemented yet.

### Media API
Scaffold, not implemented yet.

## Configuration

| Variable | Required | Example |
|---|---|---|
| `V3_TENANT` | yes | `acme` |
| `V3_SECRET` | yes | |
| `V3_ENVIRONMENT` | no (default `PRODUCTION`) | `SANDBOX` |

| Environment | Base URL |
|---|---|
| `PRODUCTION` | `https://{tenant}.v3control.com` |
| `SANDBOX` | `https://{tenant}.v3sandbox.com` |
| `DEVELOPMENT` | `http://localhost:8080` |

## License

(To be specified)

## Support

For issues, questions, or contributions, please open an issue or pull request.
