from flask import Flask, jsonify, request
from Repositories.DataRepository import DataRepository
from flask_cors import CORS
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
import threading
from Classes.ScoreCalculation import ScoreCalculation

app = Flask(__name__)
app.config['SECRET_KEY'] = 'HELLOTHISISSCERET'
CORS(app)  # Enable CORS for the entire app
endpoint = '/api/v1'
socketio = SocketIO(app, cors_allowed_origins="*")
scanner = BluetoothScanner(socketio)
connect = ConnectBluetooth(socketio)
maze_seed = random.randint(1, 999)

@app.route('/')
def info():
    return jsonify(info=f'Please go to the endpoint {endpoint}')

@app.route(f'{endpoint}/devices', methods=['GET', 'POST'])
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
        try:
            payload = DataRepository.json_or_formdata(request)
            fase = payload.get('fase')
            if fase == 'start':
                sessionID = id
                new_start_time = datetime.now()
                data = DataRepository.update_session(sessionID, new_start_time)
            if fase == 'einde':
                sessionID = id
                new_end_time = datetime.now()
                data = DataRepository.update_end_time(sessionID, new_end_time)
                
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
        print(payload)
        groepsnaam = payload.get('groepsnaam')
        moeilijkheidsgraad = payload.get('moeilijkheidsgraad')
        try:
            data = DataRepository.create_session(groepsnaam, moeilijkheidsgraad)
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
    return jsonify({'morse': random_message_morse, 'antwoord': random_message})

@app.route(f"{endpoint}/maze", methods=["GET"])
def get_maze():
    maze_seed = random.randint(1, 999)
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
    seed = data.get('seed')

    if seed is None:
        return jsonify({'status': 'error', 'message': 'Seed is required for validation.'})

    maze_obj = Maze(21, 21, seed)
    maze_obj.generate_maze()

    submitted_code = ''.join(str(c) for c in code if str(c).isdigit())
    correct_code = ''.join(str(n) for n in maze_obj.correct_path_code)
    print(correct_code)

    is_valid = submitted_code == correct_code

    return jsonify({
        'status': 'success' if is_valid else 'error',
        'message': 'Correct code!' if is_valid else 'Incorrect code. Please try again.'
    })

@app.route(f"{endpoint}/get_number/<level>", methods=['GET'])
def get_number(level):
    game = MemoryGame(level)
    numbers = game.generate_number()
    return jsonify({
        'number': numbers
    })
@app.route(f"{endpoint}/calculate_score_send", methods=["POST"])
def calculate_score_send():
    try:
        # Parse de JSON-payload van de request
        data = request.get_json()
        starttijd = data.get("starttijd")
        eindtijd = data.get("eindtijd")
        sessionID = data.get("sessionID")
        gameID = data.get("gameID")
        maxpunten = data.get("maxpunten")
        starttijd_dt = datetime.fromisoformat(starttijd.replace('Z', '+00:00'))
        eindtijd_dt = datetime.fromisoformat(eindtijd.replace('Z', '+00:00'))

        starttijd_python = starttijd_dt.strftime('%Y-%m-%d %H:%M:%S')
        eindtijd_python = eindtijd_dt.strftime('%Y-%m-%d %H:%M:%S')

        score = ScoreCalculation.calculateScoreHeartrate(starttijd_python, eindtijd_python, maxpunten)
        # Bereken de score en voer deze in de database in
        
        if request.method == "POST":
            id = DataRepository.insert_scores(sessionID, gameID, score)
            return jsonify({
                "gamePerSessionID": id,
                "score": score
            }), 200
    except Exception as ex:
        print(f"Fout bij het verwerken van het verzoek: {ex}")
        return jsonify({
            "status": "error",
            "message": "Er is een interne fout opgetreden."
        }), 500


@app.route(f"{endpoint}/calculate_score", methods=["POST"])
def calculate_score():
    try:
        # Parse de JSON-payload van de request
        data = request.get_json()
        starttijd = data.get("starttijd")
        eindtijd = data.get("eindtijd")
        maxpunten = data.get("maxpunten")
        starttijd_dt = datetime.fromisoformat(starttijd.replace('Z', '+00:00'))
        eindtijd_dt = datetime.fromisoformat(eindtijd.replace('Z', '+00:00'))

        starttijd_python = starttijd_dt.strftime('%Y-%m-%d %H:%M:%S')
        eindtijd_python = eindtijd_dt.strftime('%Y-%m-%d %H:%M:%S')

        score = ScoreCalculation.calculateScoreHeartrate(starttijd_python, eindtijd_python, maxpunten)
        # Bereken de score en voer deze in de database in
        
        if request.method == "POST":
            return jsonify({
                "score": score
            }), 200
        if request.method == "GET":
            return jsonify({
                "score": score
            }), 200

    except Exception as ex:
        print(f"Fout bij het verwerken van het verzoek: {ex}")
        return jsonify({
            "status": "error",
            "message": "Er is een interne fout opgetreden."
        }), 500

@app.route(f"{endpoint}/gamescore", methods=["POST", "PUT"])
def post_score():
    data = request.get_json()
    sessionID = data.get("sessionID")
    gameID = data.get("gameID")
    score = data.get("score")
    try:
        if request.method == "POST":
            id = DataRepository.insert_scores(sessionID, gameID, score)
        if request.method == "PUT":
            id = DataRepository.update_scores(sessionID, gameID, score)
        return jsonify({
            "gamePerSessionID": id
        }), 200
    except Exception as ex:
        print(f"Fout bij het verwerken van het verzoek: {ex}")
        return jsonify({
            "status": "error",
            "message": "Er is een interne fout opgetreden."
        }), 500

@app.route(f"{endpoint}/scoreboard/<moeilijkheid>/<id>", methods=["GET"])
def get_scoreboard(moeilijkheid,id):
    def convert_seconds_to_min_sec(seconds):
        minutes = seconds // 60
        remaining_seconds = seconds % 60
        return f"{minutes}:{remaining_seconds:02}"

    # Assuming data is a list of dictionaries or objects
    data = DataRepository.get_scores(moeilijkheid,id)
    for item in data:
        item['sessionDurationInSeconds'] = convert_seconds_to_min_sec(item['sessionDurationInSeconds'])
    if data is not None:
        return jsonify(data), 200
    else:
        return jsonify({'Scoreboard': False}), 404

@app.route(f"{endpoint}/reset_scoreboard", methods=["DELETE"])
def delete_scoreboard():
        if request.method == 'DELETE':
            try:
                DataRepository.turn_off_Save_mode()
                DataRepository.delete_sessiongames()
                DataRepository.delete_sessiondevices()
                DataRepository.delete_sessions()
                DataRepository.turn_on_Save_mode()
                return jsonify({'success': True}), 200
            except Exception as e:
                return jsonify({'success': False, 'message': str(e)}), 500

@app.route(f"{endpoint}/old_tips/<id>", methods=["GET"])
def old_tips(id):
    if request.method == 'GET':
        data = DataRepository.get_old_tips(id, 11)
        if data is not None:
            return jsonify(data), 200
        else:
            return jsonify({'Tips': False}), 404
        
@app.route(f"{endpoint}/old_tips/<id>/<amount>", methods=["DELETE"])
def old_tips_Delete(id,amount):
    if request.method == 'DELETE':
        try:
            print(amount)
            DataRepository.delete_old_tips(id, 11,amount)
            return jsonify({'success': True}), 200
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500

@app.route(f"{endpoint}/replay/<id>", methods=["PUT"])      
def replay(id):  
    if request.method == 'PUT':
        try:
            data = request.get_json()
            score = data.get('score')
            tips = data.get('tips')

            for key, value in score.items():
                DataRepository.update_scores(id, key, value)

            for tip in range(tips):
                DataRepository.update_scores(id,11,-100)
            
            return jsonify({'success': True}), 200
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500
@socketio.on('B2F_Scanning_start')
def start_scanning_event():
    print("Start scanning via SocketIO")
    
    # Create a new event loop for the thread if necessary
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)  # Set it as the current event loop

    # Await the scanning task properly
    loop.run_until_complete(scanner.start_scanning())  # Ensure it runs and awaits properly

async def bluetooth_task():
    print("Bluetooth task started.")
    scanner.setup_socketio_handlers()

def connect_task():
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)  # Set it as the current event loop
    loop.run_until_complete(connect.read_devices())
  # Pass coroutine, don't call directly



if __name__ == '__main__':
    thread = threading.Thread(target=connect_task)
    thread.start()
    socketio.run(app, debug=False, host='0.0.0.0')