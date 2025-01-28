import asyncio
from bleak import BleakClient, BleakError, BleakScanner
from flask_socketio import SocketIO
from Repositories.DataRepository import DataRepository
import traceback

class ConnectBluetooth:
    def __init__(self, socketio: SocketIO):
        self.socketio = socketio
        self.clients = {}
        self.device_dict = {}
        self.active = False

    async def read_heart_rate(self, client, device, heart_rate_data):
        async def heart_rate_callback(sender, data):
            try:
                heart_rate = data[1]
                if heart_rate != self.device_dict[device]:
                    print(f"Heart Rate for {device}: {heart_rate}")
                    self.socketio.emit('BF2_HeartRate', {'Device': device, 'Heart_rate': heart_rate})
                    self.device_dict[device] = heart_rate
            except Exception as e:
                print(f"Error in callback for {device}: {traceback.format_exc()}")

        try:
            await client.start_notify(heart_rate_data, heart_rate_callback)
        except (BleakError, OSError) as e:
            print(f"Error while reading heart rate for {device}: {e}")
            await self.handle_reconnection(device, client.address)
        finally:
            try:
                await client.stop_notify(heart_rate_data)
            except Exception as e:
                print(f"Error stopping notifications for {device}: {e}")

    async def connect_device(self, device_id, mac_address):
        # Always create a new client instance
        if device_id in self.clients:
            client = self.clients.pop(device_id)
            if client.is_connected:
                await client.disconnect()
                self.socketio.emit('device_disconnected', {'device_id': device_id})

        client = BleakClient(mac_address)
        try:    
            print(f"Connecting to {device_id}...")
            await client.connect()
            print(f"Connected to {device_id}")
            self.clients[device_id] = client
            self.device_dict[device_id] = 0
        except BleakError as e:
            print(f"Failed to connect to {device_id}: {e}")
            await self.handle_reconnection(device_id, mac_address)

    async def handle_reconnection(self, device_id, mac_address, delay=2):
        self.socketio.emit('B2F_device_disconnected', self.connect_devicesDic[device_id])
        backoff = delay
        while self.active:
            try:
                print(f"Scanning for {device_id}...")
                devices = await BleakScanner.discover()
                if any(d.address == mac_address for d in devices):
                    print(f"Device {device_id} found. Attempting to reconnect...")
                    if device_id in self.clients:
                        client = self.clients.pop(device_id)
                        if client.is_connected:
                            await client.disconnect()
                    # Create a new client instance
                    client = BleakClient(mac_address)
                    await client.connect()
                    self.clients[device_id] = client
                    print(f"Reconnected to {device_id}")
                    self.socketio.emit('B2F_device_reconnected')
                    return
                else:
                    print(f"Device {device_id} not found. Retrying...")
            except BleakError as e:
                print(f"Reconnection failed for {device_id}: {e}")
            backoff = min(backoff * 2, 30)  # Exponential backoff up to 30 seconds
            await asyncio.sleep(backoff)

    async def connect_devices(self, devices):
        self.connect_devicesDic = {}
        devices_info = {d['deviceID']: (d['macadres'], d['name']) for d in DataRepository.get_devices()}
        for device_id, device_info in devices_info.items():
            self.connect_devicesDic[device_id] = device_info[1]
        print(self.connect_devicesDic)
        devices_to_connect = {d: devices_info[d] for d in devices['ConnectDevices']}
        heart_rate_data = "00002a37-0000-1000-8000-00805f9b34fb"

        self.active = True
        for device_id, (mac_address, _) in devices_to_connect.items():
            for attempt in range(3):  # Retry up to 3 times
                try:
                    async with asyncio.timeout(30):  # Increase timeout to 30 seconds
                        await self.connect_device(device_id, mac_address)
                        break  # Exit retry loop if successful
                except asyncio.TimeoutError:
                    print(f"Timeout while connecting to {mac_address}, retrying ({attempt + 1}/3)...")
                except Exception as e:
                    print(f"Failed to connect to {mac_address}: {e}")
                    break  # Exit retry loop on other exceptions

        self.socketio.emit('BF2_Devices_Connected')

        while self.active:
            for device_id, client in list(self.clients.items()):
                if client.is_connected:
                    await self.read_heart_rate(client, device_id, heart_rate_data)
                else:
                    await self.handle_reconnection(device_id, client.address)

        for client in self.clients.values():
            await client.disconnect()
        print("Disconnected from all devices.")

    def run_connect_task(self, devices):
        try:
            asyncio.run(self.connect_devices(devices))
        except RuntimeError as e:
            if "Event loop is closed" in str(e):
                print("Event loop is closed. Reinitializing...")
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(self.connect_devices(devices))

    async def read_devices(self):
        @self.socketio.on('BF2_Playing_Devices')
        def handle_playing_devices(devices):
            print("Devices to connect:", devices)
            self.run_connect_task(devices)

        @self.socketio.on('BF2_Connect_Stop')
        def handle_stop():
            self.active = False
