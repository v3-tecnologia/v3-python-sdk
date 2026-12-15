# Desenvolvimento

## Setup

```bash
uv sync
```

## Comandos

| Comando | O que faz |
|---|---|
| `uv run pytest --cov` | testes + cobertura (mínimo 80%) |
| `uv run ruff check .` | lint |
| `uv run ruff format .` | formatação |
| `uv run mypy src tests` | tipos (modo strict) |
| `uv run --python 3.10 pytest` | testa na versão mínima suportada |
| `uv build` | gera o pacote em `dist/` |

Antes de abrir um PR:

```bash
uv run ruff check . && uv run mypy src tests && uv run pytest --cov
```

## Estrutura

```
src/v3_sdk/
├── v3_client.py     # V3ClientFactory, V3Client
├── core/            # config, Result, exceções
├── auth/            # OAuth2 + cache do token
├── http/            # cliente HTTP async
└── api/
    ├── orders/      # ordens (modelos + endpoints)
    ├── management/  # scaffold
    └── media/       # scaffold
```
