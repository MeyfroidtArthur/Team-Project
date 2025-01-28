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
        self.dead_ends = []  # Track dead-end paths for placing decoy numbers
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
        self._fill_with_deceptive_paths()
        self._connect_all_walls()
        self._place_numbers_with_decoys()
        self._mark_entry_and_exit()

    def _carve_path(self, current, goal):
        x, y = current
        self.maze[(x, y)] = self.EMPTY
        self.correct_path.append((x, y))
        self.visited.add((x, y))

        if current == goal:
            return True

        # Prioritize directions that lead towards the goal
        directions = self._prioritize_directions(current, goal)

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

    def _prioritize_directions(self, current, goal):
        """Prioritize directions that lead towards the goal."""
        x, y = current
        gx, gy = goal
        directions = [(0, -2), (0, 2), (-2, 0), (2, 0)]
        
        # Score each direction based on distance to goal
        scored_directions = []
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            score = abs(gx - nx) + abs(gy - ny)
            scored_directions.append((score, (dx, dy)))
        
        # Sort by score but add some randomness
        scored_directions.sort()
        if random.random() < 0.3:  # 30% chance to shuffle
            random.shuffle(scored_directions)
        
        return [d for _, d in scored_directions]

    def _fill_with_deceptive_paths(self):
        # Create longer deceptive paths
        for _ in range(max(5, len(self.correct_path) // 2)):
            start_point = random.choice(self.correct_path[:-1])  # Don't start from exit
            self._carve_deceptive_path(start_point)

    def _carve_deceptive_path(self, start_point):
        path = []
        stack = [(start_point, [])]
        min_length = 8  # Minimum length for deceptive paths
        max_length = 12  # Maximum length for deceptive paths
        
        while stack and len(path) < max_length:
            current, current_path = stack.pop()
            x, y = current
            
            if len(current_path) >= min_length:
                self.dead_ends.append(current)  # Mark as potential spot for decoy number
            
            if len(current_path) >= max_length:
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
                    
                    self.maze[(mid_x, mid_y)] = self.EMPTY
                    self.maze[(next_x, next_y)] = self.EMPTY
                    self.visited.add((mid_x, mid_y))
                    self.visited.add((next_x, next_y))
                    
                    new_path = current_path + [(next_x, next_y)]
                    stack.append(((next_x, next_y), new_path))
                    path = new_path
                    break

    def _place_numbers_with_decoys(self):
        # Place numbers on the correct path with more spacing
        positions = self.correct_path[1:-1]
        path_length = len(positions)
        
        # Ensure more spread out placement on correct path
        min_spacing = max(3, path_length // 6)  # Minimum spaces between numbers
        possible_positions = positions[::min_spacing]  # Take every nth position
        
        # Select fewer positions for correct path numbers
        num_correct_numbers = min(5, len(possible_positions))
        random_positions = random.sample(possible_positions, num_correct_numbers)
        random_positions.sort(key=lambda pos: self.correct_path.index(pos))

        # Place numbers on correct path
        for pos in random_positions:
            number = random.randint(1, 9)
            self.maze[pos] = str(number)
            self.correct_path_code.append(number)

        # Place more decoy numbers on dead ends and side paths
        if self.dead_ends:
            # Increase number of decoys
            num_decoys = min(len(self.dead_ends), len(self.correct_path_code) * 2)  # Double the decoys
            decoy_positions = random.sample(self.dead_ends, num_decoys)
            
            used_numbers = set(self.correct_path_code)
            
            for pos in decoy_positions:
                if random.random() < 0.4:  # 40% chance to use a number from correct path
                    number = random.choice(self.correct_path_code)
                else:
                    # Generate a new number that's not in the correct path
                    available_numbers = [n for n in range(1, 10) if n not in used_numbers]
                    if available_numbers:
                        number = random.choice(available_numbers)
                    else:
                        number = random.randint(1, 9)
                
                self.maze[pos] = str(number)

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
        path = []
        x, y = x1, y1
        
        while (x, y) != (x2, y2):
            path.append((x, y))
            if abs(x2 - x) > abs(y2 - y):
                x += 1 if x2 > x else -1
            else:
                y += 1 if y2 > y else -1
        
        return path

    def _can_carve(self, nx, ny):
        # More restrictive carving to ensure single solution
        empty_neighbors = sum(
            self.maze.get((nx + dx, ny + dy), self.WALL) == self.EMPTY
            for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]
        )
        return empty_neighbors <= 1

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