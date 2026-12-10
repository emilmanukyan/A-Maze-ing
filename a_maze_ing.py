import sys
from config import load_config
from mazegen.generator import MazeGenerator


def main() -> int:
    """Load configuration and generate the requested maze."""

    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt")
        return 1

    try:
        config = load_config(sys.argv[1])

        maze = MazeGenerator(
            config.width,
            config.height,
            config.seed,
        )

        if config.perfect:
            maze.generate()
            maze.validate_perfect_maze()
            mode = "perfect"
        else:
            maze.generate_non_perfect()
            maze.validate_corridor_width()
            mode = "non-perfect"

        maze.validate_entry_exit(
            config.entry,
            config.exit,
        )

        maze.write_output(
            config.output_file,
            config.entry,
            config.exit,
        )

        solution = maze.find_path(
            config.entry,
            config.exit,
        )

        show_path = True
        wall_colors = [
            "\033[37m",  # White
            "\033[31m",  # Red
            "\033[32m",  # Green
            "\033[33m",  # Yellow
            "\033[34m",  # Blue
            "\033[35m",  # Magenta
            "\033[36m",  # Cyan
        ]
        wall_color_index = 0

        while True:
            if show_path:
                path_to_display = solution
            else:
                path_to_display = ""

            print(
                maze.render_ascii(
                    config.entry,
                    config.exit,
                    path_to_display,
                    wall_colors[wall_color_index],
                )
            )

            print()
            print("[P] Show/Hide path")
            print("[R] Regenerate maze")
            print("[C] Change wall color")
            print("[Q] Quit")

            choice = input("Choose an option: ").strip().lower()

            if choice == "p":
                print("\033[2J\033[H", end="\n", flush=True)
                show_path = not show_path
            elif choice == "r":
                print("\033[2J\033[H", end="", flush=True)
                if config.perfect:
                    maze.generate()
                    maze.validate_perfect_maze()
                else:
                    maze.generate_non_perfect()
                    maze.validate_corridor_width()

                maze.validate_entry_exit(
                    config.entry,
                    config.exit,
                )

                maze.write_output(
                    config.output_file,
                    config.entry,
                    config.exit,
                )

                solution = maze.find_path(
                    config.entry,
                    config.exit,
                )

                show_path = True

                print("Generated a new maze.")

            elif choice == "c":
                print("\033[2J\033[H", end="\n", flush=True)
                wall_color_index = (
                    wall_color_index + 1
                ) % len(wall_colors)
            elif choice == "q":
                break
            else:
                print("Invalid option. Choose P, R, C or Q.")

        print(
            f"Generated {mode} maze "
            f"({config.width}x{config.height})."
        )

        return 0

    except (ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
