import random
from dataclasses import dataclass
from collections import deque
from pathlib import Path


@dataclass
class Cell:
    """Represent one cell and its four walls."""

    north: bool = True
    east: bool = True
    south: bool = True
    west: bool = True


class MazeGenerator:
    """Create and manage the structure of a maze."""

    def __init__(self, width: int, height: int, seed: int = 42) -> None:
        """Initialize the maze dimensions, random generator and grid."""

        if width < 1 or height < 1:
            raise ValueError("Maze width and height must be positive.")

        self.width: int = width
        self.height: int = height
        self.seed: int = seed

        self.random: random.Random = random.Random(seed)
        self.grid: list[list[Cell]] = self._create_grid()
        self.pattern_cells: set[tuple[int, int]] = set()

    def generate(self) -> list[list[Cell]]:
        """Generate a perfect maze using iterative depth-first search."""

        self.grid = self._create_grid()
        self.pattern_cells = self._get_42_pattern()

        visited: list[list[bool]] = [
            [False for _ in range(self.width)]
            for _ in range(self.height)
        ]

        # Pattern cells are excluded from normal maze generation.
        for x, y in self.pattern_cells:
            visited[y][x] = True

        visited[0][0] = True

        stack: list[tuple[int, int]] = [(0, 0)]

        while stack:
            x, y = stack[-1]
            neighbors = self._get_unvisited_neighbors(x, y, visited)

            if not neighbors:
                stack.pop()
                continue

            next_x, next_y, direction = self.random.choice(neighbors)
            self._open_wall(x, y, next_x, next_y, direction)
            visited[next_y][next_x] = True
            stack.append((next_x, next_y))

        return self.grid

    def _get_unvisited_neighbors(
            self,
            x: int,
            y: int,
            visited: list[list[bool]],
    ) -> list[tuple[int, int, str]]:
        """Return neighbouring cells that have not been visited."""

        neighbors: list[tuple[int, int, str]] = []

        if y > 0 and not visited[y - 1][x]:
            neighbors.append((x, y - 1, "N"))
        if x < self.width - 1 and not visited[y][x + 1]:
            neighbors.append((x + 1, y, "E"))
        if y < self.height - 1 and not visited[y + 1][x]:
            neighbors.append((x, y + 1, "S"))
        if x > 0 and not visited[y][x - 1]:
            neighbors.append((x - 1, y, "W"))

        return neighbors

    def _open_wall(
            self,
            x: int,
            y: int,
            next_x: int,
            next_y: int,
            direction: str
            ) -> None:
        """Open the shared wall between two neighbouring cells."""

        current = self.grid[y][x]
        neighbor = self.grid[next_y][next_x]

        if direction == "N":
            current.north = False
            neighbor.south = False
        elif direction == "E":
            current.east = False
            neighbor.west = False
        elif direction == "S":
            current.south = False
            neighbor.north = False
        elif direction == "W":
            current.west = False
            neighbor.east = False
        else:
            raise ValueError("Invalid direction.")

    def _close_wall(
            self,
            x: int,
            y: int,
            next_x: int,
            next_y: int,
            direction: str,
    ) -> None:
        """Close the shared wall between two neighbouring cells."""
        current = self.grid[y][x]
        neighbor = self.grid[next_y][next_x]

        if direction == "N":
            current.north = True
            neighbor.south = True
        elif direction == "E":
            current.east = True
            neighbor.west = True
        elif direction == "S":
            current.south = True
            neighbor.north = True
        elif direction == "W":
            current.west = True
            neighbor.east = True
        else:
            raise ValueError("Invalid direction.")

    def _try_open_wall(
            self,
            x: int,
            y: int,
            next_x: int,
            next_y: int,
            direction: str,
    ) -> bool:
        """Open a passage only if it does not create a forbidden 3x3 area."""
        if (
          (x, y) in self.pattern_cells
          or (next_x, next_y) in self.pattern_cells
        ):
            return False

        self._open_wall(x, y, next_x, next_y, direction)

        try:
            self.validate_corridor_width()
        except ValueError:
            self._close_wall(x, y, next_x, next_y, direction)
            return False

        return True

    def validate_entry_exit(
            self,
            entry: tuple[int, int],
            exit_cell: tuple[int, int],
    ) -> None:
        """Check that entry and exit are not inside the 42 pattern."""

        for name, coordinates in (
            ("ENTRY", entry),
            ("EXIT", exit_cell),
        ):
            if coordinates in self.pattern_cells:
                raise ValueError(
                    f"{name} cannot be inside the 42 pattern."
                )

    def find_path(
            self,
            entry: tuple[int, int],
            exit_cell: tuple[int, int]
            ) -> str:
        """Find the shortest path between two cells using BFS."""

        for name, (x, y) in (("ENTRY", entry), ("EXIT", exit_cell)):
            if not (0 <= x < self.width and 0 <= y < self.height):
                raise ValueError(f"{name} is outside the maze.")

        queue: deque[tuple[int, int]] = deque([entry])
        visited: set[tuple[int, int]] = {entry}
        previous: dict[
            tuple[int, int],
            tuple[tuple[int, int], str],
        ] = {}

        while queue:
            x, y = queue.popleft()
            if (x, y) == exit_cell:
                break

            neighbors = self._get_open_neighbors(x, y)
            for next_x, next_y, direction in neighbors:
                next_cell = (next_x, next_y)

                if next_cell in visited:
                    continue

                visited.add(next_cell)
                previous[next_cell] = ((x, y), direction)
                queue.append(next_cell)

        if exit_cell not in visited:
            return ""

        path: list[str] = []
        current = exit_cell

        while current != entry:
            parent, direction = previous[current]

            path.append(direction)
            current = parent

        path.reverse()

        return "".join(path)

    def _get_open_neighbors(
            self,
            x: int,
            y: int
            ) -> list[tuple[int, int, str]]:
        """Return neighbouring cells connected by open passages."""

        cell = self.grid[y][x]
        neighbors: list[tuple[int, int, str]] = []

        if y > 0 and not cell.north:
            neighbors.append((x, y - 1, "N"))
        if x < self.width - 1 and not cell.east:
            neighbors.append((x + 1, y, "E"))
        if y < self.height - 1 and not cell.south:
            neighbors.append((x, y + 1, "S"))
        if x > 0 and not cell.west:
            neighbors.append((x - 1, y, "W"))

        return neighbors

    def validate_perfect_maze(self) -> None:
        """Check that ordinary maze cells form a coherent spanning tree."""

        pattern_cells = self.pattern_cells
        total_cells = self.width * self.height - len(pattern_cells)

        for y in range(self.height):
            for x in range(self.width):
                cell = self.grid[y][x]

                if y == 0 and not cell.north:
                    raise ValueError("The top border must be closed.")
                if x == self.width - 1 and not cell.east:
                    raise ValueError("The right border must be closed.")
                if y == self.height - 1 and not cell.south:
                    raise ValueError("The bottom border must be closed.")
                if x == 0 and not cell.west:
                    raise ValueError("The left border must be closed.")

                if y > 0:
                    if cell.north != self.grid[y - 1][x].south:
                        raise ValueError("Inconsistent North/South walls.")

                if x < self.width - 1:
                    if cell.east != self.grid[y][x + 1].west:
                        raise ValueError("Inconsistent East/West walls.")

                if (x, y) in pattern_cells:
                    if not (
                        cell.north
                        and cell.east
                        and cell.south
                        and cell.west
                    ):
                        raise ValueError(
                            "A 42 pattern cell must be fully closed."
                        )

        passages = 0

        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in pattern_cells:
                    continue

                cell = self.grid[y][x]

                if (
                    x < self.width - 1
                    and (x + 1, y) not in pattern_cells
                    and not cell.east
                ):
                    passages += 1

                if (
                    y < self.height - 1
                    and (x, y + 1) not in pattern_cells
                    and not cell.south
                ):
                    passages += 1

        queue: deque[tuple[int, int]] = deque([(0, 0)])
        visited: set[tuple[int, int]] = {(0, 0)}

        while queue:
            x, y = queue.popleft()

            for next_x, next_y, _ in self._get_open_neighbors(x, y):
                next_cell = (next_x, next_y)

                if next_cell not in visited:
                    visited.add(next_cell)
                    queue.append(next_cell)

        if len(visited) != total_cells:
            raise ValueError(
                "The ordinary maze cells are not fully connected."
            )

        if passages != total_cells - 1:
            raise ValueError(
                "The ordinary maze contains loops or missing passages."
            )

    def generate_non_perfect(self) -> list[list[Cell]]:
        """Generate a connected maze with loops and fewer dead ends."""

        if self.width < 3 or self.height < 3:
            raise ValueError(
                "Non-perfect maze requires at least 3 rows and 3 columns."
            )
        self.generate()

        important_cells = [
            (0, 0),
            (self.width - 1, 0),
            (0, self.height - 1),
            (self.width - 1, self.height - 1),
            (self.width // 2, self.height // 2),
        ]

        # Make the four corners and centre open corridors.
        for x, y in important_cells:
            while len(self._get_open_neighbors(x, y)) < 2:
                neighbors = self._get_closed_neighbors(x, y)

                if not neighbors:
                    raise ValueError(
                        "Cannot open enough passages for important cells."
                    )

                self.random.shuffle(neighbors)
                opened = False

                for next_x, next_y, direction in neighbors:
                    if self._try_open_wall(x, y, next_x, next_y, direction):
                        opened = True
                        break

                if not opened:
                    raise ValueError(
                        "Cannot open enough valid "
                        "passages for important cells."
                    )

        # Reduce dead ends by opening additional passages.
        for y in range(self.height):
            for x in range(self.width):
                if len(self._get_open_neighbors(x, y)) == 1:
                    neighbors = self._get_closed_neighbors(x, y)

                    self.random.shuffle(neighbors)

                    for next_x, next_y, direction in neighbors:
                        if self._try_open_wall(
                            x, y, next_x, next_y, direction
                        ):
                            break

        # A connected maze needs at least two independent loops.
        total_cells = self.width * self.height - len(self.pattern_cells)

        while self._count_passages() < total_cells + 1:
            candidates: list[tuple[int, int, int, int, str]] = []

            for y in range(self.height):
                for x in range(self.width):
                    for next_x, next_y, direction in (
                        self._get_closed_neighbors(x, y)
                    ):
                        candidates.append((x, y, next_x, next_y, direction))
            if not candidates:
                raise ValueError("Cannot create two independent loops.")

            self.random.shuffle(candidates)
            opened = False

            for x, y, next_x, next_y, direction in candidates:
                if self._try_open_wall(x, y, next_x, next_y, direction):
                    opened = True
                    break

            if not opened:
                raise ValueError(
                    "Cannot create enough valid independent loops."
                )

        return self.grid

    def _get_closed_neighbors(
            self,
            x: int,
            y: int
    ) -> list[tuple[int, int, str]]:
        """Return neighbouring cells separated by closed walls."""

        if (x, y) in self.pattern_cells:
            return []

        cell = self.grid[y][x]
        neighbors: list[tuple[int, int, str]] = []

        if y > 0 and cell.north and (x, y - 1) not in self.pattern_cells:
            neighbors.append((x, y - 1, "N"))
        if (
            x < self.width - 1
            and cell.east
            and (x + 1, y) not in self.pattern_cells
        ):
            neighbors.append((x + 1, y, "E"))
        if (
            y < self.height - 1
            and cell.south
            and (x, y + 1) not in self.pattern_cells
        ):
            neighbors.append((x, y + 1, "S"))
        if x > 0 and cell.west and (x - 1, y) not in self.pattern_cells:
            neighbors.append((x - 1, y, "W"))

        return neighbors

    def _count_passages(self) -> int:
        """Count all open passages without counting them twice."""

        passages = 0
        for y in range(self.height):
            for x in range(self.width):
                cell = self.grid[y][x]

                if x < self.width - 1 and not cell.east:
                    passages += 1
                if y < self.height - 1 and not cell.south:
                    passages += 1

        return passages

    def _encode_cell(self, cell: Cell) -> str:
        """Encode a cell's closed walls as one hexadecimal digit."""

        value = (
            int(cell.north) * 1
            + int(cell.east) * 2
            + int(cell.south) * 4
            + int(cell.west) * 8
        )

        return format(value, "X")

    def write_output(
            self,
            output_file: str,
            entry: tuple[int, int],
            exit_cell: tuple[int, int],
    ) -> None:
        """Write the encoded maze, entry, exit and shortest path to a file."""
        rows: list[str] = []

        for row in self.grid:
            encoded_row = ""

            for cell in row:
                encoded_row += self._encode_cell(cell)

            rows.append(encoded_row)

        path = self.find_path(entry, exit_cell)

        if not path and entry != exit_cell:
            raise ValueError("No valid path exists between entry and exit.")

        lines = rows + [
            "",
            f"{entry[0]},{entry[1]}",
            f"{exit_cell[0]},{exit_cell[1]}",
            path,
        ]

        content = "\n".join(lines) + "\n"
        Path(output_file).write_text(content, encoding="utf-8")

    def validate_corridor_width(self) -> None:
        """Reject fully open 3x3 areas in the maze."""

        if self.width < 3 or self.height < 3:
            return

        for y in range(self.height - 2):
            for x in range(self.width - 2):
                open_passages = 0

                for row in range(y, y + 3):
                    for col in range(x, x + 2):
                        if not self.grid[row][col].east:
                            open_passages += 1

                for row in range(y, y + 2):
                    for col in range(x, x + 3):
                        if not self.grid[row][col].south:
                            open_passages += 1

                if open_passages == 12:
                    raise ValueError("Maze contains a fully open 3x3 area.")

    def _get_42_pattern(self) -> set[tuple[int, int]]:
        """Return the coordinates of cells forming the 42 pattern."""

        pattern: list[str] = [
            "#...#.#####",
            "#...#.....#",
            "#####.#####",
            "....#.#....",
            "....#.#####",
        ]

        pattern_height = len(pattern)
        pattern_width = len(pattern[0])

        # Keep at least one free cell around the pattern.
        if (
            self.width < pattern_width + 2
            or self.height < pattern_height + 2
        ):
            print("Error: Maze is too small for the 42 pattern.")
            return set()

        start_x = (self.width - pattern_width) // 2
        start_y = (self.height - pattern_height) // 2

        pattern_cells: set[tuple[int, int]] = set()

        for y, row in enumerate(pattern):
            for x, character in enumerate(row):
                if character == "#":
                    pattern_cells.add((start_x + x, start_y + y))

        return pattern_cells

    def _create_grid(self) -> list[list[Cell]]:
        """Create a grid where every cell starts with four closed walls."""

        grid: list[list[Cell]] = []

        for _ in range(self.height):
            row: list[Cell] = []
            for _ in range(self.width):
                row.append(Cell())

            grid.append(row)

        return grid

    def render_ascii(
            self,
            entry: tuple[int, int],
            exit_cell: tuple[int, int],
            path: str = "",
            wall_color: str = "\033[37m",
    ) -> str:
        """Render the maze as an ASCII representation."""

        reset_color = "\033[0m"
        pattern_color = "\033[36m"

        pattern_cells = self.pattern_cells

        def is_pattern_cell(x: int, y: int) -> bool:
            return (x, y) in pattern_cells

        def horizontal_color(x: int, y: int) -> str:
            """Return the color of a horizontal wall segment."""
            if (
                is_pattern_cell(x, y - 1)
                or is_pattern_cell(x, y)
            ):
                return pattern_color
            return wall_color

        def vertical_color(x: int, y: int) -> str:
            """Return the color of a vertical wall segment."""
            if (
                is_pattern_cell(x - 1, y)
                or is_pattern_cell(x, y)
            ):
                return pattern_color
            return wall_color

        def junction_color(x: int, y: int) -> str:
            """Return the color of a wall junction."""
            if (
                is_pattern_cell(x - 1, y - 1)
                or is_pattern_cell(x, y - 1)
                or is_pattern_cell(x - 1, y)
                or is_pattern_cell(x, y)
            ):
                return pattern_color
            return wall_color

        path_cells: set[tuple[int, int]] = set()
        x, y = entry
        path_cells.add(entry)

        directions = {
            "N": (0, -1),
            "E": (1, 0),
            "S": (0, 1),
            "W": (-1, 0),
        }

        for direction in path:
            dx, dy = directions[direction]
            x += dx
            y += dy
            path_cells.add((x, y))

        lines: list[str] = []

        for y in range(self.height):
            top = ""
            middle = ""

            for x in range(self.width):
                cell = self.grid[y][x]

                # Top wall junction
                color = junction_color(x, y)
                top += f"{color}+{reset_color}"

                # North wall
                color = horizontal_color(x, y)

                if cell.north:
                    top += f"{color}---{reset_color}"
                else:
                    top += "   "

                # West wall
                color = vertical_color(x, y)

                if cell.west:
                    middle += f"{color}|{reset_color}"
                else:
                    middle += " "

                # Cell marker
                if (x, y) == entry:
                    marker = "E"
                elif (x, y) == exit_cell:
                    marker = "X"
                elif (x, y) in path_cells:
                    marker = "."
                else:
                    marker = " "

                middle += f" {marker} "

            # Right-side junction
            color = junction_color(self.width, y)
            top += f"{color}+{reset_color}"

            # Right-side vertical wall
            color = vertical_color(self.width, y)
            middle += f"{color}|{reset_color}"

            lines.append(top)
            lines.append(middle)

        # Bottom border
        bottom = ""

        for x in range(self.width):
            # Bottom junction
            color = junction_color(x, self.height)
            bottom += f"{color}+{reset_color}"

            # South wall
            color = horizontal_color(x, self.height)

            cell = self.grid[self.height - 1][x]

            if cell.south:
                bottom += f"{color}---{reset_color}"
            else:
                bottom += "   "

        # Bottom-right junction
        color = junction_color(self.width, self.height)
        bottom += f"{color}+{reset_color}"

        lines.append(bottom)

        return "\n".join(lines)
