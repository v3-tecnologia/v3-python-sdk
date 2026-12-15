# v3-python-sdk

SDK Python assíncrono para a API da V3. Porta do `v3-java-sdk`.

- Python 3.10+
- `httpx` (async) e `pydantic`
- Toda chamada devolve um `Result`: `Success`, `Failure` ou `ValidationErrors`

## Instalação

```bash
uv add git+https://github.com/v3-tecnologia/v3-python-sdk
```

## Uso rápido

```python
import asyncio

from v3_sdk import Failure, Success, V3ClientFactory, ValidationErrors
from v3_sdk.api.orders import RequestVideo


async def main() -> None:
    async with V3ClientFactory.from_env() as client:
        order = RequestVideo(
            cam="0", start="2026-01-15T12:00:00Z", end="2026-01-15T12:01:00Z"
        )
        result = await client.device("device-001").orders.apply(order)

    match result:
        case Success(response):
            print(response.orders[0].status)  # PENDING
        case Failure(message):
            print("erro:", message)
        case ValidationErrors(errors):
            print("inválido:", errors)


asyncio.run(main())
```

## Configuração

| Variável | Obrigatória | Exemplo |
|---|---|---|
| `V3_TENANT` | sim | `acme` |
| `V3_SECRET` | sim | — |
| `V3_ENVIRONMENT` | não (padrão `PRODUCTION`) | `SANDBOX` |

Sem variáveis de ambiente:

```python
async with V3ClientFactory.create("acme", "secret", V3Environment.SANDBOX) as client:
    ...
```

## Documentação

- [Guia de uso](docs/GUIDE.md)
- [Arquitetura](docs/ARCHITECTURE.md)
- [Testes](docs/TESTING.md)
- [Desenvolvimento](DEVELOPMENT.md)
- [Exemplos](examples/)
