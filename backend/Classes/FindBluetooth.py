import asyncio
from bleak import BleakScanner
import json
from flask_socketio import SocketIO
from Repositories.DataRepository import DataRepository

class BluetoothScanner:
    def __init__(self, socketio: SocketIO):
        self.scanner = BleakScanner()
        self.search = False
        self.socketio = socketio  # Store the reference to SocketIO

        # Listen to the 'B2F_Scanning_Stop' event to stop scanning
        self.socketio.on_event('B2F_Scanning_Stop', self.stop_scanning)

    async def scan_knowndevices(self):
        """Scans for known devices and returns a list of found devices."""
        DevicesKnown = {
            devices['deviceID']: (devices['macadres'], devices['name'], devices['img'])
            for devices in DataRepository.get_devices()
        }

        devices = await self.scanner.discover()
        FoundDevices = []

        if devices:
            for device in devices:
                if device.name and "Polar" in device.name:
                    for key, value in DevicesKnown.items():
                        if device.address == value[0]:
                            json_data = {
                                'deviceID': key,
                                'name': value[1],
                                'img': value[2],
                            }
                            FoundDevices.append(json_data)

        return FoundDevices

    async def start_scanning(self):
        """Starts scanning for devices and emits found devices to the client."""
        self.search = True
        olddevices = []

        try:
            while self.search:
                # Ensure that the result of scan_knowndevices is valid before proceeding
                newdevices = await self.scan_knowndevices()
                if newdevices is None:
                    print("No devices found or scanning error.")
                    continue  # Skip iteration if no devices are found
                else:
                    newdevices.sort(key=lambda x: x['deviceID'])

                    if olddevices != newdevices:
                        olddevices = newdevices
                        # Emit the found devices to the client
                        self.socketio.emit('B2F_Found_Devices', newdevices)

                await asyncio.sleep(5)  # Wait before scanning again
        except Exception as e:
            print(f"Error during scanning: {e}")
        finally:
            print("Scanning stopped")

    def stop_scanning(self):
        """Stops the scanning process."""
        self.search = False