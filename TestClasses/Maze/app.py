from flask import Flask, render_template, request, jsonify
from MazeGame import MazeGame
app = Flask(__name__)

@app.route('/')
def index():
    # Initialize the maze game
    game = MazeGame(5, 5)  # You can change the size of the maze here
    maze = game.maze
    return render_template('index.html', maze=maze)

@app.route('/submit', methods=['POST'])
def submit():
    # Initialize the maze game again
    game = MazeGame(5, 5)
    
    # Get the user's path from the form
    user_path = request.form.get('path')  # e.g., [(0,0), (0,1), ...]
    user_path = eval(user_path)  # Convert string representation to a list of tuples
    
    # Check if the path is correct
    if game.check_path(user_path):
        return jsonify({'result': 'win', 'code': 'XYZ123'})  # Correct code
    else:
        return jsonify({'result': 'lose', 'message': 'Incorrect path!'})

if __name__ == '__main__':
    app.run(debug=True)
