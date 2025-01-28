from datetime import datetime

class ScoreCalculation:
    def calculateScoreHeartrate(starttijd, eindtijd, maxpunten):
        try:
            # Convert times to datetime objects if they are strings or another format
            starttijd = datetime.strptime(starttijd, "%Y-%m-%d %H:%M:%S")
            eindtijd = datetime.strptime(eindtijd, "%Y-%m-%d %H:%M:%S")

            # Calculate the difference in seconds
            time_diff = (eindtijd - starttijd).total_seconds()
            print(f"Time difference: {time_diff}")
            # Default score is max points
            calculated_score = maxpunten

            # If time difference is greater than 20 seconds, start deducting points
            if time_diff > 20:
                # Each 20 seconds after 20, reduce 10 points
                deduction_intervals = (time_diff - 20) // 20
                calculated_score = max(0, maxpunten - (deduction_intervals * 10))

            # Now insert the score into the database using insert_scores
            return calculated_score
                
        except Exception as ex:
            print(f"Error calculating score: {ex}")