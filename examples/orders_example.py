import asyncio
import os

from v3_sdk import Failure, Success, V3ClientFactory, ValidationErrors
from v3_sdk.api.orders import ConfigAudio, RequestImage, RequestVideo

START = "2026-01-15T12:00:00Z"


async def main() -> None:
    invalid = RequestVideo.build(cam="0", start=START, end="2026-01-15T12:10:00Z")
    if isinstance(invalid, ValidationErrors):
        print("rejected before sending:", invalid.errors)

    async with V3ClientFactory.from_env() as client:
        device = client.device(os.environ["V3_DEVICE_ID"])
        result = await device.orders.apply(
            RequestImage(cam="1", start=START),
            ConfigAudio(enabled=True, global_volume=60),
            correlation_id="example-1",
        )

        match result:
            case Success(response):
                for order in response.orders:
                    print(order.id, order.status)
                status = await device.orders.get(response.orders[0].id)
                print("status:", status)
            case Failure(message):
                print("error:", message)
            case ValidationErrors(errors):
                print("invalid:", errors)


if __name__ == "__main__":
    asyncio.run(main())
