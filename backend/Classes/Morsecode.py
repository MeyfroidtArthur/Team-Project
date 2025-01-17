class MorseCodeTranslator:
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
