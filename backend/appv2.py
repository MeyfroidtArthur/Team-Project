from flask import Flask, jsonify, request
from Repositories.DataRepository import DataRepository
from flask_cors import CORS  # Import CORS
from flask_socketio import SocketIO, emit
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'HELLOTHISISSCERET'
CORS(app)  # Enable CORS for the entire app
endpoint = '/api/v1'
socketio = SocketIO(app, cors_allowed_origins="*", transports=["websocket"])

@app.route('/')
def info():
    return jsonify(info=f'Please go to the endpoint {endpoint}')

@app.route(f'{endpoint}/devices', methods=['GET'])
def get_devices():
    if request.method == 'GET':
        data = DataRepository.get_devices()
        if data is not None:
            return jsonify({'Devices': data}), 200
        else:
            return jsonify({'Devices': False}), 404
@app.route(f"{endpoint}/session/<id>", methods=['GET'])
def get_session_by_id(id):
    data = DataRepository.get_session_by_ID(id)
    data['starttijd'] = data['starttijd'].strftime('%Y-%m-%d %H:%M:%S')
    print(data)
    if data is not None:
        return jsonify(data), 200
    else:
        return jsonify({'Session': False}), 404


@app.route(f"{endpoint}/session", methods=['GET', 'POST'])
def createsession():
    if request.method == "POST":
        payload = DataRepository.json_or_formdata(request)
        groepsnaam = payload.get('groepsnaam')
        # Get all existing sessions and check if the groepsnaam is unique
        existing_sessions = DataRepository.get_all_sessions()
        for session in existing_sessions:
            # Assuming 'groepsnaam' is a field in the session data
            if session['groepName'] == groepsnaam:
                return jsonify({'success': False, 'message': 'Groepsnaam already exists'}), 400  
        try:
            data = DataRepository.create_session(groepsnaam, datetime.now())
            if data is not None:
                return jsonify({'SessionId': data}), 201
           
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500
    if request.method == "GET":
        data = DataRepository.get_all_sessions()
        if data is None:
            return jsonify({'Sessions': False}), 404
        return jsonify({'Sessions': data}), 200

          
if __name__ == '__main__':
    socketio.run(app, debug=False, host='0.0.0.0')