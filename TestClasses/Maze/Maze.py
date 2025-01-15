
class Maze:
    def __init__(self, width, height, seed=None):
        assert width % 2 == 1 and width >= 3, "Width must be an odd number >= 3"
        assert height % 2 == 1 and height >= 3, "Height must be an odd number >= 3"

        self.width = width
        self.height = height
        self.seed = seed
        self.maze = {}
        self.path_numbers = {}
        self.correct_path_code = []
        
        if seed is not None:
            random.seed(seed)

        self.EMPTY = ' '
        self.MARK = '@'
        self.WALL = chr(9608)  # Wall character: '█'
        self.N, self.S, self.E, self.W = 'n', 's', 'e', 'w'  # Directions
        self.hasVisited = []  # Track visited cells

        # Initialize the maze filled with walls
        self._initialize_maze()

    def _initialize_maze(self):
        for x in range(self.width):
            for y in range(self.height):
                self.maze[(x, y)] = self.WALL

    def generate_maze(self):
        self.hasVisited = [(1, 1)]  # Start at the top-left corner
        self._visit(1, 1)
        self._place_numbers()  # Place numbers along the correct path

    def _visit(self, x, y):
        self.maze[(x, y)] = self.EMPTY
        while True:
            unvisited_neighbors = []
            if y > 1 and (x, y - 2) not in self.hasVisited:
                unvisited_neighbors.append(self.N)
            if y < self.height - 2 and (x, y + 2) not in self.hasVisited:
                unvisited_neighbors.append(self.S)
            if x > 1 and (x - 2, y) not in self.hasVisited:
                unvisited_neighbors.append(self.W)
            if x < self.width - 2 and (x + 2, y) not in self.hasVisited:
                unvisited_neighbors.append(self.E)

            if not unvisited_neighbors:
                return

            direction = random.choice(unvisited_neighbors)
            if direction == self.N:
                next_x, next_y = x, y - 2
                self.maze[(x, y - 1)] = self.EMPTY
            elif direction == self.S:
                next_x, next_y = x, y + 2
                self.maze[(x, y + 1)] = self.EMPTY
            elif direction == self.W:
                next_x, next_y = x - 2, y
                self.maze[(x - 1, y)] = self.EMPTY
            elif direction == self.E:
                next_x, next_y = x + 2, y
                self.maze[(x + 1, y)] = self.EMPTY

            self.hasVisited.append((next_x, next_y))
            self._visit(next_x, next_y)

    def _place_numbers(self):
        correct_path = [cell for cell in self.hasVisited]
        for i, (x, y) in enumerate(correct_path):
            number = random.randint(1, 9)
            self.maze[(x, y)] = str(number)
            self.path_numbers[(x, y)] = number
            self.correct_path_code.append(number)

    def get_maze_string(self):
        maze_str = ""
        for y in range(self.height):
            for x in range(self.width):
                maze_str += self.maze[(x, y)]
            maze_str += "\n"
        return maze_str.strip()

    def validate_code(self, code):
        return code == ''.join(map(str, self.correct_path_code))
