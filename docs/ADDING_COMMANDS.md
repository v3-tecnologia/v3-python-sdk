# Adding New Commands

## Quick Template

```python
class MyCommand(OrderCommand):
    order_type: ClassVar[str] = "MY_COMMAND"

    my_field: str = Field(min_length=1)
```

## Real Example: DeleteWifi

### 1. Create the Command Class

In `src/v3_sdk/api/orders/models.py`:

```python
class DeleteWifi(OrderCommand):
    order_type: ClassVar[str] = "DELETE_WIFI"

    ssid: str = Field(min_length=1)
```

Export it in `src/v3_sdk/api/orders/__init__.py`.

### 2. Use It in Code

```python
await device.orders.apply(DeleteWifi(ssid="MyNetwork"))
```

Generated payload:

```json
{"type": "DELETE_WIFI", "parameters": [{"ssid": "MyNetwork"}]}
```

## Pattern Guidelines

### Command Type Names
`order_type` must match the API type exactly (`UPPER_SNAKE_CASE`).

### Parameters
- Fields become the single item of `parameters`; `None` fields are omitted.
- Commands without fields send no `parameters`.
- Use `Field(...)` constraints and `@model_validator` for API rules.

### JSON Names
Fields are snake_case by default. When the API uses another name, set an alias:

```python
global_volume: int | None = Field(default=None, alias="globalVolume")
```

For a fully camelCase command, use `model_config = ConfigDict(alias_generator=to_camel)`.

## Testing Your Command

Add the expected payload to `tests/fixtures/orders.json`:

```json
"DeleteWifi": {
  "input": {"ssid": "MyWiFiNetwork"},
  "expected": {"type": "DELETE_WIFI", "parameters": [{"ssid": "MyWiFiNetwork"}]}
}
```

`tests/unit/test_orders.py` picks it up automatically.

## File Locations

| What | Where |
|---|---|
| Command classes | `src/v3_sdk/api/orders/models.py` |
| Exports | `src/v3_sdk/api/orders/__init__.py` |
| Payload fixtures | `tests/fixtures/orders.json` |

## Available Commands

See [GUIDE.md](GUIDE.md#available-typed-commands).
