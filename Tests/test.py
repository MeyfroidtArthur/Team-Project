import asyncio
from bleak import BleakClient

# Replace with your device's address
device_address1 = "A0:9E:1A:91:18:BC"
device_address2 = "A0:9E:1A:91:18:DB"
# Heart rate measurement characteristic UUID
heart_rate_data = "00002a37-0000-1000-8000-00805f9b34fb"
#batterij_data = "00002a19-0000-1000-8000-00805f9b34fb"

async def read_heart_rate(client, device, heart_rate_data):
    def heart_rate_callback(sender, data):
        heart_rate = data[1]
        print(f"Heart Rate for {device}: {heart_rate}")

    await client.start_notify(heart_rate_data, heart_rate_callback)

    # Read battery level
    #batterij_value = await client.read_gatt_char(batterij_data)
    #batterij = batterij_value[0]  # Eerste byte bevat batterijpercentage
    #print(f"Batterij for {device}: {batterij}%")
    # Limiting the duration of the reading (e.g., 5 seconds)
    print(f"Finished reading for {device}")

async def main():
    # Maak de client één keer aan en behoud deze gedurende het proces
    async with BleakClient(device_address1) as client1, BleakClient(device_address2) as client2:
        while True:
            await read_heart_rate(client1, "device1", heart_rate_data)
            await asyncio.sleep(3)
            await read_heart_rate(client2, "device2", heart_rate_data)
            await asyncio.sleep(3)

if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())


