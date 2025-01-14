from Classes.FindBluetooth import BluetoothScanner
import asyncio
from Repositories.DataRepository import DataRepository

scanner = BluetoothScanner()
foundevices = {}
keuze = 0
async def scanning():
    print("\nStart scanning\n")
    devices = await scanner.scan_devices() 
    return devices

def get_knowndevices():
    knownmacadres = {}
    data = DataRepository.get_devices()
    for device in data:
        knownmacadres[device['name']] = device['macadres']
    return knownmacadres

while keuze != 99:
    print("1. Toon bestaande devices:")
    print("2. Voeg nieuwe device toe:")
    print("3. Verwijder device:")
    print("99. Stoppen:")
    keuze = int(input("Maak een keuze: "))
    match keuze:
        case 1:
            print("\nBestaande devices:")
            print(DataRepository.get_devices())
            data = get_knowndevices()
            if data == {}:
                print("\nGeen devices gevonden\n")
            else:
                for key, value in data.items():
                    print(f"{key} ({value})")
                print("")
        case 2:
            deviceid = 0
            while deviceid != -1:
                knownmacadres = get_knowndevices()
                newdevices = asyncio.run(scanning())
                if newdevices == []:
                    print("Geen nieuwe devices gevonden")
                else:
                    filtered_devices = [device for device in newdevices if device.address not in knownmacadres.values()]
                    if filtered_devices != []:
                        print("Nieuwe devices gevonden:")
                        foundid = 0
                        for device in filtered_devices:
                            foundid += 1
                            print(f"{foundid}: {device.name} ({device.address})")
                            foundevices[foundid] = device.address

                        deviceid = int(input("Geef het nummer van de device die je wil toevoegen(enter -1 to stop and 0 to reload): "))
                        if deviceid == 0:
                            pass
                        else:
                            if deviceid in foundevices:
                                if foundevices[deviceid] in knownmacadres.values():
                                    print("Deze device is al toegevoegd")
                                else:
                                    name = input("Geef de naam van de device: ")
                                    newdevices = asyncio.run(DataRepository.create_device(name, foundevices[deviceid]))                  
                                    print(f"Device {device.name} ({device.address}) is toegevoegd\n")
                    else:
                        print("Geen nieuwe devices gevonden\n")

    