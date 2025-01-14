import asyncio
from bleak import BleakClient, BleakError, BleakScanner
from flask_socketio import SocketIO
from Repositories.DataRepository import DataRepository

class ConnectBluetooth:

    async def read_heart_rate(self,client, device, heart_rate_data):
        async def heart_rate_callback(sender, data):
            heart_rate = data[1]
            print(f"Heart Rate for {device}: {heart_rate}")
            self.socketio.emit('BF2_HeartRate', {'Device': device, 'Heart_rate': heart_rate})

        try:
            # Ensure the client is connected
            if not client.is_connected:
                print(f"Connecting to {device}...")
                await self.connect_device(client, device)

            # Start the heart rate notification
            await client.start_notify(heart_rate_data, heart_rate_callback)

            
            await asyncio.sleep(0.5)  
            await client.stop_notify(heart_rate_data)

        except (EOFError, BleakError) as e:
            print(f"Error occurred on {device}: {e}")
            await self.handle_reconnection(client, device)

    async def connect_device(self, client, device):
        try:
            if not client.is_connected:
                await client.connect()
                print(f"Successfully connected to {device}")
        except (BleakError, TimeoutError) as e:
            print(f"Failed to connect to {device}: {e}")
            await self.handle_reconnection(client, device)

    async def handle_reconnection(self, client, device, delay=2):
        """Attempts to reconnect with retries."""
        attempt = 0
        self.socketio.emit('BF2_Disconnected', {'Device': device})
        while not client.is_connected:
            try:
                print(f"Attempt {attempt + 1} to reconnect to {device}...")
                
                # Scan for devices before attempting connection
                devices = await BleakScanner.discover()
                device_found = any(d.address == client.address for d in devices)
                if device_found:
                    await self.connect_device(client, device)
                    return  # Successfully reconnected, exit the loop
            except (BleakError, TimeoutError) as e:
                pass


    async def connecting(self, client, device):
        try:
            print(f"Connecting to {device}...")
            await client.connect()
        except (BleakError, TimeoutError) as e:
            self.socketio.emit('BF2_Disconnected', {'Device': device})
            while not client.is_connected:
                try:
                    # Scan for devices before attempting connection
                    print(f"Attempt to reconnect to {device}...")
                    devices = await BleakScanner.discover()
                    device_found = any(d.address == client.address for d in devices)
                    if device_found:
                        await self.connect_device(client, device)
                        return  # Successfully reconnected, exit the loop
                except (BleakError, TimeoutError) as e:
                    pass

    async def Connect(self, devices):
        try:
            DevicesKnown = {}
            for device in DataRepository.get_devices():
                DevicesKnown[device['name']] = device['macadres']

            DevicesPlayers = {}
            for device in devices['players']:
                print(device)
                DevicesPlayers[device] = DevicesKnown[device]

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
                    try:
                        await self.read_heart_rate(client, device_name, heart_rate_data)
                    except BleakError as e:
                        print(f"Error occurred at {device_name}: {e}")
            for device_name, client in self.clients.items():
                await client.disconnect()
            print("Disconnected from the devices.")
        except BleakError as e:
            print(f"Error occurred: {e}")
        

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