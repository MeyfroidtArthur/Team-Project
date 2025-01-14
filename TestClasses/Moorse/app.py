from flask import Flask, request, jsonify, render_template
from morsecodetranslator import MorseCodeTranslator  # Assuming this is in a separate file.

app = Flask(__name__)

# Predefined text and its Morse code equivalent
predefined_text = "to be or not to be"
predefined_morse = MorseCodeTranslator.text_to_morse(predefined_text)

@app.route('/')
def index():
    """Serve the HTML frontend."""
    return render_template('index.html')

@app.route('/get-morse', methods=['GET'])
def get_morse():
    """Returns the predefined Morse code to the user."""
    return jsonify({"morse": predefined_morse}), 200

@app.route('/verify-translation', methods=['POST'])
def verify_translation():
    """Verifies if the user input matches the predefined text."""
    data = request.json
    user_text = data.get('text', '')
    
    if not user_text:
        return jsonify({"error": "No text provided"}), 400

    # Compare user input with the predefined text
    is_valid = user_text.strip().lower() == predefined_text.lower()
    if is_valid:
        return jsonify({"result": "You win! Your translation is correct!"}), 200
    else:
        return jsonify({"result": "You lose! Try again."}), 200

if __name__ == "__main__":
    app.run(debug=True)

