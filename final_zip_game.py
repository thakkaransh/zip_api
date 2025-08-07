import random
import json
from typing import List, Tuple, Optional, Dict

def generate_flat_index(row: int, col: int, cols: int) -> int:
    return row * cols + col + 1

def is_adjacent(a: Tuple[int, int], b: Tuple[int, int]) -> bool:
    return (abs(a[0] - b[0]) == 1 and a[1] == b[1]) or (abs(a[1] - b[1]) == 1 and a[0] == b[0])

def generate_random_path(rows: int, cols: int, seed: Optional[int] = None) -> List[Tuple[int, int]]:
    if seed is not None:
        random.seed(seed)

    start = (random.randint(0, rows - 1), random.randint(0, cols - 1))
    visited = set([start])
    path = [start]

    def dfs(cell):
        if len(path) == rows * cols:
            return True
        directions = [(-1,0), (1,0), (0,-1), (0,1)]
        random.shuffle(directions)
        for dr, dc in directions:
            nr, nc = cell[0] + dr, cell[1] + dc
            if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in visited:
                visited.add((nr, nc))
                path.append((nr, nc))
                if dfs((nr, nc)):
                    return True
                visited.remove((nr, nc))
                path.pop()
        return False

    dfs(start)
    return path

def generate_numbered_cells(path: List[Tuple[int, int]], num_numbers: int, cols: int) -> List[dict]:
    step = len(path) // (num_numbers - 1)
    indices = [i * step for i in range(num_numbers - 1)] + [len(path) - 1]
    return [
        {
            "BoxNumber": generate_flat_index(path[i][0], path[i][1], cols),
            "ConnectNumber": j + 1
        }
        for j, i in enumerate(indices)
    ]

def generate_wall_lines(path: List[Tuple[int, int]], rows: int, cols: int, wall_density: float = 0.05) -> List[Dict]:
    total_walls = int(wall_density * rows * cols)
    path_edges = set(zip(path, path[1:]))
    wall_directions = {}

    def add_wall(a: Tuple[int, int], b: Tuple[int, int]):
        r1, c1 = a
        r2, c2 = b
        idx = generate_flat_index(r1, c1, cols)

        if idx not in wall_directions:
            wall_directions[idx] = {"BoxNumber": idx, "A": False, "B": False, "C": False, "D": False}

        if r2 == r1 and c2 == c1 - 1:  # Left
            wall_directions[idx]["A"] = True
        elif r2 == r1 - 1 and c2 == c1:  # Top
            wall_directions[idx]["B"] = True
        elif r2 == r1 and c2 == c1 + 1:  # Right
            wall_directions[idx]["C"] = True
        elif r2 == r1 + 1 and c2 == c1:  # Bottom
            wall_directions[idx]["D"] = True

    all_cells = [(r, c) for r in range(rows) for c in range(cols)]
    possible_edges = [
        (a, b) for a in all_cells for b in [(a[0], a[1]+1), (a[0]+1, a[1])]
        if 0 <= b[0] < rows and 0 <= b[1] < cols and (a, b) not in path_edges and (b, a) not in path_edges
    ]
    random.shuffle(possible_edges)

    count = 0
    while count < total_walls and possible_edges:
        a, b = possible_edges.pop()
        add_wall(a, b)
        add_wall(b, a)
        count += 1

    return list(wall_directions.values())

def generate_zip_stage(
    rows: int = 6,
    cols: int = 6,
    difficulty: str = 'E',
    stage_id: int = 1,
    level: int = 1,
    num_points: int = 8,
    seed: Optional[int] = None
) -> dict:
    if seed is not None:
        random.seed(seed)

    difficulty_settings = {
        'E': {'fastest_time': 10, 'avg_time': 10, 'wall_density': 0.05},
        'M': {'fastest_time': 15, 'avg_time': 20, 'wall_density': 0.12},
        'H': {'fastest_time': 20, 'avg_time': 30, 'wall_density': 0.2}
    }

    if difficulty not in difficulty_settings:
        raise ValueError("Invalid difficulty. Use 'E', 'M', or 'H'.")

    config = difficulty_settings[difficulty]
    path = generate_random_path(rows, cols, seed)
    game_sequence = [generate_flat_index(r, c, cols) for r, c in path]
    numbered_cells = generate_numbered_cells(path, num_points, cols)
    lines = generate_wall_lines(path, rows, cols, config['wall_density'])
    hint_1, hint_2 = numbered_cells[0]["ConnectNumber"], numbered_cells[1]["ConnectNumber"]

    return {
        "Action": 1,
        "Id": stage_id,
        "Lavel": level,
        "Difficulty": difficulty,
        "FastestFinishedTime": config["fastest_time"],
        "AvgFinishedTime": config["avg_time"],
        "TotalRows": rows,
        "Hint": f"{hint_1},{hint_2}",
        "HintArr": [hint_1, hint_2],
        "Lines": lines,
        "GameWinSequence": game_sequence,
        "Number": numbered_cells,
        "ResponseCode": 200,
        "ResponseMessage": "Success"
    }

def save_stage_as_json(stage_data: dict, filename: str = "generated_stage.json") -> None:
    with open(filename, "w") as f:
        json.dump(stage_data, f, indent=2)
    print(f"✅ Stage saved to: {filename}")

