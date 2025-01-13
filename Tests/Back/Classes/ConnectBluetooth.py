import asyncio
from bleak import BleakClient, BleakError
from flask_socketio import SocketIO

class ConnectBluetooth:
    async def read_heart_rate(self, client, device, heart_rate_data):
        async def heart_rate_callback(sender, data):
            heart_rate = data[1]
            print(f"Heart Rate for device {device}: {heart_rate}")
            print(device)
            self.socketio.emit('BF2_HeartRate', {'Device': device, 'Heart_rate': heart_rate})
        # Ensure the client is connected
        if not client.is_connected:
            print(f"Connecting to {device}...")
            await client.connect()
        # Start the heart rate notification
        await client.start_notify(heart_rate_data, heart_rate_callback)
        # Limiting the duration of the reading (e.g., 5 seconds)
        await asyncio.sleep(1)
        await client.stop_notify(heart_rate_data)

    async def connecting(self, client, device):
        print(f"Connecting to {device}...")
        await client.connect()

    async def Connect(self, devices):
        try:
            DevicesKnown = {
                1: "A0:9E:1A:91:18:BC",
                2: "A0:9E:1A:91:18:DB",
                3: "A0:9E:1A:91:18:E4",
                4: "A0:9E:1A:91:18:72",
                5: "A0:9E:1A:91:18:91"
            }

            DevicesPlayers = {}
            for device in devices['players']:
                print(int(device))
                DevicesPlayers[device] = DevicesKnown[int(device)]
            print(DevicesPlayers)

            heart_rate_data = "00002a37-0000-1000-8000-00805f9b34fb"
            self.clients = {} 

            for device_name, device_address in DevicesPlayers.items():
                print(device_name)
                self.clients[device_name] = BleakClient(device_address)

            for device_name, client in self.clients.items():
                await self.connecting(client, f"device{device_name}")   
            
            self.Active = True
            while self.Active == True:
                for device_name, client in self.clients.items():
                    await self.read_heart_rate(client, device_name, heart_rate_data)
            for device_name, client in self.clients.items():
                await client.disconnect()
            print("Disconnected from the devices.")
        except BleakError as e:
            print(f"Error occurred:")

    def ConnectDevice(self, address):
        print(f"Connecting to Bluetooth device: {address}")
        
    def Read_Devices(self, socketio):
        self.socketio = socketio
        @socketio.on('BF2_Playing_Devices')
        def handle_playing_devices(devices):
            print(devices)
            socketio.start_background_task(self.run_connect_task, devices)

        @socketio.on('BF2_Stop')
        def handle_stop():
            print("Stop the connection")
            self.Active = False
            

    # Use async function for disconnecting
    def run_connect_task(self, devices):
        # Ensure that an asyncio event loop is available for this task
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(self.Connect(devices))
