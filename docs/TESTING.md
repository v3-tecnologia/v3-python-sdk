# Testes

```bash
uv run pytest --cov
```

## Estratégia

Os testes percorrem o fluxo completo pelo `V3Client`, como o usuário usa o SDK. A API é simulada com `httpx.MockTransport`: não precisa de rede nem de credenciais.

| Arquivo | Conteúdo |
|---|---|
| `tests/conftest.py` | API falsa (`FakeApi`) e `make_client` |
| `tests/test_integration.py` | fluxo de sucesso e de erro |

O `FakeApi` responde o que o teste definir e guarda cada requisição recebida, para conferir URL, headers e JSON.

## Cobertura

Mínimo de 80%, configurado no `pyproject.toml`. O `pytest --cov` falha abaixo disso.
