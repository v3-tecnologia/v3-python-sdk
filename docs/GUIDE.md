# Guia de uso

## Criar o cliente

```python
from v3_sdk import V3ClientFactory, V3Environment

async with V3ClientFactory.from_env() as client:                              # lê V3_TENANT, V3_SECRET, V3_ENVIRONMENT
    ...

async with V3ClientFactory.create("acme", "secret", V3Environment.SANDBOX) as client:
    ...
```

Use sempre `async with`: ele fecha a conexão no final. Timeout padrão: 30s (`timeout=`).

## Enviar ordens

```python
from v3_sdk.api.orders import Reboot, RequestImage

device = client.device("device-001")

await device.orders.apply(Reboot())
await device.orders.apply(Reboot(), RequestImage(cam="1", start="2026-01-15T12:00:00Z"))
await device.orders.apply(Reboot(), correlation_id="pedido-42")
await client.orders.create_for_fleet("fleet-001", Reboot())
```

## Consultar uma ordem

```python
result = await device.orders.get("01J...")
```

## Tratar o resultado

```python
match result:
    case Success(response):
        ...
    case Failure(message):
        ...
    case ValidationErrors(errors):
        ...
```

## Validar antes de enviar

```python
result = RequestVideo.build(cam="2", start=..., end=...)
# ValidationErrors(errors=("cam: Input should be '0' or '1'",))
```

## Ordens disponíveis

| Classe | Tipo na API |
|---|---|
| `AddWifi`, `DeleteWifi` | `ADD_WIFI`, `DELETE_WIFI` |
| `DeviceState`, `Reboot` | `DEVICE_STATE`, `REBOOT` |
| `RequestImage`, `RequestVideo` | `REQUEST_IMAGE`, `REQUEST_VIDEO` |
| `VisionConfig` | `VISION_CONFIG` |
| `Periodic` | `PERIODIC` |
| `DataplanConfig` | `DATAPLAN_CONFIG` |
| `ConfigAudio`, `ConfigAudioEvent` | `CONFIG_AUDIO`, `CONFIG_AUDIO_EVENT` |
| `Config`, `Internal` | `CONFIG`, `INTERNAL` |

Parâmetros e regras de cada ordem: [documentação de Ordens](https://developer.v3control.com).
