from Repositories.Database import Database


class DataRepository:
    @staticmethod
    def json_or_formdata(request):
        if request.method != 'GET' and request.content_type == 'application/json':
            gegevens = request.get_json()
        else:
            gegevens = request.form.to_dict()
        return gegevens
    #gamemethods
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
    def get_scores():
        sql = "SELECT gps.gameID, s.groepName, TIMESTAMPDIFF(SECOND, s.starttijd, s.eindtijd) AS sessionDurationInSeconds, gps.score FROM teamprojectdb.GamesPerSession gps JOIN teamprojectdb.Sessions s ON gps.sessionID = s.sessionID;"
        try:
            return Database.get_rows(sql)
        except Exception as e:
            print(f"Error getting scores: {e}")
            return False

    
    #devices methods
    @staticmethod
    def get_devices():
        try:
            sql = "SELECT * from devices"
            return Database.get_rows(sql)
        except Exception as e:
            print(f"Error getting devices: {e}")
            return False