import asyncio
from bleak import BleakClient

async def read_heart_rate(address):
    async with BleakClient(address) as client:
        if await client.is_connected():
            heart_rate = await client.read_gatt_char('CHARACTERISTIC_UUID')
            return heart_rate
        else:
            raise Exception(f"Failed to connect to {address}")

async def main():
    address1 = "A0:9E:1A:91:18:BC"
    address2 = "A0:9E:1A:91:18:DB"

    try:
        # Eerst de verbinding maken met apparaat 1
        result1 = await read_heart_rate(address1)
        print(f"Heart rate from device 1: {result1}")

        # Voeg hier een kleine vertraging toe
        await asyncio.sleep(0.5)  # bijvoorbeeld 0.5 seconde

        # Daarna de verbinding maken met apparaat 2
        result2 = await read_heart_rate(address2)
        print(f"Heart rate from device 2: {result2}")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())

