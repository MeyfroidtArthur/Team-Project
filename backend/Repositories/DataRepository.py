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
    def create_session(groepName, moeilijkheid):
        sql = "INSERT INTO sessions (groepName,moeilijkheid) VALUES (%s,%s)"
        params = [groepName, moeilijkheid]
        return Database.execute_sql(sql, params)
    
    @staticmethod
    def get_device_sessions(id):
        sql = "SELECT sessionID, dps.deviceID, name FROM devicespersession dps JOIN devices d ON dps.deviceID = d.deviceID where sessionID = %s order by name"
        params = [id]
        return Database.get_rows(sql, params)

    @staticmethod
    def get_all_sessions():
        sql = "SELECT * FROM sessions where eindtijd is not null"
        try:
            return Database.get_rows(sql)
        except Exception as e:
            print(f"Error getting sessions: {e}")
        return False
    
    @staticmethod
    def get_session_by_ID(id):
        try:
            sql = "SELECT sessionID, groepName, starttijd, moeilijkheid FROM sessions WHERE sessionID = %s"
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
        sql = "UPDATE sessions SET eindtijd = %s WHERE sessionID = %s"
        params = [new_end_time, sessionID]
        try:
            Database.execute_sql(sql, params)
            return True
        except Exception as e:
            print(f"Error updating end time: {e}")
            return False
        
    #scoreboard
    @staticmethod
    def get_scores(moeilijkheid,id):
        sql = "(SELECT s.sessionID, s.groepName, TIMESTAMPDIFF(SECOND, s.starttijd, s.eindtijd) AS sessionDurationInSeconds, SUM(gps.score) AS score FROM GamesPerSession gps JOIN Sessions s ON gps.sessionID = s.sessionID WHERE s.sessionID = %s AND s.eindtijd IS NOT NULL AND s.moeilijkheid = %s GROUP BY s.sessionID) UNION (SELECT s.sessionID, s.groepName, TIMESTAMPDIFF(SECOND, s.starttijd, s.eindtijd) AS sessionDurationInSeconds, SUM(gps.score) AS score FROM GamesPerSession gps JOIN Sessions s ON gps.sessionID = s.sessionID WHERE s.sessionID != %s AND s.eindtijd IS NOT NULL AND s.moeilijkheid = %s GROUP BY s.sessionID ORDER BY score DESC LIMIT %s) ORDER BY score DESC;"
        params = [id,moeilijkheid,id,moeilijkheid,4]
        try:
            return Database.get_rows(sql, params)
        except Exception as e:
            print(f"Error getting scores: {e}")
            return False

    @staticmethod
    def delete_sessions():
        sql = "DELETE FROM escapegame.sessions;"
        return Database.execute_sql(sql)
    @staticmethod
    def delete_sessiongames():
        sql = "DELETE FROM escapegame.gamespersession;"
        return Database.execute_sql(sql)
    @staticmethod
    def delete_sessiondevices():
        sql = "DELETE FROM escapegame.devicespersession;"
        return Database.execute_sql(sql)
    
    @staticmethod
    def turn_off_Save_mode():
        sql = "SET SQL_SAFE_UPDATES = 0"
        return Database.execute_sql(sql)

    @staticmethod
    def turn_on_Save_mode():
        sql = "SET SQL_SAFE_UPDATES = 1"
        return Database.execute_sql(sql)
    
    @staticmethod
    def update_scores(sessionID, gameID, score):
        sql = "UPDATE gamespersession SET score = %s WHERE sessionID = %s and gameID = %s"
        params = [score, sessionID, gameID]
        return Database.execute_sql(sql, params)
    
    @staticmethod
    def delete_old_tips(sessionID, gameID, amount):
        print(amount)
        try:
            amount = int(amount)
            if amount < 0:
                raise ValueError("Amount must be a non-negative integer")
        except ValueError:
            raise ValueError("Amount must be a non-negative integer")
        
        sql = "DELETE FROM gamespersession WHERE sessionID = %s and gameID = %s LIMIT %s"
        params = [sessionID, gameID, amount]
        return Database.execute_sql(sql, params)

    @staticmethod
    def get_old_tips(sessionID, gameID):
        sql = "SELECT count(gamePerSessionID) as amount FROM gamespersession WHERE sessionID = %s and gameID = %s"
        params = [sessionID, gameID]
        return Database.get_one_row(sql, params)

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
    def start_game(startijd, moeilijkheid):
        sql = "INSERT INTO sessions (startijd, moeilijkheid) VALUES (%s, %s)"
        params = [startijd, moeilijkheid]
        return Database.execute_sql(sql,params)
    
    @staticmethod
    def create_session_device(sessionID,deviceID,value):
        print(sessionID,deviceID,value)
        sql = "INSERT INTO devicespersession (sessionID, deviceID,deviceValue) VALUES (%s, %s,%s)"
        params = [sessionID,deviceID,value]
        return Database.execute_sql(sql,params)
        

    @staticmethod
    def update_session_device(sessionID,deviceID,value):
        sql = "UPDATE sessions SET deviceValue = %s WHERE sessionID = %s AND deviceID = %s"
        params = [value,sessionID,deviceID]
        return Database.execute_sql(sql,params)

    @staticmethod
    def update_session(sessionID, starttijd):
        sql = "UPDATE sessions SET starttijd = %s WHERE sessionID = %s"
        params = [starttijd,sessionID]
        return Database.execute_sql(sql, params)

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
    def insert_scores(sessionID,gameID,score):
        try:
            sql = "INSERT INTO gamespersession (sessionID, gameID,score) VALUES (%s, %s,%s)"
            params = [sessionID,gameID,score]
            return Database.execute_sql(sql,params)
        except Exception as ex:
            print(f"Error inserting scores {ex}")
