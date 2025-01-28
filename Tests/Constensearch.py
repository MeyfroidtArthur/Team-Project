from Back.Classes.FindBluetooth import BluetoothScanner
import asyncio
from bleak import BleakClient
import subprocess
from flask_socketio import SocketIO, emit
from flask import Flask, jsonify
from flask_cors import CORS
from threading import Thread

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", transports=["websocket"])

scanner = BluetoothScanner()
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

if __name__ == '__main__':
    combined_thread = Thread(target=bluetooth_task)
    combined_thread.daemon = True
    combined_thread.start()
    # Start Flask-SocketIO app
    socketio.run(app, debug=False, host='0.0.0.0')