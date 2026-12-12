# pegsol (temporal/ipc)

Peg Solitaire on the 33-hole English board with durative jumps of duration 1, until a single peg remains on the centre.

## Source

- **Domain:** IPC 2008 temporal Peg Solitaire (`pegsolitaire-temporal`, authors not named in the sources), reused unchanged in IPC 2011
- **Generator:** wrapper of `classical/ipc/pegsol` (random solvable end-game positions; upstream pddl-generators `pegsol/generator.rb` only converts the fixed Solipeg 2.2 puzzle library); drops `total-cost` and `move-ended`, minimises `total-time`
- **Reference tasks:** `data/temporal/ipc2008/peg-solitaire-temporal-satisficing-strips`, `data/temporal/ipc2011/peg-solitaire-temporal-satisficing` (identical domain files)

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_pegs` | pegs in the initial position, 1–32 | IPC 2008: 5–32 (mean 15.4); IPC 2011: 9–32 (mean 16.0) |

## Distribution

### Objects
The 33 cells `pos-<row>-<col>` of the English cross board, typed `location`; independent of the parameters.

### Initial state
The 76 `in-line` triples, `occupied` for the pegs, `free` for the other cells. The position is drawn by playing `num_pegs − 1` reverse jumps from a single peg on the centre (see `classical/ipc/pegsol`); with 32 pegs the hole is uniform over the five cells whose game can end on the centre.

### Goal
`(occupied pos-3-3)` and `free` for the other 32 cells.

### Other
`(:metric minimize (total-time))`, no action costs. Problem name `pegsolitaire-sequential-<n>pegs` (kept from the classical generator). Every task is solvable by construction.

## Comparison with reference tasks

Each reference task regenerated at its peg count, 10 seeds each:

| aspect | reference 2008 | generator | reference 2011 | generator |
|---|---|---|---|---|
| mean Manhattan distance of a peg to the centre | 2.27 | 2.35 | 2.37 | 2.37 |
| fraction of pegs on the arms (outside the central 3×3) | 0.61 | 0.67 | 0.64 | 0.68 |
| orthogonally adjacent peg pairs per peg | 0.92 | 0.91 | 0.92 | 0.92 |

**Deviations:**
- The IPC tasks are hand-designed puzzles from a fixed library; generated positions are random solvable end games, slightly more spread onto the arms. A few library puzzles say they need diagonal moves, which the domain does not have; generated tasks are all solvable orthogonally.
- IPC files carry the Solipeg GPL notice and the puzzle name as comments; generated tasks have none.
