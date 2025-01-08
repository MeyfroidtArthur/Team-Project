from flask import Flask,jsonify, request
from Repositories.DataRepository import DataRepository
import mysql.connector

app = Flask(__name__)
# Read configuration
# Read configuration
# Manually read the configuration
endpoint = '/api/v1'

@app.route(endpoint + '/devices', methods=['GET'])
def get_devices():
    if request.method == 'GET':
        data =DataRepository.get_devices()
        if data is None:
            return jsonify({'Devices': False}), 404
        return jsonify({'Devices': data}), 200
    

@app.route (endpoint + '/users')
def get_user():
    if request.method =="GET":
        pass
    elif request.method == "POST":
        pass


if __name__ == '__main__':
    app.run(debug=True)
