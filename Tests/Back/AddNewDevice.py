from Classes.FindBluetooth import BluetoothScanner
import asyncio
from Repositories.DataRepository import DataRepository
# BluetoothScanner instance
scanner = BluetoothScanner()

async def main():
    print("Start scanning")
    devices = await scanner.scan_devices()  # Correcte aanroep met ()
    return devices

data = DataRepository.get_devices()
knownmacadres = []
for device in data:
    knownmacadres.append(device['macadres'])

# Run de main coroutine in de event loop
newdevices = asyncio.run(main())
foundevices = ""
foundid = 0
print("Welke device wil je toevoegen:")
for device in newdevices:
    foundid += 1
    print(f"{foundid}: {device.name} ({device.address})")
    foundevices[foundid] = device.address

    