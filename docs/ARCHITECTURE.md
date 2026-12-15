# Arquitetura

## Camadas

```
V3Client          monta as peças e fecha a conexão
  └── OrdersApi        monta caminho e JSON das ordens
        └── AsyncHttpClient  envia a requisição com o token
              └── OAuth2Authenticator  busca e guarda o token
```

Todas compartilham a mesma conexão `httpx.AsyncClient`, criada e fechada pelo `V3Client`.

## Fluxo de uma ordem

1. `RequestVideo(...)` valida os dados (pydantic).
2. `device.orders.apply(...)` converte a ordem no JSON da API.
3. O http pede o token ao auth. Se o token guardado venceu, o auth chama `POST /v1/auth/token`.
4. O http envia `POST /v1/devices/{id}/orders` com `Authorization: Bearer <token>`.
5. A resposta vira `Success(OrdersResponse)` ou `Failure(mensagem)`.

## Result

```python
Result = Success[T] | Failure | ValidationErrors
```

| Tipo | Quando |
|---|---|
| `Success(value)` | a API aceitou |
| `Failure(message)` | erro de rede, de login ou da API |
| `ValidationErrors(errors)` | dado inválido; nada é enviado à API |

O SDK não lança exceção em chamadas à API: todo erro vira `Failure`. A exceção é criar uma ordem inválida direto pelo construtor, que lança o erro do pydantic. Use `.build(...)` para receber `ValidationErrors`.

## Diferenças do SDK Java

- Ordens validam as regras da documentação (vídeo ≤ 3 min, `cam` `"0"`/`"1"`, volume 0–100...).
- Envio para frota (`create_for_fleet`).
- IDs são codificados na URL (`/` não altera o caminho).
- `CONFIG` e `INTERNAL` não têm o campo `type` duplicado.
