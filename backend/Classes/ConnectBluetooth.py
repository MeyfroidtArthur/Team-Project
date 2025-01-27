import asyncio, threading
from bleak import BleakClient, BleakError, BleakScanner
from flask_socketio import SocketIO
from Repositories.DataRepository import DataRepository

class ConnectBluetooth:
    def __init__(self, socketio: SocketIO):
        self.socketio = socketio  # Store the reference to SocketIO

    async def read_heart_rate(self, client, device, heart_rate_data):
        async def heart_rate_callback(sender, data):
            heart_rate = data[1]
            if heart_rate != self.device_dict[device]:
                print(f"Heart Rate for {device}: {heart_rate}")
                self.socketio.emit('BF2_HeartRate', {'Device': device, 'Heart_rate': heart_rate})
                self.device_dict[device] = heart_rate
        try:
            if not client.is_connected: await self.connect_device(client, device)
            await client.start_notify(heart_rate_data, heart_rate_callback)
            await asyncio.sleep(0.5)
            await client.stop_notify(heart_rate_data)
        except (EOFError, BleakError) as e:
            print(f"Error occurred on {device}: {e}")
            await self.handle_reconnection(client, device)

    async def connect_device(self, client, device):
        try:
            if not client.is_connected: await client.connect()
            print(f"Successfully connected to {device}")
        except (BleakError, TimeoutError) as e:
            print(f"Failed to connect to {device}: {e}")
            await self.handle_reconnection(client, device)

    async def handle_reconnection(self, client, device, retries=5, delay=2):
        for attempt in range(retries):
            try:
                print(f"Attempt {attempt + 1} to reconnect to {device}...")
                devices = await BleakScanner.discover()
                if any(d.address == client.address for d in devices): await self.connect_device(client, device)
                return
            except BleakError as e:
                print(f"Reconnection attempt {attempt + 1} failed: {e}")
            await asyncio.sleep(delay)
        print(f"Failed to reconnect to {device} after {retries} attempts.")

    async def Connect(self, devices):
        try:
            DevicesKnown = {device['deviceID']: (device['macadres'], device['name']) for device in DataRepository.get_devices()}
            DevicesPlayers = {device: DevicesKnown[device] for device in devices['ConnectDevices']}
            heart_rate_data = "00002a37-0000-1000-8000-00805f9b34fb"
            self.clients = {key: BleakClient(value[0]) for key, value in DevicesPlayers.items()}
            self.device_dict = {}
            for device_id, client in self.clients.items(): 
                await self.connect_device(client, f"device{device_id}")
                self.device_dict[device_id] = 0
            self.socketio.emit('BF2_Devices_Connected')
            self.Active = True
            while self.Active:
                for device_name, client in self.clients.items():
                    try: await self.read_heart_rate(client, device_name, heart_rate_data)
                    except BleakError as e: print(f"Error occurred at {device_name}: {e}")
            for device_name, client in self.clients.items(): await client.disconnect()
            print("Disconnected from the devices.")
        except BleakError as e: print(f"Error occurred: {e}")

    def run_connect_task(self, devices):
        try: asyncio.run(self.Connect(devices))
        except Exception as e: print(f"Error in Bluetooth task: {e}")

    async def Read_Devices(self):
        @self.socketio.on('BF2_Playing_Devices') 
        def handle_playing_devices(devices): 
            print("Devices to connect: ")
            print(devices)
            self.socketio.start_background_task(self.run_connect_task, devices)

        @self.socketio.on('BF2_Connect_Stop') 
        def handle_stop(): self.Active = False