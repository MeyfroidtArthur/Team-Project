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
    
    @staticmethod
    def get_all_sessions():
        sql = "SELECT * FROM sessions"
        try:
            return Database.get_rows(sql)
        except Exception as e:
            print(f"Error getting sessions: {e}")
        return False
    
    @staticmethod
    def get_session_by_ID(id):
        try:
            sql = "SELECT sessionID, groepName, starttijd FROM sessions WHERE sessionID = %s"
            params = [id]
            # Assuming Database.get_one_row returns a dictionary-like object or a tuple
            result = Database.get_one_row(sql, params)
            return result
        except Exception as e:
            print(f"Error fetching session for Id: {id}: {e}")
            return None
        
    @staticmethod
    def get_correct_sessionID(groupName):
        sql = "SELECT sessionID FROM sessions WHERE groepName = %s"
        params = [groupName]
        result = Database.get_one_row(sql,params)['sessionID']
        return result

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
        sql = "SELECT * from devices"
        return Database.get_rows(sql)
        
    @staticmethod
    def get_correct_deviceID(devicename):
        try:
            params = [devicename]
            sql = 'SELECT deviceID FROM devices WHERE name = %s'
            
            # Fetch the result
            result = Database.get_one_row(sql, params)
            
            # Extract and return the deviceID as an integer
            if result and 'deviceID' in result:
                return result['deviceID']
            else:
                print(f"Device name '{devicename}' not found.")
                return None
        except Exception as e:
            print(f"Error fetching deviceID for name '{devicename}': {e}")
            return None

        
    @staticmethod
    def sendData_sensors(sessionID, deviceID, deviceValue):
        try:
            # SQL query to insert data into the database
            sql = "INSERT INTO DevicesPerSession (sessionID, deviceID, deviceValue) VALUES (%s, %s, %s)"
            params = [sessionID, deviceID, deviceValue]
        
            # Execute the query
            return Database.execute_sql(sql, params) 
        except Exception as e:
            # Log the error (or print for now)
            print(f"Error sending device data: {e}")
            return False

    @staticmethod 
    def get_avg_heartrate(sessionID,deviceID):
        try:
            sql = "SELECT AVG(deviceValue) FROM devicespersession WHERE sessionID = %s AND deviceID = %s"
            params = [sessionID,deviceID]
            result =  Database.get_one_row(sql,params)
            return result['AVG(deviceValue)']
        except Exception as e:
            print(f"Error sessionID or deviceID not found: {e}")
            return False

    @staticmethod
    def calmeer_heartrate(sessionID, deviceID):
        try:
            sql = "SELECT deviceValue FROM devicespersession WHERE sessionID = %s AND deviceID = %s"
            params = [sessionID, deviceID]
            
            # Fetch the data from the database
            result = Database.get_rows(sql, params)
            if int(result[0]['deviceValue']) < 85:
                return True
            return False
        except Exception as e:
            print(f"Error checking device value: {e}")
            return False
            
    @staticmethod
    def insert_scores():
        try:
            sql = ""
            params = []
            return Database.execute_sql(sql,params)
        except Exception as ex:
            print(f"Error inserting scores {ex}")

