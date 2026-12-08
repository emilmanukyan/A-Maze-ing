*This project has been created as part of the 42 curriculum by emanukya.*

# A-Maze-ing

## Description

A-Maze-ing is a Python project that generates and solves mazes.

The program generates mazes based on a configuration file. It supports both perfect and non-perfect mazes, finds the shortest path between an entry and an exit, and displays the generated maze in the terminal.

The project also includes interactive visualization and a reusable Python package called `mazegen`, which can be installed and imported into other Python projects.

### Features

- Generate perfect and non-perfect mazes.
- Generate mazes using Depth-First Search (DFS) with backtracking.
- Find the shortest path using Breadth-First Search (BFS).
- Configure maze dimensions, entry, exit, output file, and random seed.
- Validate generated mazes.
- Display mazes in the terminal.
- Interact with the maze using keyboard controls.
- Generate reproducible mazes using a random seed.
- Include a visual representation of the number 42.
- Provide a reusable and installable Python package.

## Instructions

### Requirements

- Python 3.10 or newer.
- pip.
- Linux or another environment capable of running Python.

### Installation

Clone the repository:

```bash
git clone <https://github.com/emilmanukyan/A-Maze-ing.git>
```

Navigate to the project directory:

```bash
cd amazing
```

Install the development tools:

```bash
make install
```

### Running the project

Run the program using the configuration file:

```bash
make run
```

Alternatively, run it directly:

```bash
python3 a_maze_ing.py config.txt
```

### Debugging

Run the application with Python's debugger:

```bash
make debug
```

### Code quality checks

Run Flake8 and mypy:

```bash
make lint
```

### Cleaning

Remove generated cache files and temporary build directories:

```bash
make clean
```

### Interactive Controls

| Key | Action |
|---|---|
| `P` | Show or hide the solution path |
| `R` | Generate a new maze |
| `C` | Change wall color |
| `Q` | Quit the program |

## Configuration File

The program uses a configuration file named `config.txt`.

Example:

```text
WIDTH=15
HEIGHT=15
ENTRY=0,0
EXIT=14,14
OUTPUT_FILE=maze.txt
PERFECT=False
SEED=42
```

### Configuration Parameters

| Parameter | Description |
|---|---|
| `WIDTH` | Width of the maze |
| `HEIGHT` | Height of the maze |
| `ENTRY` | Starting coordinates of the maze |
| `EXIT` | Destination coordinates of the maze |
| `OUTPUT_FILE` | File where the generated maze is saved |
| `PERFECT` | Determines whether to generate a perfect maze |
| `SEED` | Random seed used for reproducible generation |

`SEED` is optional. If it is not specified, the program uses `42` by default.

### Perfect Maze

A perfect maze has the following properties:

- Every cell is reachable from every other cell.
- There is exactly one path between any two cells.
- There are no loops.

Set `PERFECT=True` in the configuration file to generate a perfect maze.

### Non-Perfect Maze

A non-perfect maze contains additional passages and loops. The generation process also reduces dead ends, creating a more open maze.

Set `PERFECT=False` to generate a non-perfect maze.

## Algorithm and Design

Before choosing the maze-generation algorithm, I researched and compared different approaches with the help of AI. After considering the alternatives, I selected Depth-First Search (DFS) with backtracking.

### Maze Generation — DFS with Backtracking

Depth-First Search explores the maze by moving from the current cell to an unvisited neighboring cell.

The algorithm works as follows:

1. Start from the entry cell.
2. Mark the current cell as visited.
3. Choose a random unvisited neighboring cell.
4. Open the wall between the current cell and the selected neighbor.
5. Move to that neighbor and repeat the process.
6. If there are no unvisited neighbors, backtrack to the previous cell.
7. Continue until all reachable cells have been visited.

This approach creates a spanning tree. Every cell is connected, and there is exactly one path between any two cells. Therefore, it is suitable for generating perfect mazes.

The implementation uses an iterative backtracking approach instead of recursive function calls.

### Shortest Path — BFS

Breadth-First Search is used to find the shortest path between the entry and exit.

BFS explores neighboring cells level by level. Since every movement between adjacent cells has the same cost, BFS guarantees the shortest path.

Dijkstra's algorithm is unnecessary because all movements have equal cost.

### Non-Perfect Maze Generation

To generate a non-perfect maze, the program opens additional passages after the initial maze has been generated.

These passages introduce loops and reduce dead ends.

### Maze Validation

The project includes validation checks to ensure that generated mazes follow the required rules.

The validation checks include:

- Checking external borders.
- Checking connectivity.
- Checking whether the exit is reachable.
- Checking that a perfect maze contains no loops.
- Checking wall consistency between neighboring cells.
- Checking corridor-width constraints.

## Reusable Module — mazegen

The project includes a reusable Python package named `mazegen`.

It contains the `MazeGenerator` class, which allows other Python programs to generate mazes without running the main application.

### Package Structure

```text
mazegen/
├── __init__.py
└── generator.py
```

### Building the Package

The package is configured through `pyproject.toml`.

Install the build tool:

```bash
python3 -m pip install build
```

Build the package:

```bash
python3 -m build --outdir .
```

This generates two distribution files in the project root:

- `mazegen-1.0.0.tar.gz`
- `mazegen-1.0.0-py3-none-any.whl`

### Installing the Package

Install using the wheel distribution:

```bash
python3 -m pip install mazegen-1.0.0-py3-none-any.whl
```

Alternatively, install using the source distribution:

```bash
python3 -m pip install mazegen-1.0.0.tar.gz
```

### Using the Module

Import the `MazeGenerator` class:

```python
from mazegen import MazeGenerator
```

Create a maze generator:

```python
maze = MazeGenerator(15, 15, 42)
```

Generate a perfect maze:

```python
maze.generate()
```

Find a path between the entry and exit:

```python
solution = maze.find_path((0, 0), (14, 14))
```

Access the generated maze structure:

```python
print(maze.grid)
```

### Main Methods and Attributes

| Method / Attribute | Description |
|---|---|
| `MazeGenerator(width, height, seed)` | Creates a maze generator |
| `generate()` | Generates a perfect maze |
| `generate_non_perfect()` | Generates a non-perfect maze |
| `find_path(start, end)` | Finds a shortest path using BFS |
| `grid` | Provides access to the generated maze structure |
| `width` | Returns the maze width |
| `height` | Returns the maze height |

## Resources

### Documentation and References

- [Python Official Documentation](https://docs.python.org/3/)
- [Python Data Structures](https://docs.python.org/3/tutorial/datastructures.html)
- [Python Packaging User Guide](https://packaging.python.org/)
- [Setuptools Documentation](https://setuptools.pypa.io/)
- [Depth-First Search](https://en.wikipedia.org/wiki/Depth-first_search)
- [Breadth-First Search](https://en.wikipedia.org/wiki/Breadth-first_search)

### AI Usage

AI tools were used as learning and development aids throughout the project.

They helped with:

- Researching and comparing maze-generation algorithms.
- Understanding DFS, BFS, and backtracking.
- Explaining Python concepts and implementation decisions.
- Debugging and identifying potential issues.
- Reviewing code structure and improving readability.
- Understanding Python packaging and reusable modules.
- Preparing project documentation.

AI suggestions were reviewed, adapted, implemented, and tested. The goal was not only to complete the project but also to understand the algorithms and technical decisions behind the implementation.

## Team and Project Management

### Team

This project was developed individually by `emanukya`.

I was responsible for all aspects of the project, including:

- Researching and selecting algorithms.
- Designing and implementing the maze generator.
- Implementing pathfinding and maze validation.
- Developing terminal visualization and user interaction.
- Creating the reusable `mazegen` package.
- Testing, debugging, and writing documentation.

### Planning and Development

The project was developed step by step.

I first researched and compared different maze-generation approaches before selecting DFS with backtracking. Then I implemented maze generation and BFS pathfinding, followed by validation, visualization, and interactive features.

After completing the main application, I focused on making the generator reusable by creating a separate Python package and building its distribution files.

### What Worked Well

- Choosing algorithms that fit the project requirements.
- Separating maze generation from the main application.
- Testing perfect and non-perfect maze generation.
- Using a random seed to reproduce results.
- Building and testing the reusable package independently.

### What Could Be Improved

- Add more automated unit tests.
- Improve the visualization and user interface.
- Support additional maze-generation algorithms.
- Add more configuration options.

### Tools

- Python — implementation.
- Linux Terminal — running and testing the project.
- Git and GitHub — version control and project repository.
- AI tools — research, learning, debugging, and documentation.

## License

This project is licensed under the MIT License. See [LICENSE.md](LICENSE.md) for details.
