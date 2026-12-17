import json
from pathlib import Path
from typing import Any

import pytest

from v3_sdk.api import orders

PAYLOADS = json.loads(
    (Path(__file__).parent.parent / "fixtures/orders.json").read_text()
)


@pytest.mark.parametrize("name", PAYLOADS)
def test_order_payload(name: str) -> None:
    case: dict[str, Any] = PAYLOADS[name]
    command = getattr(orders, name)(**case["input"])

    assert command.to_order() == case["expected"]
