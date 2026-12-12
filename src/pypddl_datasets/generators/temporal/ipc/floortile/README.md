# floortile (temporal/ipc)

Robots with white and black paint move on a grid of tiles (moving up takes 3, other moves 1, painting 2, changing colour 5) and paint it in a checkerboard pattern.

## Source

- **Domain:** Tomas de la Rosa, IPC 2011 temporal track (`floor-tile`), reused unchanged in IPC 2014
- **Generator:** wrapper of `classical/ipc/floortile` (port of pddl-generators `floortile/floortile-generator.py` by Tomas de la Rosa, MIT); drops `total-cost`, minimises `total-time`
- **Reference tasks:** `data/temporal/ipc2011/floor-tile-temporal-satisficing`, `data/temporal/ipc2014/floor-tile-temporal-satisficing` (identical domain files)

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_rows` | rows to paint; the grid has one extra row 0 | IPC 2011: 3–5; IPC 2014: 4–5 |
| `num_columns` | columns | IPC 2011: 3–5; IPC 2014: 4–5 (square grids) |
| `num_robots` | robots, at most `num_columns` | IPC 2011: 2–3 (3×3×2, 4×4×2, 4×4×3, 5×5×3); IPC 2014: 2–3 (4×4 and 5×5, each with 2 and 3) |

## Distribution

### Objects
Tiles `tile_<row>-<col>` for rows 0..`num_rows` and columns 1..`num_columns`, robots `robot1..`, colors `white` and `black`.

### Initial state
- Each robot starts in a uniform row (0..`num_rows`) and in a column no other robot starts in.
- Odd-numbered robots hold white, even-numbered black; both colors `available-color`.
- Every tile not under a robot is `clear`; `up`, `down`, `left`, `right` define the grid.

### Goal
Every tile in rows 1..`num_rows` is `painted` in checkerboard colors: white where `row + col` is even.

### Other
`(:metric minimize (total-time))`. Problem name `floortile-r<rows>-c<cols>-rob<robots>`. No solvability check (none upstream); painted tiles block movement, so dead ends are possible.

## Comparison with reference tasks

Each reference task regenerated at its rows, columns and robots, 10 seeds each:

| aspect | reference 2011 | generator | reference 2014 | generator |
|---|---|---|---|---|
| robots in distinct columns, alternating colors, checkerboard goal | 20/20 | always | 20/20 | always |
| mean relative start row (row / rows) | 0.54 | 0.52 | 0.49 | 0.52 |
| robot starts in row 0 | 0.13 | 0.17 | 0.14 | 0.16 |
| robot starts in the last row | 0.21 | 0.20 | 0.16 | 0.19 |

**Deviations:** problem names differ (IPC: `pfile0`…, `p1`…). Start rows are otherwise within sampling noise.
