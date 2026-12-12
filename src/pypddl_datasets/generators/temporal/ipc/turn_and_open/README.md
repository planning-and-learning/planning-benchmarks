# turn_and_open (temporal/ipc)

Two-gripper robots turn doorknobs and open doors to carry balls along a corridor of rooms.

## Source

- **Domain:** Turn and Open, IPC 2011 and 2014 temporal satisficing tracks (both years use the same domain file)
- **Generator:** reconstruction from the IPC tasks (no generator was published)
- **Reference tasks:** `data/temporal/ipc2011/turn-and-open-temporal-satisficing`, `data/temporal/ipc2014/turn-and-open-temporal-satisficing`

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_robots` | robots | IPC 2011: 2–4; IPC 2014: 2–5 |
| `num_rooms` | rooms | IPC 2011: 8–12; IPC 2014: 8–14 |
| `num_balls` | balls | IPC 2011: 10–48; IPC 2014: 10–60 |

## Distribution

### Objects
`robot1..`, grippers `rgripper<r> lgripper<r>` per robot, `room1..`, `door1..door<rooms-1>`, `ball1..` (type `object`).

### Initial state
- Rooms form a corridor: `door<i>` connects `room<i>` and `room<i+1>` both ways; every door `closed`.
- Each robot in a uniform room with both grippers `free`.
- Each ball in a uniform room.

### Goal
Each ball in a uniform room (may equal its start).

### Other
Metric `minimize (total-time)`. Name `turnandopen-<robots>-<rooms>-<balls>`.

## Comparison with reference tasks

All 40 tasks regenerated at their sizes, 10 seeds each:

| aspect | reference tasks | this generator |
|---|---|---|
| balls whose goal room is the start room | 0.099 | 0.101 |
| distinct robot rooms / robots | 0.923 | 0.938 |

**Deviations:** none known.
