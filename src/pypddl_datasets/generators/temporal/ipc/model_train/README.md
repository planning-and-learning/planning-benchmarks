# model_train (temporal/ipc)

Trains of different lengths move along track segments joined by switches to reach their goal tracks.

## Source

- **Domain:** Model Train, IPC 2008 temporal satisficing track, numeric fluents (`model-train-time-metric`)
- **Generator:** reconstruction from the IPC tasks (no generator was published), after the layouts of IBM-Labs/generalized-temporal-planning-benchmark `model-train/generator.py` (MIT); Python code in `generator.py`
- **Reference tasks:** `data/temporal/ipc2008/model-train-temporal-satisficing-numeric-fluents`

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_tracks` | parallel tracks (even) | `loop`: 2–8; `crossover`: 2–10 |
| `num_trains` | trains | 2–8, at most `num_tracks` |
| `layout` | `loop` (IPC p01–p14) or `crossover` (p15–p30) | 14 loop, 16 crossover |

## Distribution

### Objects
`loop`: segments `seg-hor1..n`, `seg-left1..n-1`, `seg-right1..n-1`, `seg-goal`, switches `sw-left1..n`, `sw-right1..n`. `crossover`: segments `seg-hor<k>a/b`, `seg-left*`, `seg-right*`, `seg-hor-back`, switches `sw-left*`, `sw-right*` and one crossover switch `sw<2j-1><2j>` per track pair. Trains `train<k>` named after their start track.

### Initial state
- Static topology (`switch-has-entrance`/`-exit`), segment lengths (`loop`: tracks 100, connectors 20, `seg-goal` 41 + 21·(n-1); `crossover`: halves 50, connectors 20, `seg-hor-back` 123) and the initial switch settings, as in the IPC tasks; every switch available.
- Trains on `num_trains` uniformly drawn tracks (`crossover`: the a-half), head at the segment's end, tail at head minus train length; idle, first and last in their segments; the other segments empty.
- Train lengths uniform in 10..100 (`loop`) or 6..50 (`crossover`).

### Goal
- `loop`: every train has visited `seg-goal` and is back (head and tail) on its own track.
- `crossover`: every train (head and tail) on a uniformly drawn half of another track, the goal tracks pairwise different: its crossover partner with probability 0.6 if still free, else with probability 1/2 a free track at distance at most 2, else any free track (trains in random order, redrawn if the last one is left with its own track).

### Other
`(:metric minimize (total-time))`; problem name `model-train-time-metric-<layout>-<tracks>-<trains>`.

## Comparison with reference tasks

All 30 IPC tasks regenerated at their layout, tracks and trains, 10 seeds each:

| aspect | reference tasks | this generator |
|---|---|---|
| segments, switches, lengths, topology, initial switch settings | per task | identical in all 30 tasks |
| train length (`loop` / `crossover`) | 54.2 / 29.8 | 53.2 / 27.0 |
| `crossover` goals on the partner track | 0.62 | 0.55 |
| `crossover` goals on another track at distance ≤ 2 | 0.21 | 0.29 |
| `crossover` goals in a b-half | 0.42 | 0.45 |

**Deviations:**
- The IPC files carry `[VIZ]` drawing comments, which are not generated.
- The rule behind the IPC `crossover` goals is not recoverable; the rule above imitates its frequencies. Solvability is not checked (no planner is known to solve the IPC tasks either).
