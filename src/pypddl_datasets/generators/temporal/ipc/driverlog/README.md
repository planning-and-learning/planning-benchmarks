# driverlog (temporal/ipc)

Drivers walk along foot paths and drive trucks along roads to deliver packages, minimising time.

## Source

- **Domain:** Driverlog, IPC 2002 temporal track (Derek Long and Maria Fox): `domain.pddl` for "time" (walking and driving times as fluents), `domain_simple_time.pddl` for "simple time" (fixed durations; also the IPC 2014 temporal satisficing domain)
- **Generator:** wrapper of `classical/ipc/driverlog` (port of `pddl-generators/driverlog/generator.cc`, the IPC 2002 generator; typed encoding) plus the total-time metric, as `dlog -s`, and for `time` the walking and driving times of `dlog -t <seed> <junctions> <drivers> <packages> <trucks> 100`; Python in `generator.py`
- **Reference tasks:** `data/temporal/ipc2002/driverlog-time-{automatic,hand-coded}`, `data/temporal/ipc2002/driverlog-time-simple-{automatic,hand-coded}`, `data/temporal/ipc2014/driver-log-temporal-satisficing`, `data/temporal/tests/ipc2002-driverlog-time*`, `data/temporal/tests/ipc2014-driver-log-temporal-satisficing`

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_locations` (`-l`) | road junctions `s*` | 2002 automatic 3–20, 2002 hand-coded 30–200, 2014 10–47 |
| `num_drivers` (`-d`) | drivers | 2–8, 20–80, 5–16 |
| `num_packages` (`-p`) | packages | 2–25, 20–300, 10–37 |
| `num_trucks` (`-t`) | trucks | 2–6, 10–60, 5–14 |
| `variant` | `time` (`domain.pddl`) or `simple_time` (`domain_simple_time.pddl`) | `time`: 40 tasks (2002); `simple_time`: 40 (2002) + 20 (2014) |
| `distance` | walking/driving time bound (`time`) | 100 |

## Distribution

### Objects
Junctions `s*`, one path location `p{a}-{b}` per directed foot-path edge, `driver*`, `truck*`, `package*`.

### Initial state
- As `classical/ipc/driverlog`: random connected foot-path and road graphs (two path and four road attempts per junction, then chained until connected); every foot path runs through its own path location; drivers, trucks and packages at uniform junctions; trucks `empty`.
- `time`: each half of a foot path (junction to path location) has a walking time uniform in `1..distance`, each road a driving time uniform in `1..distance`; both the same in either direction.

### Goal
Every driver, truck and package draws a uniform destination (possibly its start); drivers and trucks keep it with probability 0.7, packages with probability 0.95.

### Other
Metric `total-time`. Name `dlog-l<junctions>-<drivers>-<trucks>-<packages>`. Both graphs are connected, so every task is solvable.

## Comparison with reference tasks

All 100 IPC tasks regenerated at their sizes, 10 seeds each:

| aspect | reference tasks | this generator |
|---|---|---|
| `link` facts per junction (2002 / 2014) | 5.67 / 6.45 | 5.67 / 6.65 |
| path locations per junction (2002 / 2014) | 1.76 / 1.96 | 1.77 / 1.98 |
| goal rate drivers / trucks / packages (2002) | 0.69 / 0.71 / 0.95 | 0.67 / 0.72 / 0.96 |
| goal rate drivers / trucks / packages (2014) | 0.70 / 0.68 / 0.95 | 0.69 / 0.73 / 0.94 |
| walking time / driving time (`time`) | 51.1 / 51.0 | 49.9 / 48.7 |

**Deviations:**
- The walking and driving times follow all `path` and `link` facts instead of being interleaved with them.
- Problem names encode the parameters (IPC: `DLOG-<drivers>-<trucks>-<packages>`).
