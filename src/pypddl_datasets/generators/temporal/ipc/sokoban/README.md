# sokoban (temporal/ipc)

Several players push stones (never pull) onto goal cells of a square ("multiban") or hexagonal ("hexoban") grid; every move and push takes 1 time unit.

## Source

- **Domain:** IPC 2008 temporal Sokoban (`sokoban-temporal`), reused unchanged in IPC 2011
- **Generator:** wrapper of `classical/ipc/sokoban` (random solvable levels in the encoding of pddl-generators `sokoban/build-problems.py`, multi-player and hex modes); drops `total-cost`, minimises `total-time`. The IPC levels are hand-made; no published generator exists for them
- **Reference tasks:** `data/temporal/ipc2008/sokoban-temporal-satisficing-strips` (15 hexoban, 15 multiban levels), `data/temporal/ipc2011/sokoban-temporal-satisficing` (20 of those 30 levels; identical domain file)

## Parameters

| parameter | meaning | reference range (hex / square) |
|---|---|---|
| `width`, `height` | bounding box of the level including walls (hex: columns counted as in the `pos-<col>-<row>` names) | width 12–22 / 6–19, height 6–12 / 6–11 |
| `num_floor` | connected floor cells | 10–32 / 12–70 |
| `num_stones` | stones = goals | 4–12 / 3–15 |
| `num_players` | players; all of them pull during scrambling | 2–18 / 2–20 |
| `grid` | `square` or `hex` | 15 hex, 15 square (IPC 2011: 8 hex, 12 square) |
| `num_pulls` | reverse pushes used to scramble (default 20 · `num_stones`) | – |

## Distribution

### Objects
Players `player-01 …`, stones `stone-01 …`, a location `pos-<col>-<row>` for every cell of the box (hex: cells with column + row even), directions `dir-up dir-down dir-left dir-right` (hex: `dir-east dir-west dir-northeast dir-northwest dir-southeast dir-southwest`).

### Initial state
- Floor: a connected region of `num_floor` cells grown from a random cell; non-floor cells touching it are walls, the rest is outside space.
- Goals: `num_stones` floor cells a stone can be pulled away from. Players start on random free non-goal floor cells; stones start on the goals and are scrambled by random pulls, each made by a random player that can pull (walking only through free floor).
- Facts: `is-goal`/`is-nongoal` for every location, `clear` for every non-wall cell without player or stone, `move-dir` between adjacent non-wall cells, `at` for players and stones, `at-goal` for stones starting on a goal.

### Goal
`at-goal` for every stone.

### Other
`(:metric minimize (total-time))`. Problem name `sokoban-…`/`hexoban-…` with the size; the ASCII level is a comment, as in the IPC files. Every task is solvable by construction (reversing the scramble).

## Comparison with reference tasks

Each IPC 2008 level regenerated at its box, floor cells, stones, players and grid, 5 seeds each (hex / square):

| aspect | reference tasks | this generator |
|---|---|---|
| width, mean | 16.3 / 9.9 | 17.5 / 9.7 |
| height, mean | 8.1 / 8.2 | 7.8 / 8.1 |
| walls, mean | 28.0 / 38.5 | 31.0 / 38.4 |
| `move-dir` facts, mean | 108.3 / 104.9 | 98.9 / 101.0 |
| stones starting on a goal | 38 % / 34 % | 53 % / 36 % |
| players starting on a goal | 39 % / 27 % | 9 % / 14 % |

**Deviations:**
- Levels are random, not hand-designed: puzzle quality and plan length are not controlled.
- The designed levels park players on goal cells deliberately; here that only happens when a scramble leaves a player there (9–14 % vs 27–39 %). Hex levels keep more stones on goals (53 % vs 38 %).
