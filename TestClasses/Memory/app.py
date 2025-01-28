from flask import Flask, render_template, request, session, jsonify
import random
import time

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Replace with your secret key

class MemoryGame:
    def __init__(self, display_time=3):
        self.level = 1
        self.display_time = display_time

    def generate_number(self):
        # Number of digits increases with level (starting at 3 digits)
        num_digits = 3 + self.level - 1
        number = ''.join(random.choices('0123456789', k=num_digits))
        return number

    def check_number(self, user_input, correct_number):
        return user_input == correct_number

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/start', methods=['POST'])
def start_game():
    display_time = int(request.form.get('display_time', 3))
    game = MemoryGame(display_time)
    
    # Store the game instance in session
    session['game'] = {'level': game.level, 'display_time': game.display_time}
    session['level'] = 1  # Reset level to 1 when starting a new game
    return jsonify({"message": "Game Started!"})

@app.route('/play', methods=['POST'])
def play_game():
    game_data = session.get('game', {})
    level = session.get('level', 1)
    display_time = game_data.get('display_time', 3)
    
    # Create a new game instance using session data
    game = MemoryGame(display_time)
    game.level = level

    # Generate the number to memorize with the updated logic
    number = game.generate_number()
    session['number'] = number
    session['level'] = level

    # Simulate the display time before sending the number
    time.sleep(display_time)

    return jsonify({"number": number, "level": level})

@app.route('/check', methods=['POST'])
def check_number():
    user_input = request.form.get('user_input', '').strip()
    correct_number = session.get('number', '')
    level = session.get('level', 1)
    
    game = MemoryGame(session.get('display_time', 3))  # Use the display time from session
    is_correct = game.check_number(user_input, correct_number)
    
    if is_correct:
        level += 1
        session['level'] = level  # Update the session with the new level
        if level > 10:
            return jsonify({"message": "Congratulations! You completed all levels!", "level": 11})
        return jsonify({"message": "Correct! Moving to the next level.", "level": level})
    else:
        # Reset to level 1 if the answer is incorrect
        session['level'] = 1
        return jsonify({"message": "Incorrect! The correct number was {0}. Game over! Restarting from level 1.".format(correct_number), "level": 1})

if __name__ == '__main__':
    app.run(debug=True)
