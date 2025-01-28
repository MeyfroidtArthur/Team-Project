import random
class MemoryGame:
    def __init__(self, level):
        self.level = int(level)
        self.numbers = []

    def generate_number(self):                
        lengths = [3, 5+self.level, 7 +self.level, 9 +self.level, 11+self.level]
        for length in lengths:
            number = ''.join(str(random.randint(0, 9)) for _ in range(length))
            self.numbers.append(number)
        return self.numbers