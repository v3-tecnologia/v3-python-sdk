# SDK Usage Guide

## Table of Contents

- [Installation](#installation)
- [Creating Clients](#creating-clients)
- [Working with Results](#working-with-results)
- [Orders API](#orders-api)
- [Error Handling](#error-handling)
- [Configuration via Environment Variables](#configuration-via-environment-variables)
- [Best Practices](#best-practices)

## Installation

```bash
uv add git+https://github.com/v3-tecnologia/v3-python-sdk
```

## Creating Clients

### Simple Direct Client
```python
async with V3ClientFactory.create("acme", secret, V3Environment.SANDBOX) as client:
    ...
```

### With Custom Timeout
```python
V3ClientFactory.create("acme", secret, V3Environment.SANDBOX, timeout=60)
```

Always use `async with` so the connection is closed. Default timeout: 30 seconds.

## Working with Results

### Pattern Matching (Recommended)
```python
match result:
    case Success(value):
        ...
    case Failure(error):
        ...
    case ValidationErrors(errors):
        ...
```

### Checking Success/Failure
```python
if isinstance(result, Success):
    print(result.value.id)
```

## Orders API

### Create Order with Typed Command
```python
device = client.device("device-001")
result = await device.orders.apply(RequestImage(cam="1", start="2026-01-15T12:00:00Z"))
```

### Multiple Orders and Correlation ID
```python
await device.orders.apply(Reboot(), DeviceState(), correlation_id="req-42")
```

### Fleet Orders
```python
await client.orders.create_for_fleet("fleet-001", Reboot())
```

### Get Order
```python
await device.orders.get("01J...")
```

### Available Typed Commands

| Class | API type |
|---|---|
| `AddWifi`, `DeleteWifi` | `ADD_WIFI`, `DELETE_WIFI` |
| `DeviceState`, `Reboot` | `DEVICE_STATE`, `REBOOT` |
| `RequestImage`, `RequestVideo` | `REQUEST_IMAGE`, `REQUEST_VIDEO` |
| `VisionConfig` | `VISION_CONFIG` |
| `Periodic` | `PERIODIC` |
| `DataplanConfig` | `DATAPLAN_CONFIG` |
| `ConfigAudio`, `ConfigAudioEvent` | `CONFIG_AUDIO`, `CONFIG_AUDIO_EVENT` |
| `Config`, `Internal` | `CONFIG`, `INTERNAL` |

## Error Handling

### Validation Errors
```python
result = RequestVideo.build(cam="2", start=..., end=...)
# ValidationErrors(errors=("cam: Input should be '0' or '1'",))
```

### Network and API Errors
Returned as `Failure`, never raised:

| Situation | Message |
|---|---|
| Login rejected | `Authentication failed: HTTP 401` |
| No connection during login | `Token refresh failed: ...` |
| API error | `HTTP 400: <body>` |
| Timeout | `Request failed: ...` |
| Unexpected response | `Invalid response body` |

## Configuration via Environment Variables

```bash
export V3_TENANT=acme
export V3_SECRET=your_secret
export V3_ENVIRONMENT=SANDBOX
```

```python
async with V3ClientFactory.from_env() as client:
    ...
```

Missing variables raise `ConfigurationError`.

## Best Practices

1. Reuse one client; the token is cached between calls.
2. Use `SANDBOX` for testing; `V3_ENVIRONMENT` defaults to `PRODUCTION`.
3. Use `correlation_id` to track orders across systems.
4. An accepted order (`PENDING`) is not executed yet; check it with `orders.get`.
5. Never commit secrets; keep them in `.env` (ignored by git).
