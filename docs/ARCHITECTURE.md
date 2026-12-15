# Architecture

## Layers

```
V3Client                     builds the components, owns the connection
└── OrdersApi                builds paths and order payloads
    └── AsyncHttpClient      sends requests with the bearer token
        └── OAuth2Authenticator   fetches and caches the token
```

`http/client.py` defines the abstractions (`HttpClient`, `AccessTokenProvider`); `http/async_client.py` implements them with `httpx`. All layers share one `httpx.AsyncClient`, created and closed by `V3Client`.

## Request Flow

1. `RequestVideo(...)` validates the input.
2. `device.orders.apply(...)` converts the command to the API payload.
3. The HTTP client asks the authenticator for a token. If the cached token expired, it calls `POST /v1/auth/token`.
4. The HTTP client sends `POST /v1/devices/{id}/orders` with `Authorization: Bearer <token>`.
5. The response becomes `Success(OrdersResponse)` or `Failure(message)`.

## Result Pattern

```python
Result = Success[T] | Failure | ValidationErrors
```

| Type | When |
|---|---|
| `Success(value)` | the API accepted the request |
| `Failure(message)` | network, authentication, or API error |
| `ValidationErrors(errors)` | invalid input; nothing is sent |

Creating a command directly with invalid data raises a `pydantic.ValidationError`. Use `.build(...)` to get `ValidationErrors` instead.

## Differences from the Java SDK

- Commands validate the API rules (video ≤ 3 minutes, `cam` `"0"`/`"1"`, volume 0–100, ...).
- Fleet orders (`create_for_fleet`).
- IDs are URL-encoded.
- `CONFIG` and `INTERNAL` do not duplicate the `type` field.
- `DEVELOPMENT` resolves to `http://localhost:8080` (Java builds `{tenant}localhost:8080`).
