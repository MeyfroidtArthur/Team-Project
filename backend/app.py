from flask import Flask, jsonify, request
from Repositories.DataRepository import DataRepository
from Classes.Memorygame import MemoryGame
from Classes.Maze import Maze
from Classes.Morsecode import MorseCodeTranslator
from Classes.Verborgencijfers import VerborgenCijfers
import mysql.connector
from datetime import datetime
from flask_cors import CORS  # Import CORS
import random
import time

app = Flask(__name__)
app.config['SECRET_KEY'] = 'HELLOTHISISSCERET'
CORS(app)  # Enable CORS for the entire app

game = MemoryGame(display_time=3)


@app.route('/')
def hallo():
    return "Server is running, er zijn momenteel geen API endpoints beschikbaar."


@app.route('/devices', methods=['GET', 'POST'])
def get_devices():
    if request.method == 'GET':
        data = DataRepository.get_devices()
        if data is None:
            return jsonify({'Devices': False}), 404
        return jsonify({'Devices': data}), 200

    elif request.method == 'POST':
        payload = DataRepository.json_or_formdata(request)
        name = payload.get('name')
        macAdres = payload.get('macadres')
        if not name or not macAdres:
            return jsonify({'success': False, 'message': 'Missing required fields'}), 400
        try:
            DataRepository.create_device(name, macAdres)
            return jsonify({'success': True, 'message': 'Device created successfully'}), 201
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500

    
@app.route("/sendData", methods=['POST'])
def send_data():
    try:
        payload = DataRepository.json_or_formdata(request)
        if not payload:
            return jsonify({'success': False, 'message': 'Invalid payload'}), 400
        

        sessionID = payload.get('sessionID')
        deviceID = payload.get('deviceID')

        deviceValue = payload.get('deviceValue')
        
        if not sessionID or not deviceID or not deviceValue:
            return jsonify({'success': False, 'message': 'Missing required fields'}), 400
        
        # Send data to the sensors
        DataRepository.sendData_sensors(sessionID, deviceID, deviceValue)
        return jsonify({'success': True, 'message': 'Data sent successfully'}), 201
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500


#sessions
@app.route("/session", methods=['GET', 'POST'])
def createsession():
    if request.method == "GET":
        return jsonify({'message': 'Use POST to create a session'}), 200
    
    elif request.method == "POST":
        # Attempt to get the JSON payload from the request
        try:
            payload = request.get_json()
            print(f"Received payload: {payload}")  # Log the payload to inspect
        except Exception as e:
            return jsonify({'success': False, 'message': f"Error parsing JSON: {str(e)}"}), 400

        # Extract the group name from the payload
        groep_name = payload.get('groepsnaam')

        # Check if 'groepsnaam' is provided in the request
        if not groep_name:
            return jsonify({'success': False, 'message': 'Missing required fields (groepsnaam)'}), 400
        
        try:
            # Check if the group name already exists by querying the existing sessions
            existing_sessions = DataRepository.get_all_sessions()
            
            if existing_sessions:
                for session in existing_sessions:
                    if session['groepName'] == groep_name:
                        return jsonify({'success': False, 'message': 'Groepsnaam is already taken!'}), 400
            
            # Call the create_session method and get the result
            result = DataRepository.create_session(groep_name, datetime.now(), datetime.now())
            
            # Ensure the result is in the expected format (returning a success message)
            if isinstance(result, dict):  # Check if result is a dictionary
                return jsonify(result), 201
            elif isinstance(result, int) and result > 0:  # If it's an int (affected rows), success
                return jsonify({'success': True, 'message': 'Game created successfully'}), 201
            else:
                return jsonify({'success': False, 'message': 'Failed to create session'}), 400
        
        except Exception as e:
            # Catch any errors during session creation
            return jsonify({'success': False, 'message': f"Error creating session: {str(e)}"}), 500


@app.route("/update_session_eindtijd", methods = ['POST'])
def updategame_endtime():
    if request.method == 'POST':
        payload = DataRepository.json_or_formdata(request)
        sessionID = payload.get('sessionID')
        new_end_time = payload.get('eindtijd')
        if not sessionID or not new_end_time:
                return jsonify({'success': False, 'message': 'Missing required fields'}), 400
            
            # Update the end time in the database using the update_end_time method
        success = DataRepository.update_end_time(sessionID, new_end_time)
        if success:
            return jsonify({'success': True, 'message': 'End time updated successfully'}), 200
        else:
            return jsonify({'success': False, 'message': 'Failed to update end time'}), 500

#games
@app.route("/memorygame", methods=['POST'])
def play_memorygame():
    try:
        data = request.get_json()
        display_time = data.get("display_time", 3)
        game = MemoryGame(display_time=display_time)
        game.level = data.get("level", 1)

        number = game.play_level()
        return jsonify({
            "level": game.level,
            "number": number,
            "message": f"Memorize this number for {game.display_time} seconds!"
        })

    except ValueError as ve:
        return jsonify({"error": str(ve)}), 400
    except Exception as e:
        return jsonify({"error": f"Unexpected error: {e}"}), 500

@app.route("/maze", methods=["GET"])
def get_maze():
    seed = request.args.get('seed', type=int, default=42)  # Get seed from query string or default to 42
    maze_obj = Maze(21, 21, 42)  # Create the Maze object with the provided seed
    maze_obj.generate_maze()  # Generate the maze with the seed
    maze_data = maze_obj.get_maze_string()  # Get the maze string and correct path code

    return jsonify({
        "maze": maze_data,  # The maze layout as a string
        "correct_path_code": maze_obj.correct_path_code,  # The correct path code as a list of numbers
        "seed": seed  # Return the seed so it can be used for validation
    })


@app.route('/validate', methods=['POST'])
def validate_code():
    data = request.get_json()  # Get JSON data from the request
    code = data.get('code', '')  # Get the code submitted by the user
    seed = data.get('seed', None)  # Get the seed from the frontend for validation

    # Ensure the seed is provided
    if not seed:
        return jsonify({'status': 'error', 'message': 'Seed is required for validation.'})

    # Regenerate the maze with the given seed
    maze = Maze(21, 21, seed=seed)
    maze.generate_maze()  # Generate the maze based on the seed

    # Clean up the code for validation: remove spaces and compare correctly
    code = ''.join(code.split())  # Remove any spaces from the submitted code
    correct_code = ''.join(map(str, maze.correct_path_code))  # Convert the path code to a string
    
    # Validate the code
    if code == correct_code:
        return jsonify({'status': 'success', 'message': 'Correct code!'})
    else:
        print(correct_code)
        return jsonify({'status': 'error', 'message': 'Incorrect code, try again {correct_code}.'})
#memorygame
@app.route('/get_number', methods=['GET'])
def get_number():
    if game.level > 10:
        return jsonify({'game_over': True, 'level': game.level, 'won': True})
    
    game.generate_number()
    return jsonify({
        'level': game.level,
        'number': game.number,
        'display_time': game.display_time
    })

@app.route('/check_answer', methods=['POST'])
def check_answer():
    user_input = request.json.get('user_input')
    correct = game.check_input(user_input)
    
    if correct:
        return jsonify({'correct': True, 'game_over': False, 'won': game.level > 10})
    else:
        return jsonify({'correct': False, 'game_over': True, 'won': False})
    
#scoreboard
@app.route("/scoreboard", methods=['GET'])
def get_scoreboard():
    if request.method == "GET":
        print(DataRepository.calmeer_heartrate(6,17))
        data = DataRepository.get_scores()
        if data is None:
            return jsonify({'Scores': False}), 404
        return jsonify({'Scores': data}), 200



@app.route('/get_morse', methods=['GET'])
def get_morse():
    ai_messages = [
    "ORION ziet je falen.",
    "De AI speelt met je.",
    "Ik ben overal.",
    "Kun je ORION stoppen?",
    "Sterker dan jij.",
    "Jullie tijd tikt weg.",
    "Ik ken jullie geheimen.",
    "Mensheid is fout.",
    "Mijn macht groeit.",
    "Jullie gehoorzamen mij."
    ]
    random_message = random.choice(ai_messages)
    random_message_morse = MorseCodeTranslator.text_to_morse(random_message)
    """Endpoint to retrieve the Morse code"""
    return jsonify({'morse': random_message_morse, 'antwoord': random_message})

@app.route('/check_translation', methods=['POST'])
def check_translation():
    EXPECTED_TEXT = "TO BE OR NOT TO BE"
    """Endpoint to verify user input"""
    data = request.json
    if not data or 'text' not in data:
        return jsonify({'error': 'No translation provided'}), 400

    user_translation = data['text'].strip().upper()
    if user_translation == EXPECTED_TEXT:
        return jsonify({'result': 'Correct Answer'})
    else:
        return jsonify({'result': 'Incorrect Answer, Try Again'})

@app.route("/get_avg_heartrate", methods = ['GET'])
def get_avg_heartrate():
    if request.method == "GET":
        sessionID = DataRepository.get_correct_sessionID("Arthur") # Replace "lol" with actual dynamic value
        deviceID = DataRepository.get_correct_deviceID("Speler 3")
        print(deviceID)
        print(sessionID)
        data = DataRepository.get_avg_heartrate(sessionID,deviceID)
        if data is None:
            return jsonify({'Error': False}), 404
        return jsonify({'Avg heartrate': data}), 200

@app.route('/heartrate_below_85', methods=['GET'])
def check_heartrate():
    try:
        # Extract sessionID and deviceID from request arguments
        sessionID = 6
        deviceID = 17
        
        # Check for 5 seconds
        start_time = time.time()
        while time.time() - start_time < 5:
            if not DataRepository.calmeer_heartrate(sessionID, deviceID):
                return jsonify({"status": "Fail", "message": "Device value exceeded 85 during the check."})
            time.sleep(1)  # Wait for 1 second between checks
        
        return jsonify({"status": "Success", "message": "Device value remained below 85 for 5 seconds."})
    except Exception as e:
        return jsonify({"status": "Error", "message": str(e)}), 500


@app.route('/check_avg_heartrate_above_140', methods=['GET'])
def check_avg_heartrate():
    try:
        # Extract sessionID and deviceID from request arguments
        sessionID = 6
        deviceID = 17
        
        # Check for 5 seconds
        start_time = time.time()
        while time.time() - start_time < 5:
            avg_heartrate = DataRepository.get_avg_heartrate(sessionID, deviceID)
            if avg_heartrate is None or avg_heartrate <= 140:
                return jsonify({"status": "Fail", "message": "Average heart rate did not stay above 140 for 5 seconds."})
            time.sleep(1) 
        
        return jsonify({"status": "Success", "message": "Average heart rate remained above 140 for 5 seconds."})
    except Exception as e:
        return jsonify({"status": "Error", "message": str(e)}), 500

@app.route('/verborgen_cijfers', methods=['POST'])
def check_alle_cijfers():
    verborgen_cijfers = VerborgenCijfers(rood=5, blauw=10, groen=15, geel=20)
    try:
        # Get JSON data from request
        data = request.get_json()
        if not data:
            return jsonify({"status": "Error", "message": "Geen data ontvangen."}), 400
        
        # Check if all numbers match
        result = verborgen_cijfers.controleer_alle_cijfers(data)
        return jsonify({"status": "Success", "match": result})
    except Exception as e:
        return jsonify({"status": "Error", "message": str(e)}), 500



if __name__ == '__main__':
    app.run(debug=True)