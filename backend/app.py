from flask import Flask,jsonify, request
from Repositories.DataRepository import DataRepository
import mysql.connector

app = Flask(__name__)
endpoint = '/api/v1'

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

@app.route("/session",methods=['GET','POST'])
def createsession():
    if request.method =="GET":
        pass
    elif request.method == "POST":
        payload = DataRepository.json_or_formdata(request)

        groepName = payload.get('groepName')
        starttijd = payload.get('starttijd')
        eindtijd = payload.get('eindtijd')
        if not groepName or not starttijd or not eindtijd:
            return jsonify({'success': False, 'message': 'Missing required fields'}), 400
        try:
            DataRepository.create_game(groepName, starttijd, eindtijd)
            return jsonify({'success': True, 'message': 'Game created successfully'}), 201
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500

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



@app.route("/scoreboard", methods=['GET'])
def get_scoreboard():
    if request.method == "GET":
        data = DataRepository.get_scores()
        if data is None:
            return jsonify({'Scores': False}), 404
        return jsonify({'Scores': data}), 200
    



if __name__ == '__main__':
    app.run(debug=True)
