import asyncio
from bleak import BleakClient
import subprocess
from flask_socketio import SocketIO, emit
from flask import Flask, jsonify
from flask_cors import CORS
from threading import Thread
from Classes.FindBluetooth import BluetoothScanner
from Classes.ConnectBluetooth import ConnectBluetooth

# BluetoothScanner instance
scanner = BluetoothScanner()
connect = ConnectBluetooth()

# Flask and SocketIO setup
app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Custom endpoint
endpoint = '/api/v1'

# ROUTES
@app.route('/')
def info():
    return jsonify(info=f'Please go to the endpoint {endpoint}')

# SOCKET.IO EVENTS
@socketio.on('connect')
def initial_connection():
    print('A new client connected')
    emit('B2F_connected', {'message': 'Client successfully connected'})

# Start Bluetooth scanning in a separate thread
def bluetooth_task():
    print("Bluetooth task started.")
    loop = asyncio.new_event_loop()  # Create a new event loop for this thread
    asyncio.set_event_loop(loop)  # Set this loop as the current event loop
    try:
        while True:
            loop.run_until_complete(scanner.start_scanning(socketio))
            asyncio.sleep(10)  # Pause to avoid continuous scanning
    except Exception as e:
        print(f"Error in Bluetooth task: {e}")
    finally:
        loop.close()  # Ensure the loop is closed

# Start ConnectBluetooth in a separate thread
def connect_task():
    loop = asyncio.new_event_loop()  # Create a new event loop for ConnectBluetooth
    asyncio.set_event_loop(loop)  # Set this loop as the current event loop
    connect.Read_Devices(socketio)

# START THE APP
if __name__ == '__main__':
    # Start Bluetooth scanning in a thread
    bluetooth_thread = Thread(target=bluetooth_task)
    bluetooth_thread.daemon = True
    bluetooth_thread.start()
    
    # Start ConnectBluetooth in another thread
    
    connect_thread = Thread(target=connect_task)
    connect_thread.daemon = True
    connect_thread.start()
    
    # Start Flask-SocketIO app
    socketio.run(app, debug=False, host='0.0.0.0')




DevicesKnown = {
    1: "A0:9E:1A:91:18:BC",
    2: "A0:9E:1A:91:18:DB",
    3: "A0:9E:1A:91:18:E4",
    4: "A0:9E:1A:91:18:72",
    5: "A0:9E:1A:91:18:91"
}
# Heart rate measurement characteristic UUID
heart_rate_data = "00002a37-0000-1000-8000-00805f9b34fb"

async def heart_rate_monitor():
    client = None
    try:
        async with BleakClient(device_address) as client:
            print("Connected to device")
            
            def heart_rate_callback(sender, data):
                heart_rate = data[1]
                print(f"Heart Rate: {heart_rate}")
                socketio.emit('B2F_heart_rate',{'data': heart_rate})
                # Emit heart rate data to frontend via SocketIO
                socketio.emit('heart_rate', {'heartRate': heart_rate})
            
            await client.start_notify(heart_rate_data, heart_rate_callback)
            print("Listening for notifications... Press Ctrl+C to stop.")
            while True:
                await asyncio.sleep(1)
    except asyncio.CancelledError:
        print("Program interrupted. Cleaning up...")
    finally:
        if client is not None:
            try:
                await client.stop_notify(heart_rate_data)
                print("Stopped notifications.")
            except Exception:
                pass
            if client.is_connected:
                await client.disconnect()
                print("Disconnected from the device.")
            print("Programma wordt afgesloten")