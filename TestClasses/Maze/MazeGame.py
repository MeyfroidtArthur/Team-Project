import matplotlib.pyplot as plt
import numpy as np
import random
from queue import Queue

class Maze:
    def __init__(self, dim):
        self.dim = dim
        self.maze = self.create_maze()

    def create_maze(self):
        # Create a grid filled with walls
        maze = np.ones((self.dim * 2 + 1, self.dim * 2 + 1))

        # Define the starting point
        x, y = (0, 0)
        maze[2 * x + 1, 2 * y + 1] = 0

        # Initialize the stack with the starting point
        stack = [(x, y)]
        while len(stack) > 0:
            x, y = stack[-1]

            # Define possible directions
            directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
            random.shuffle(directions)

            for dx, dy in directions:
                nx, ny = x + dx, y + dy
                if nx >= 0 and ny >= 0 and nx < self.dim and ny < self.dim and maze[2 * nx + 1, 2 * ny + 1] == 1:
                    maze[2 * nx + 1, 2 * ny + 1] = 0
                    maze[2 * x + 1 + dx, 2 * y + 1 + dy] = 0
                    stack.append((nx, ny))
                    break
            else:
                stack.pop()

        # Create an entrance and an exit
        maze[1, 0] = 0
        maze[-2, -1] = 0

        return maze

    def plot_maze(self):
        plt.imshow(self.maze, cmap='gray')
        plt.show()

# Example usage
dim = 10
maze_instance = Maze(dim)
maze_instance.plot_maze()
