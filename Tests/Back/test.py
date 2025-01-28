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
    
def combined_task():
    bluetooth_task()
    connect_task()

@socketio.on('start')
def start_scanning():
    print('Start scanning')
    scanner.start_scanning(socketio)
# START THE APP
if __name__ == '__main__':
    combined_thread = Thread(target=combined_task)
    combined_thread.daemon = True
    combined_thread.start()
    # Start Flask-SocketIO app
    socketio.run(app, debug=False, host='0.0.0.0')


