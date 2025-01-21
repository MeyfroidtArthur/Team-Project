import random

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
        self.visited = set()  # Keep track of visited cells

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
        self._carve_path(self.entry, self.exit)
        self._fill_with_paths()
        self._connect_all_walls()
        self._place_numbers()
        self._mark_entry_and_exit()

    def _connect_all_walls(self):
        """Ensure all walls are connected to at least one other wall."""
        changes_made = True
        while changes_made:
            changes_made = False
            for x in range(1, self.width - 1):
                for y in range(1, self.height - 1):
                    if self.maze[(x, y)] == self.WALL:
                        if not self._is_wall_connected(x, y):
                            if self._connect_wall(x, y):
                                changes_made = True

    def _is_wall_connected(self, x, y):
        """Check if a wall is connected to at least one other wall."""
        adjacent = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        return any(self.maze.get((x + dx, y + dy)) == self.WALL for dx, dy in adjacent)

    def _connect_wall(self, x, y):
        """Connect an isolated wall to the nearest wall."""
        if (x, y) in self.correct_path:
            return False

        directions = [
            (0, 1), (0, -1), (1, 0), (-1, 0),
            (1, 1), (1, -1), (-1, 1), (-1, -1)
        ]
        
        min_dist = float('inf')
        best_connection = None
        
        for d in range(1, 4):
            for dx, dy in directions:
                nx, ny = x + dx * d, y + dy * d
                if (1 <= nx < self.width - 1 and 
                    1 <= ny < self.height - 1 and 
                    self.maze[(nx, ny)] == self.WALL):
                    dist = abs(dx * d) + abs(dy * d)
                    if dist < min_dist:
                        min_dist = dist
                        best_connection = (nx, ny)

        if best_connection:
            tx, ty = best_connection
            path = self._get_connection_path(x, y, tx, ty)
            
            if not any(pos in self.correct_path for pos in path):
                for px, py in path:
                    if self.maze[(px, py)] == self.EMPTY:
                        self.maze[(px, py)] = self.WALL
                return True
        return False

    def _get_connection_path(self, x1, y1, x2, y2):
        """Get a path of coordinates to connect two points."""
        path = []
        x, y = x1, y1
        
        while (x, y) != (x2, y2):
            path.append((x, y))
            if abs(x2 - x) > abs(y2 - y):
                x += 1 if x2 > x else -1
            else:
                y += 1 if y2 > y else -1
        
        return path

    def _carve_path(self, current, goal):
        x, y = current
        self.maze[(x, y)] = self.EMPTY
        self.correct_path.append((x, y))
        self.visited.add((x, y))

        if current == goal:
            return True

        directions = [(0, -2), (0, 2), (-2, 0), (2, 0)]
        random.shuffle(directions)

        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 1 <= nx < self.width - 1 and 1 <= ny < self.height - 1 and self.maze[(nx, ny)] == self.WALL:
                if self._can_carve(nx, ny):
                    self.maze[(x + dx // 2, y + dy // 2)] = self.EMPTY
                    self.visited.add((x + dx // 2, y + dy // 2))
                    if self._carve_path((nx, ny), goal):
                        return True

        self.correct_path.pop()
        return False

    def _fill_with_paths(self):
        # Create more branches from the main path
        for point in self.correct_path[:-1]:
            if random.random() < 0.7:  # Increased probability (was 0.5)
                self._carve_branch(point)
        
        # Add additional random branches
        for _ in range(len(self.correct_path) // 2):  # More iterations
            x = random.randrange(3, self.width - 3, 2)
            y = random.randrange(3, self.height - 3, 2)
            if self.maze[(x, y)] == self.EMPTY:
                self._carve_branch((x, y))

    def _carve_branch(self, start_point):
        stack = [(start_point, [])]
        branch_length = 0
        max_branch_length = 6  # Increased from 4
        
        while stack and branch_length < max_branch_length:
            current, path = stack.pop()
            x, y = current
            
            if self.maze[(x, y)] == self.WALL:
                self.maze[(x, y)] = self.EMPTY
                self.visited.add((x, y))
                branch_length += 1

            if branch_length >= max_branch_length:
                break

            directions = [(0, -2), (0, 2), (-2, 0), (2, 0)]
            random.shuffle(directions)
            
            for dx, dy in directions:
                next_x, next_y = x + dx, y + dy
                mid_x, mid_y = x + dx // 2, y + dy // 2
                
                if (1 <= next_x < self.width - 1 and 
                    1 <= next_y < self.height - 1 and 
                    self.maze[(next_x, next_y)] == self.WALL and
                    (next_x, next_y) != self.exit and
                    self._can_carve(next_x, next_y)):
                    
                    if random.random() < 0.6:  # Increased probability (was 0.4)
                        self.maze[(mid_x, mid_y)] = self.EMPTY
                        self.visited.add((mid_x, mid_y))
                        
                        new_path = path + [(dx, dy)]
                        stack.append(((next_x, next_y), new_path))

    def _can_carve(self, nx, ny):
        # Allow more connections (increased from 1 to 2)
        empty_neighbors = sum(
            self.maze.get((nx + dx, ny + dy), self.WALL) == self.EMPTY
            for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]
        )
        return empty_neighbors <= 2

    def _place_numbers(self):
        positions = self.correct_path[1:-1]
        random_positions = random.sample(positions, max(7, len(positions) // 4))
        random_positions.sort(key=lambda pos: self.correct_path.index(pos))

        for pos in random_positions:
            number = random.randint(1, 9)
            self.maze[pos] = str(number)
            self.correct_path_code.append(number)

    def _mark_entry_and_exit(self):
        self.maze[self.entry] = 'E'
        self.maze[self.exit] = 'X'

    def get_maze_string(self):
        maze_str = ""
        for y in range(self.height):
            for x in range(self.width):
                maze_str += self.maze[(x, y)]
            maze_str += "\n"
        return maze_str.strip()

    def validate_code(self, code):
        return code == ''.join(map(str, self.correct_path_code))