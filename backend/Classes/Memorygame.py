import random
import time

class MemoryGame:
    def __init__(self):
        self.level = 1

    def start_game(self):
        print("Welcome to the Number Memory Game!")
        print("Try to remember the number shown to you and type it back correctly.")
        
        while True:
            # Generate a random number with digits equal to the current level
            number = ''.join(str(random.randint(0, 9)) for _ in range(self.level))
            print(f"\nLevel {self.level}: Memorize this number:")
            print(number)

            # Display the number for a few seconds, then clear the screen
            time.sleep(3)  # Adjust the delay if needed
            print("\033[H\033[J", end="")  # Clear screen (works in most terminals)

            # Get user input
            user_input = input("Enter the number: ").strip()

            if user_input == number:
                print("Correct! Moving to the next level.")
                self.level += 1
            else:
                print(f"Incorrect! The correct number was {number}.")
                print(f"You reached Level {self.level}. Game over!")
                break

if __name__ == "__main__":
    game = MemoryGame()
    game.start_game()