# V3 Python SDK - Quick Reference

## Client Creation

### Standard Initialization
```python
from v3_sdk import V3ClientFactory, V3Environment

async with V3ClientFactory.create(
    tenant="acme",
    secret=secret,
    environment=V3Environment.SANDBOX,  # or PRODUCTION, DEVELOPMENT
) as client:
    ...
```

### With Custom Timeout
```python
V3ClientFactory.create("acme", secret, V3Environment.PRODUCTION, timeout=60)
```

### From Environment Variables
```python
async with V3ClientFactory.from_env() as client:  # V3_TENANT, V3_SECRET, V3_ENVIRONMENT
    ...
```

---

## Creating Commands

### Reboot
```python
Reboot()
```

### Audio Config
```python
ConfigAudio(enabled=True, global_volume=75)
```

### Request Video
```python
RequestVideo(cam="0", start="2026-01-15T12:00:00Z", end="2026-01-15T12:01:00Z")
```

### Validate Without Raising
```python
RequestVideo.build(cam="2", start=..., end=...)  # -> ValidationErrors(...)
```

---

## Sending Orders

```python
device = client.device("device-001")

await device.orders.apply(Reboot())
await device.orders.apply(Reboot(), DeviceState(), correlation_id="req-42")
await device.orders.get("01J...")
await client.orders.create_for_fleet("fleet-001", Reboot())
```

---

## Handling Results

```python
match result:
    case Success(value):
        print(value.id, value.status)
    case Failure(error):
        print(error)
    case ValidationErrors(errors):
        print(errors)
```
