import asyncio
import bluetooth
import time

class ConnectBluetooth:
    def __init__(self):
        self.clients = {}  # Store active Bluetooth socket connections

    def Connect(self, devices):
        # Assuming devices is a list of device addresses to connect to
        DevicesKnown = {
            1: "A0:9E:1A:91:18:BC",
            2: "A0:9E:1A:91:18:DB",
            3: "A0:9E:1A:91:18:E4",
            4: "A0:9E:1A:91:18:72",
            5: "A0:9E:1A:91:18:91"
        }
        print(devices)
        for device in devices['players']:
            for key, value in DevicesKnown.items():
                if int(device) == key:
                    print(f"Connecting to known device: {device}")
                    self.ConnectDevice(value)

    def ConnectDevice(self, address):
        print(f"Connecting to Bluetooth device: {address}")
        
    def Read_Devices(self, socketio):
        @socketio.on('BF2_Playing_Devices')
        def handle_playing_devices(devices):
            self.Connect(devices)  # Directly call the Connect method
