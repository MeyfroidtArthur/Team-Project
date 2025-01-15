from Repositories.Database import Database


class DataRepository:
    @staticmethod
    def json_or_formdata(request):
        if request.method != 'GET' and request.content_type == 'application/json':
            gegevens = request.get_json()
        else:
            gegevens = request.form.to_dict()
        return gegevens

    #sessioncode
    @staticmethod
    def create_session(groepName, starttijd, eindtijd):
        sql = "INSERT INTO sessions (groepName, starttijd, eindtijd) VALUES (%s, %s, %s)"
        params = [groepName, starttijd, eindtijd]
        return Database.execute_sql(sql, params)
    
    def get_all_sessions():
        sql = "SELECT * FROM sessions"
        try:
            return Database.get_rows(sql)
        except Exception as e:
            print(f"Error getting sessions: {e}")
        return False
    @staticmethod
    def get_correct_sessionID(groupName):
        try:
            sql ="SELECT sessionID from sessions where groepName = %s"
            params = [groupName]
            return Database.get_one_row(sql,params)
        except Exception as e:
            print(f"Error groupName not found: {e}")
            return False

    @staticmethod
    def create_device(name, macAdres):
        sql = "insert into devices(name,macadres) values (%s,%s) order by name"
        params = [name, macAdres]
        return Database.execute_sql(sql, params)
    
    @staticmethod
    def update_end_time(sessionID, new_end_time):
        sql = "UPDATE sessions SET eindtijd = %s WHERE  = %s"
        params = [new_end_time, sessionID]
        try:
            Database.execute_sql(sql, params)
            return True
        except Exception as e:
            print(f"Error updating end time: {e}")
            return False
        
    #scoreboard
    @staticmethod
    def get_scores():
        sql = "SELECT gps.gameID, s.groepName, TIMESTAMPDIFF(SECOND, s.starttijd, s.eindtijd) AS sessionDurationInSeconds, gps.score FROM teamprojectdb.GamesPerSession gps JOIN teamprojectdb.Sessions s ON gps.sessionID = s.sessionID;"
        try:
            return Database.get_rows(sql)
        except Exception as e:
            print(f"Error getting scores: {e}")
            return False

    @staticmethod
    def get_devices():
        try:
            sql = "SELECT * from devices"
            return Database.get_rows(sql)
        except Exception as e:
            print(f"Error getting devices: {e}")
            return False
        
    @staticmethod
    def get_correct_deviceID(devicename):
        try:
            params = [devicename]
            sql = 'SELECT deviceID from devices where name = %s '
            return Database.get_one_row(sql,params)
        except Exception as e:
            print(f"Error device name not found {e}")
        
    @staticmethod 
    def sendData_sensors(sessionID,deviceID,deviceValue):
        try:
            sql = "INSERT INTO devicespersession (sessionID, deviceID, deviceValue) VALUES (%s, %s, %s)"
            params = [sessionID,deviceID,deviceValue]
            return Database.execute_sql(sql,params)
        except Exception as e:
            print(f"Error sending device data: {e}")
            return False
