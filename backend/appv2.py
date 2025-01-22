from flask import Flask, jsonify, request
from Repositories.DataRepository import DataRepository
from flask_cors import CORS  # Import CORS
from flask_socketio import SocketIO, emit
from datetime import datetime
import asyncio
from threading import Thread
from Classes.FindBluetooth import BluetoothScanner
from Classes.ConnectBluetooth import ConnectBluetooth
import random
from Classes.Morsecode import MorseCodeTranslator

scanner = BluetoothScanner()
connect = ConnectBluetooth()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'HELLOTHISISSCERET'
CORS(app)  # Enable CORS for the entire app
endpoint = '/api/v1'
socketio = SocketIO(app, cors_allowed_origins="*")

@app.route('/')
def info():
    return jsonify(info=f'Please go to the endpoint {endpoint}')

@app.route(f'{endpoint}/devices', methods=['GET','POST'])
def get_devices():
    if request.method == 'GET':
        data = DataRepository.get_devices()
        if data is not None:
            return jsonify({'Devices': data}), 200
        else:
            return jsonify({'Devices': False}), 404
    if request.method == 'POST':
        payload = DataRepository.json_or_formdata(request)
        sessionID = payload.get('sessionID')
        deviceID = payload.get('deviceID')
        print(deviceID)
        try:
            data = DataRepository.create_session_device(sessionID, deviceID, 0)
            if data is not None:
                return jsonify({'DeviceId': data}), 201
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500
        
@app.route(f"{endpoint}/session/<id>", methods=['GET', 'PUT'])
def get_session_by_id(id):
    if request.method == 'GET':
        data = DataRepository.get_session_by_ID(id)
        if data is not None:
            return jsonify(data), 200
        else:
            return jsonify({'Session': False}), 404
    if request.method == "PUT":
        payload = DataRepository.json_or_formdata(request)
        sessionID = id
        moeilijkheid = payload.get('moeilijkheid')
        new_start_time = datetime.now()
        try:
            data = DataRepository.update_session(sessionID, moeilijkheid, new_start_time)
            if data is not None:
                return jsonify({'SessionId': data}), 201
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500

@app.route(f"{endpoint}/devicesgame/<id>", methods=['GET'])
def get_device_session(id):
    data = DataRepository.get_device_sessions(id)
    if data is not None:
        return jsonify({'Devices': data}), 200
    else:
        return jsonify({'Devices': False}), 404


@app.route(f"{endpoint}/session", methods=['GET', 'POST'])
def createsession():
    if request.method == "POST":
        payload = DataRepository.json_or_formdata(request)
        groepsnaam = payload.get('groepsnaam')
        try:
            data = DataRepository.create_session(groepsnaam)
            if data is not None:
                return jsonify({'SessionId': data}), 201
           
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500
    if request.method == "GET":
        data = DataRepository.get_all_sessions()
        if data is None:
            return jsonify({'Sessions': False}), 404
        return jsonify({'Sessions': data}), 200
    
@app.route(f"{endpoint}/morse", methods=['GET'])
def get_morse():
    ai_messages = [
    "ORION ziet je falen",
    "De AI speelt met je",
    "Ik ben overal",
    "Kun je ORION stoppen",
    "Sterker dan jij",
    "Jullie tijd tikt weg",
    "Ik ken jullie geheimen",
    "Mensheid is fout",
    "Mijn macht groeit",
    "Jullie gehoorzamen mij"
    ]
    random_message = random.choice(ai_messages)
    random_message_morse = MorseCodeTranslator.text_to_morse(random_message)
    """Endpoint to retrieve the Morse code"""
    return jsonify({'morse': random_message_morse, 'antwoord': random_message})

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
          
if __name__ == '__main__':
    combined_thread = Thread(target=combined_task)
    combined_thread.daemon = True
    combined_thread.start()
    socketio.run(app, debug=False, host='0.0.0.0')