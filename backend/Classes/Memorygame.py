import random
import time

class MemoryGame:
    def __init__(self, display_time=3):
        if not isinstance(display_time, (int, float)) or display_time <= 0:
            raise ValueError("Display time must be a positive number.")
        self.level = 1  # Start with Level 1
        self.display_time = display_time  # Time to display the number

    def start_game(self):
        print("Welcome to the Number Memory Game!")
        print("We are starting from Level 1!")
        print("Try to remember the number shown to you and type it back correctly.")
        
        while self.level <= 10:  # Stop at 10 digits
            try:
                # Generate a random number with digits equal to the current level
                number = ''.join(str(random.randint(0, 9)) for _ in range(self.level + 2))
                print(f"\nLevel {self.level}: Memorize this number:")
                print(number)

                # Display the number for a few seconds, then clear the screen
                time.sleep(self.display_time)  # Use the display time from the constructor
                print("\033[H\033[J", end="")  # Clear screen (works in most terminals)

                # Get user input
                user_input = input("Enter the number: ").strip()

                # Validate input
                if not user_input.isdigit():
                    print("Invalid input. Please enter an integer.")
                    continue

                if user_input == number:
                    print("Correct! Moving to the next level.")
                    self.level += 1
                else:
                    print(f"Incorrect! The correct number was {number}.")
                    print(f"You reached Level {self.level}. Game over!")
                    break

            except Exception as e:
                print(f"An unexpected error occurred: {e}")
                break

        if self.level > 10:
            print("Congratulations! You completed all levels!")

if __name__ == "__main__":
    try:
        game = MemoryGame(display_time=3)  # Adjust display time as needed
        game.start_game()
    except ValueError as ve:
        print(f"Error: {ve}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")