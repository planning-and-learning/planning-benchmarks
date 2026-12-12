# map_analyzer (temporal/ipc)

Roads are built and removed on a junction grid so that cars of different speeds get from their garages to their destinations.

## Source

- **Domain:** Map Analyzer, Mauro Vallati, IPC 2014 temporal satisficing track
- **Generator:** reconstruction from the IPC tasks (no generator was published); they follow `pddl-generators/citycar/generator.py` (see `classical/ipc/citycar`) with only straight connections, distances and speeds
- **Reference tasks:** `data/temporal/ipc2014/map-analyzer-temporal-satisficing`

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_rows`, `num_columns` | junction grid | 3×3 (tasks 1–3), 5×5 (tasks 4–20) |
| `num_cars` | cars | 2–5 |
| `num_garages` | garages | 2–3 |

## Distribution

### Objects
`junction<row>-<column>`, `car0..`, `garage0..`, `road0..road<rows+1>`.

### Initial state
- `build-time` 5, `remove-time` 3, `arrived-time` 1, `start-time` 1.
- Each car has speed uniform in 1..15.
- All `num_rows + 2` roads `available`; every junction `clear`.
- Horizontal and vertical neighbours `connected` both ways, with a symmetric distance uniform in 1..100.
- Each garage at a uniform junction of row 0; each car `starting` in a uniform garage.

### Goal
Each car `arrived` at a uniform junction of the last row.

### Other
Metric `minimize (total-time)`. Name `citycar-<rows>-<columns>-<cars>` (as in the IPC tasks).

## Comparison with reference tasks

All 20 tasks regenerated at their sizes, 10 seeds each:

| aspect | reference tasks | this generator |
|---|---|---|
| mean car speed | 8.3 | 7.9 |
| mean distance | 51.2 | 48.5 |
| distinct garage junctions / garages | 0.84 | 0.84 |

**Deviations:** none known; speed and distance ranges are read off the tasks (observed 1–15 and 1–100).
