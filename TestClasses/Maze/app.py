from flask import Flask, render_template, request, jsonify
import random

app = Flask(__name__)
class Maze:
    def __init__(self, width, height, seed=None):
        assert width % 2 == 1 and width >= 3, "Width must be an odd number >= 3"
        assert height % 2 == 1 and height >= 3, "Height must be an odd number >= 3"

        self.width = width
        self.height = height
        self.seed = seed
        self.maze = {}
        self.correct_path = []
        self.correct_path_code = []
        self.entry = (1, 1)  # Entry point
        self.exit = (width - 2, height - 2)  # Exit point

        if seed is not None:
            random.seed(seed)

        self.EMPTY = ' '
        self.WALL = chr(9608)  # Wall character: '█'

        # Initialize the maze filled with walls
        self._initialize_maze()

    def _initialize_maze(self):
        for x in range(self.width):
            for y in range(self.height):
                self.maze[(x, y)] = self.WALL

    def generate_maze(self):
        self._carve_path(self.entry, self.exit)  # Carve a single correct path
        self._add_fake_paths()  # Add fake paths branching from the correct path
        self._place_numbers()  # Place numbers along the correct and fake paths
        self._mark_entry_and_exit()  # Mark entry and exit points

    def _carve_path(self, current, goal):
        """
        Carve a single valid path from entry to exit using recursive backtracking.
        """
        x, y = current
        self.maze[(x, y)] = self.EMPTY
        self.correct_path.append((x, y))

        if current == goal:
            return True

        directions = [(0, -2), (0, 2), (-2, 0), (2, 0)]
        random.shuffle(directions)

        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 1 <= nx < self.width - 1 and 1 <= ny < self.height - 1 and self.maze[(nx, ny)] == self.WALL:
                if self._can_carve(nx, ny):
                    self.maze[(x + dx // 2, y + dy // 2)] = self.EMPTY  # Carve connecting hallway
                    if self._carve_path((nx, ny), goal):
                        return True

        self.correct_path.pop()  # Backtrack if no path is found
        return False

    def _can_carve(self, nx, ny):
        """
        Ensure that carving into (nx, ny) does not create loops.
        """
        empty_neighbors = sum(
            self.maze.get((nx + dx, ny + dy), self.WALL) == self.EMPTY
            for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]
        )
        return empty_neighbors <= 1

    def _add_fake_paths(self):
        """
        Add multiple fake paths branching from the correct path.
        """
        # Select a few points along the correct path where fake paths will branch
        branch_points = random.sample(self.correct_path[1:-1], max(5, len(self.correct_path) // 6))

        for bx, by in branch_points:
            # Create a fake path that branches out from the correct path
            self._create_fake_path(bx, by)

    def _create_fake_path(self, bx, by):
        """
        Create a fake path that branches from (bx, by) and leads to a dead end.
        """
        directions = [(0, -2), (0, 2), (-2, 0), (2, 0)]
        random.shuffle(directions)

        fake_path_length = random.randint(8, 12)  # Increase the range for longer paths
        for _ in range(fake_path_length):
            for dx, dy in directions:
                nx, ny = bx + dx, by + dy
                if 1 <= nx < self.width - 1 and 1 <= ny < self.height - 1 and self.maze[(nx, ny)] == self.WALL:
                    self.maze[(bx + dx // 2, by + dy // 2)] = self.EMPTY  # Carve connecting hallway
                    self.maze[(nx, ny)] = self.EMPTY  # Fake path step

                    # Randomly place a number on the fake path (low chance)
                    if random.random() < 0.2:  # 20% chance
                        self.maze[(nx, ny)] = str(random.randint(1, 9))

                    bx, by = nx, ny
                    break
            else:
                # No valid moves, stop and create a dead end
                break

    def _place_numbers(self):
        """
        Place numbers along the correct path and some fake paths.
        """
        positions = self.correct_path[1:-1]  # Exclude entry and exit
        random_positions = random.sample(positions, max(7, len(positions) // 4))  # Place 7–10 numbers
        random_positions.sort(key=lambda pos: self.correct_path.index(pos))  # Keep order along the path

        for pos in random_positions:
            number = random.randint(1, 9)
            self.maze[pos] = str(number)
            self.correct_path_code.append(number)

    def _mark_entry_and_exit(self):
        """
        Mark entry ('E') and exit ('X') points.
        """
        self.maze[self.entry] = 'E'
        self.maze[self.exit] = 'X'

    def get_maze_string(self):
        """
        Return a string representation of the maze.
        """
        maze_str = ""
        for y in range(self.height):
            for x in range(self.width):
                maze_str += self.maze[(x, y)]
            maze_str += "\n"
        return maze_str.strip()

    def validate_code(self, code):
        """
        Validate user input code.
        """
        return code == ''.join(map(str, self.correct_path_code))

# Flask Routes
@app.route("/")
def index():
    global maze_instance
    # Generate maze with a random seed for unique codes
    seed = random.randint(1, 1000000)
    maze_instance = Maze(31, 21, seed=seed)  
    maze_instance.generate_maze()
    return render_template("index.html", maze=maze_instance.get_maze_string())

@app.route("/validate", methods=["POST"])
def validate():
    user_code = request.json.get("code")
    if maze_instance.validate_code(user_code):
        return jsonify({"status": "success", "message": "Correct code!"})
    return jsonify({"status": "error", "message": "Incorrect code. Try again."})

if __name__ == "__main__":
    app.run(debug=True)
