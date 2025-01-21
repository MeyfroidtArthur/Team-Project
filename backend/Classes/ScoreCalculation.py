from Repositories.DataRepository import DataRepository
from datetime import datetime

class ScoreCalculation:
    def calculateScoreHeartrate(starttijd, eindtijd, sessionID, gameID, score, maxpunten):
        try:
            # Convert times to datetime objects if they are strings or another format
            starttijd = datetime.strptime(starttijd, "%Y-%m-%d %H:%M:%S")
            eindtijd = datetime.strptime(eindtijd, "%Y-%m-%d %H:%M:%S")

            # Calculate the difference in seconds
            time_diff = (eindtijd - starttijd).total_seconds()

            # Default score is max points
            calculated_score = maxpunten

            # If time difference is greater than 20 seconds, start deducting points
            if time_diff > 20:
                # Each 10 seconds after 20, reduce 10 points
                deduction_intervals = (time_diff - 20) // 10
                calculated_score = max(30, maxpunten - (deduction_intervals * 10))

            # Now insert the score into the database using insert_scores
            insert_result = DataRepository.insert_scores(sessionID, gameID, calculated_score)

            if insert_result:
                print(f"Score inserted successfully {calculated_score}")
            else:
                print("Error inserting score")
                
        except Exception as ex:
            print(f"Error calculating score: {ex}")


