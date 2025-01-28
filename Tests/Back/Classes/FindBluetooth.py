import asyncio
from bleak import BleakScanner
from flask_socketio import SocketIO, emit
from flask import Flask
from flask_cors import CORS
from threading import Thread
from Repositories.DataRepository import DataRepository
class BluetoothScanner:
    async def scan_knowndevices(self):
        self.scanner = BleakScanner()
        DevicesKnown = {}
        print(DataRepository.get_devices())
        for devices in DataRepository.get_devices():
            print(devices)
            DevicesKnown[devices['name']] = devices['macadres']

        devices = await self.scanner.discover()
        FoundDevices = []
        if devices:
            for device in devices:
                print(device)
                if device.name and "Polar" in device.name:
                    for key, value in DevicesKnown.items():
                        if device.address == value:
                            print(f"Device {key} has been found")
                            FoundDevices.append(key)
        return FoundDevices

    def start_scanning(self, socketio):
        @socketio.on('start')
        def start_scanning():
            print("Start scanning")
            loop = asyncio.new_event_loop()  # Maak een nieuwe eventloop
            asyncio.set_event_loop(loop)    # Stel deze loop in voor de huidige thread
            try:
                devices = loop.run_until_complete(self.scan_knowndevices())
                devices.sort()
                print(devices)
                socketio.emit('B2F_Found_Devices', {"Devices":devices})
            finally:
                loop.close()  # Sluit de eventloop als je klaar bent
    async def scan_devices(self):
        self.scanner = BleakScanner()
        devices = await self.scanner.discover()
        FoundDevices = []
        if devices:
            for device in devices:
                if "Polar" in device.name:
                    FoundDevices.append(device)
        return FoundDevices