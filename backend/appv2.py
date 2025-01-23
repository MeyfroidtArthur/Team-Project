from flask import Flask, jsonify, request
from Repositories.DataRepository import DataRepository
from flask_cors import CORS  # Import CORS
from flask_socketio import SocketIO, emit
from datetime import datetime
import asyncio
from threading import Thread
from Classes.FindBluetooth import BluetoothScanner
from Classes.ConnectBluetooth import ConnectBluetooth
from Classes.Maze import Maze
from Classes.Memorygame import MemoryGame
import random
from Classes.Morsecode import MorseCodeTranslator

scanner = BluetoothScanner()
connect = ConnectBluetooth()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'HELLOTHISISSCERET'
CORS(app)  # Enable CORS for the entire app
endpoint = '/api/v1'
socketio = SocketIO(app, cors_allowed_origins="*")
game = MemoryGame(display_time=3)
maze_seed = random.randint(1,999)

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

#games begin
#maze begin
@app.route(f"{endpoint}/maze", methods=["GET"])
def get_maze():
    # Generate a new random seed for each request
    maze_seed = random.randint(1, 999)
    
    # Create and generate the maze with the provided seed
    maze_obj = Maze(21, 21, maze_seed)
    maze_obj.generate_maze()
    
    maze_data = maze_obj.get_maze_string()
    
    return jsonify({
        "maze": maze_data,
        "correct_path_code": maze_obj.correct_path_code,
        "seed": maze_seed
    })

@app.route(f"{endpoint}/validate", methods=['POST'])
def validate_code():
    data = request.get_json()
    code = data.get('code', '')
    seed = data.get('seed')  # Retrieve the seed from the POST request

    # Ensure the seed is provided
    if seed is None:
        return jsonify({'status': 'error', 'message': 'Seed is required for validation.'})

    # Create the maze using the provided seed
    maze_obj = Maze(21, 21, seed)
    maze_obj.generate_maze()

    # Clean up the submitted code and generate correct code
    submitted_code = ''.join(str(c) for c in code if str(c).isdigit())
    correct_code = ''.join(str(n) for n in maze_obj.correct_path_code)
    print(correct_code)
    # Validate the code
    is_valid = submitted_code == correct_code
    
    return jsonify({
        'status': 'success' if is_valid else 'error',
        'message': 'Correct code!' if is_valid else f'Incorrect code. Please try again.'
    })
#maze end

#memorygame begin    
@app.route(f"{endpoint}/get_number", methods=['GET'])
def get_number():
    if game.level > 10:
        return jsonify({'game_over': True, 'level': game.level, 'won': True})
    
    game.generate_number()
    return jsonify({
        'level': game.level,
        'number': game.number,
        'display_time': game.display_time
    })

@app.route(f"{endpoint}/check_answer", methods=['POST'])
def check_answer():
    user_input = request.json.get('user_input')
    correct = game.check_input(user_input)
    
    if correct:
        return jsonify({'correct': True, 'game_over': False, 'won': game.level > 10})
    else:
        return jsonify({'correct': False, 'game_over': True, 'won': False})
#memory game end
#games end


#scoreboard
@app.route(f"{endpoint}/scoreboard", methods=['GET'])
def get_scoreboard():
    if request.method == "GET":
        data = DataRepository.get_scores()
        if data is None:
            return jsonify({'Scores': False}), 404
        return jsonify({'Scores': data}), 200
    



if __name__ == '__main__':
    combined_thread = Thread(target=combined_task)
    combined_thread.daemon = True
    combined_thread.start()
    socketio.run(app, debug=False, host='0.0.0.0')