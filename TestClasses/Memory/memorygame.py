import random
class MemoryGame:
    def __init__(self, display_time):
        self.level = 1  # Start at level 1
        self.display_time = display_time

    def generate_number(self):
        # The number of digits to memorize increases with each level
        num_digits = 3 + self.level - 1  # Start from 3 digits and increase with each level
        number = ''.join(random.choices('0123456789', k=num_digits))  # Generate a random number with num_digits
        return number

    def check_number(self, user_input, correct_number):
        return user_input == correct_number
