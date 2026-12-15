import asyncio
import os

from v3_sdk import Failure, Success, V3ClientFactory, ValidationErrors
from v3_sdk.api.orders import DeviceState


async def main() -> None:
    async with V3ClientFactory.from_env() as client:
        device = client.device(os.environ["V3_DEVICE_ID"])
        result = await device.orders.apply(DeviceState())

    match result:
        case Success(response):
            print("ordem aceita:", response.orders[0].id)
        case Failure(message):
            print("erro:", message)
        case ValidationErrors(errors):
            print("inválido:", errors)


if __name__ == "__main__":
    asyncio.run(main())
