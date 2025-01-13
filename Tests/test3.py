import asyncio
from bleak import BleakClient

device_address = "A0:9E:1A:91:18:72"
# Heart rate measurement characteristic UUID
heart_rate_data = "00002a37-0000-1000-8000-00805f9b34fb"

async def main():
    client = None
    try:
        async with BleakClient(device_address) as client:
            print("Connected to device")
            
            def heart_rate_callback(sender, data):
                heart_rate = data[1]
                print(f"Heart Rate: {heart_rate}")
            
            await client.start_notify(heart_rate_data, heart_rate_callback)
            print("Listening for notifications... Press Ctrl+C to stop.")
            while True:
                await asyncio.sleep(1)
    except asyncio.CancelledError:
        print("Program interrupted. Cleaning up...")
    finally:
        if client is not None:
            try:
                await client.stop_notify(heart_rate_data)
                print("Stopped notifications.")
            except Exception:
                pass
            if client.is_connected:
                await client.disconnect()
                print("Disconnected from the device.")
            print("Programma wordt afgesloten")

if __name__ == "__main__":
    asyncio.run(main())
