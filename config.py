from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class MazeConfig:
    """store all maze configuration settings."""

    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str
    perfect: bool
    seed: int


def parse_coordinates(value: str, key: str) -> tuple[int, int]:
    """Convert coordinates such as '0, 0' into tuple"""

    parts = value.split(",")

    if len(parts) != 2:
        raise ValueError(f"{key} must contain exactly two coordinates.")

    try:
        x = int(parts[0].strip())
        y = int(parts[1].strip())
    except ValueError as exc:
        raise ValueError(f"{key} coordinates must be integers.") from exc

    return x, y


def load_config(path: str) -> MazeConfig:
    """read, parse and validate the maze configuration"""

    values: dict[str, str] = {}

    try:
        with Path(path).open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                line = line.strip()

                if not line or line.startswith("#"):
                    continue

                if "=" not in line:
                    raise ValueError(f"Invalid syntax on line {line_number}.")

                key, value = line.split("=", 1)

                key = key.strip().upper()
                value = value.strip()

                if key in values:
                    raise ValueError(f"Duplicate configuration key: {key}")
                values[key] = value

    except OSError as exc:
        raise ValueError(f"Cannot read configuration file: {path}") from exc

    required = {
        "WIDTH",
        "HEIGHT",
        "ENTRY",
        "EXIT",
        "OUTPUT_FILE",
        "PERFECT",
    }

    missing = required - values.keys()
    if missing:
        raise ValueError(
            f"Missing configuration keys: {', '.join(sorted(missing))}"
        )

    allowed = required | {"SEED"}
    unknown = values.keys() - allowed

    if unknown:
        raise ValueError(
            f"Unknown configuration keys: {', '.join(sorted(unknown))}"
        )

    try:
        width = int(values["WIDTH"])
        height = int(values["HEIGHT"])
        seed = int(values.get("SEED", "42"))
    except ValueError as exc:
        raise ValueError("WIDTH, HEIGHT and SEED must be integers") from exc

    if width < 1 or height < 1 or width * height < 2:
        raise ValueError("Maze dimensions must contain at least two cells.")

    entry = parse_coordinates(values["ENTRY"], "ENTRY")
    exit_cell = parse_coordinates(values["EXIT"], "EXIT")

    for name, coordinates in (("ENTRY", entry), ("EXIT", exit_cell)):
        x, y = coordinates

        if not (0 <= x < width and 0 <= y < height):
            raise ValueError(f"{name} coordinates are outside the maze.")

    if entry == exit_cell:
        raise ValueError("ENTRY and EXIT must be different.")

    perfect_value = values["PERFECT"].lower()
    if perfect_value not in {"true", "false"}:
        raise ValueError("PERFECT must be True or False.")

    output_file = values["OUTPUT_FILE"]
    if not output_file:
        raise ValueError("OUTPUT_FILE cannot be empty.")

    return MazeConfig(
        width=width,
        height=height,
        entry=entry,
        exit=exit_cell,
        output_file=output_file,
        perfect=perfect_value == "true",
        seed=seed,
    )
