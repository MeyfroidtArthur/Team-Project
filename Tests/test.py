import asyncio
import json
from bleak import BleakClient
from datetime import datetime
from azure.iot.device.aio import IoTHubDeviceClient
from azure.iot.device import Message

# Replace with your device's address
DevicesKnown = {
    1: "A0:9E:1A:91:18:BC",
    2: "A0:9E:1A:91:18:DB",
    3: "A0:9E:1A:91:18:E4",
    4: "A0:9E:1A:91:18:72",
    5: "A0:9E:1A:91:18:91"
}
# Heart rate measurement characteristic UUID
heart_rate_data = "00002a37-0000-1000-8000-00805f9b34fb"

# IoT Hub connection string

async def read_heart_rate(address, device_client):
    async with BleakClient(address) as client:
        print("Connected to device")
        
        time = datetime.now()

        def heart_rate_callback(sender, data):
            nonlocal time  # Access the nonlocal time variable
            heart_rate = data[1]
            print(f"Heart Rate: {heart_rate}")
            print((datetime.now() - time).total_seconds())
            if (datetime.now() - time).total_seconds() >= 10:
                json_message = json.dumps({"harstlag": heart_rate,"DeviceID": 1})
                message = Message(json_message)
                asyncio.create_task(device_client.send_message(message))
                print("Bericht verstuurd")
                time = datetime.now()

        await client.start_notify(heart_rate_data, heart_rate_callback)

        # Keep the script running to continue reading heart rate
        await asyncio.sleep(3000)  # Adjust the sleep duration as needed

async def main():
    device_client = IoTHubDeviceClient.create_from_connection_string(connection_string)
    await device_client.connect()

    await read_heart_rate(device_address, device_client)

if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())

