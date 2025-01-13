import asyncio
from bleak import BleakClient, BleakError

# Heart rate measurement characteristic UUID
heart_rate_data = "00002a37-0000-1000-8000-00805f9b34fb"

async def read_heart_rate(client, device, heart_rate_data):
    async def heart_rate_callback(sender, data):
        heart_rate = data[1]
        print(f"Heart Rate for {device}: {heart_rate}")
    # Ensure the client is connected
    if not client.is_connected:
        print(f"Connecting to {device}...")
        await client.connect()
    # Start the heart rate notification
    await client.start_notify(heart_rate_data, heart_rate_callback)
    # Limiting the duration of the reading (e.g., 5 seconds)
    await asyncio.sleep(1)
    await client.stop_notify(heart_rate_data)
async def connecting(client, device):
    print(f"Connecting to {device}...")
    await client.connect()

async def main():
    DevicesKnown = {
        1: "A0:9E:1A:91:18:BC",
        2: "A0:9E:1A:91:18:DB",
        3: "A0:9E:1A:91:18:E4",
        4: "A0:9E:1A:91:18:72",
        5: "A0:9E:1A:91:18:91"
    }
    # Create a dictionary to store BleakClient objects for each device
    clients = {}
    # Initialize BleakClient objects for each device in DevicesKnown
    for device_name, device_address in DevicesKnown.items():
        clients[device_name] = BleakClient(device_address)
    # Use async with to manage all the clients
    for device_name, client in clients.items():
        await connecting(client, f"device{device_name}")   
        # The clients will remain connected for as long as needed
    while True:
        for device_name, client in clients.items():
            await read_heart_rate(client, f"device{device_name}", heart_rate_data)

if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())
