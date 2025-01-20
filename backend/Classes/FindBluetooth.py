import asyncio
from bleak import BleakScanner
from flask_socketio import SocketIO, emit
from flask import Flask
from flask_cors import CORS
from threading import Thread
import json
import time

from Repositories.DataRepository import DataRepository

class BluetoothScanner:
    async def scan_knowndevices(self):
        self.scanner = BleakScanner()
        DevicesKnown = {}
        for devices in DataRepository.get_devices():
            DevicesKnown[devices['deviceID']] = devices['macadres'], devices['name']
        
        devices = await self.scanner.discover()
        FoundDevices = []
        
        if devices:
            for device in devices:
                # Controleer eerst of de naam bestaat voordat je zoekt naar "Polar"
                if device.name and "Polar" in device.name:
                    for key, value in DevicesKnown.items():
                        if device.address == value[0]:
                            json_data = json.dumps({'deviceID': key, 'name': value[1]})
                            FoundDevices.append(json_data)
        
        return FoundDevices

    def start_scanning(self, socketio):
        @socketio.on('B2F_Scanning_start')
        def start_scanning():
            print("Start scanning")
            loop = asyncio.new_event_loop()  # Maak een nieuwe eventloop
            asyncio.set_event_loop(loop)    # Stel deze loop in voor de huidige thread
            self.search = True
            try:
                olddevices = []
                while self.search:
                    newdevices = loop.run_until_complete(self.scan_knowndevices())
                    newdevices.sort()
                    if olddevices != newdevices:
                        print(newdevices)
                        socketio.emit('B2F_Found_Devices', newdevices)
                        olddevices = newdevices
            finally:
                loop.close()  # Sluit de eventloop als je klaar bent

        @socketio.on('B2F_Scanning_Stop')
        def stop_scanning():
            print("Stop scanning")
            self.search = False

    async def scan_devices(self):
        self.scanner = BleakScanner()
        devices = await self.scanner.discover()
        FoundDevices = []

        if devices:
            for device in devices:
                # Controleer eerst of de naam bestaat voordat je zoekt naar "Polar"
                if device.name and "Polar" in device.name:
                    FoundDevices.append(device)

        return FoundDevices


