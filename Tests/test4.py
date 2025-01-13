import bluetooth

def list_nearby_devices():
    try:
        # Scan for nearby devices (duration is the scanning time in seconds)
        nearby_devices = bluetooth.discover_devices(duration=8)

        if not nearby_devices:
            print("No devices found.")
        else:
            print("Nearby Bluetooth devices:")
            for addr in nearby_devices:
                print(f"Device Address: {addr}")

    except bluetooth.BluetoothError as e:
        print(f"Bluetooth error: {e}")

# Call the function to display nearby devices
list_nearby_devices()

