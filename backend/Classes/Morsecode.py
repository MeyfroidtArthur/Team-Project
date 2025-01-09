class MorseCodeTranslator:
    # Morse code dictionary
    MORSE_CODE_DICT = {
        'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.',
        'F': '..-.', 'G': '--.', 'H': '....', 'I': '..', 'J': '.---',
        'K': '-.-', 'L': '.-..', 'M': '--', 'N': '-.', 'O': '---',
        'P': '.--.', 'Q': '--.-', 'R': '.-.', 'S': '...', 'T': '-',
        'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-', 'Y': '-.--',
        'Z': '--..', '1': '.----', '2': '..---', '3': '...--', '4': '....-',
        '5': '.....', '6': '-....', '7': '--...', '8': '---..', '9': '----.',
        '0': '-----', ',': '--..--', '.': '.-.-.-', '?': '..--..',
        '/': '-..-.', '-': '-....-', '(': '-.--.', ')': '-.--.-',
        ' ': '/'
    }

    @classmethod
    def text_to_morse(cls, text):
        """Converts plain text to Morse code."""
        text = text.upper()
        morse_code = []
        for char in text:
            if char in cls.MORSE_CODE_DICT:
                morse_code.append(cls.MORSE_CODE_DICT[char])
            else:
                raise ValueError(f"Character '{char}' cannot be translated to Morse code.")
        return ' '.join(morse_code)

    @classmethod
    def morse_to_text(cls, morse):
        """Converts Morse code to plain text."""
        reversed_dict = {v: k for k, v in cls.MORSE_CODE_DICT.items()}
        words = morse.split(' / ')
        decoded_message = []
        for word in words:
            decoded_word = ''
            for code in word.split():
                if code in reversed_dict:
                    decoded_word += reversed_dict[code]
                else:
                    raise ValueError(f"Invalid Morse code '{code}' encountered.")
            decoded_message.append(decoded_word)
        return ' '.join(decoded_message)

    @classmethod
    def verify_translation(cls, morse, text):
        """Verifies if the given Morse code matches the text."""
        try:
            translated_text = cls.morse_to_text(morse)
            # Compare Morse code without leading/trailing spaces and case-insensitive
            return translated_text.strip().upper() == text.strip().upper()
        except ValueError:
            return False

# Example usage
if __name__ == "__main__":
    translator = MorseCodeTranslator()

    # Predefined text
    predefined_text = "to be or not to be"
    predefined_morse = translator.text_to_morse(predefined_text)
    print(f"De gedefinieerde tekst in Morse: {predefined_morse}")

    # User input
    client_input = input("Voer string in: ")
    try:
        client_input_morse = translator.text_to_morse(client_input)
        if client_input_morse == predefined_morse:
            print("De ingevoerde string komt overeen met de Morse-code!")
        else:
            print("De ingevoerde string komt NIET overeen met de Morse-code.")
    except ValueError as e:
        print(f"Fout: {e}")

