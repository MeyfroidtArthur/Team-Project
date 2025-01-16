import random
class MemoryGame:
    def __init__(self, display_time=3):
        self.level = 1
        self.display_time = display_time
        self.number = None  # Will hold the number to memorize

    def generate_number(self):
        # Generate a new random number based on the current level
        self.number = ''.join(str(random.randint(0, 9)) for _ in range(self.level + 2))

    def check_input(self, user_input):
        # Compare the user's input with the current number
        if user_input == self.number:
            self.level += 1  # Increase the level if correct
            return True
        else:
            return False