# zenotravel (temporal/ipc)

Planes with speeds, burn rates and fuel fly people between cities, minimising time.

## Source

- **Domain:** Zenotravel, IPC 2002 temporal track (Derek Long and Maria Fox): `domain.pddl` for "time" (durations from distances and speeds, numeric fuel), `domain_simple_time.pddl` for "simple time" (fixed durations, seven fuel levels)
- **Generator:** port of `pddl-generators/zenotravel/zenogenerator.cc`: `time` is its complex mode (`ztravel -c <seed> <cities> <planes> <people> 1000`), `simple_time` the STRIPS task of `classical/ipc/zenotravel` (typed, distance bound 1000) plus the total-time metric, as `ztravel -s`; Python port in `generator.py`
- **Reference tasks:** `data/temporal/ipc2002/zenotravel-time-{automatic,hand-coded}`, `data/temporal/ipc2002/zenotravel-time-simple-{automatic,hand-coded}`, `data/temporal/tests/ipc2002-zenotravel-time*`

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_cities` | cities | automatic 3–22, hand-coded 10–30 |
| `num_planes` | planes | automatic 1–5, hand-coded 5–35 |
| `num_people` | people | automatic 2–25, hand-coded 20–100 |
| `variant` | `time` (`domain.pddl`) or `simple_time` (`domain_simple_time.pddl`) | 40 tasks each |
| `distance` | distance bound | 1000 |

## Distribution

### Objects
`plane1..`, `person1..`, `city0..`; `simple_time` adds fuel levels `fl0..fl6`.

### Initial state
- Every plane and person at a uniform city.
- `time`: distances between distinct cities uniform in `[distance/2, distance)`, symmetric, 0 to the city itself. Each plane: slow burn 1..5, slow speed 100..199, fuel uniform below `slow_burn·distance`, capacity `(2.1+u)·slow_burn·distance`, fast speed `(1+2u)·slow_speed`, fast burn `(2+2u)·slow_burn`, refuel rate `2·(1..slow_burn·distance)` (u uniform in [0,1)). `total-fuel-used` 0, `boarding-time` 0.3, `debarking-time` 0.6.
- `simple_time`: a plane starts at `fl(rnd(b·distance) mod 7)` with `b` uniform in 1..5 (about uniform over the levels); `next` chain `fl0 → … → fl6`.

### Goal
Each plane with probability 0.3 and each person with probability 0.97 must be at a uniform city (possibly its start). A task can end up with no goals.

### Other
`time`: metric `w2·total-time + (w1/1000)·total-fuel-used` with `w1, w2` uniform in 1..5, as upstream. `simple_time`: metric `total-time`. Name `ztravel-c<cities>-<planes>-<people>`.

## Comparison with reference tasks

All 80 IPC tasks regenerated at their sizes, 10 seeds each:

| aspect | reference tasks | this generator |
|---|---|---|
| plane goal rate (time / simple time) | 0.30 / 0.30 | 0.32 / 0.30 |
| person goal rate (time / simple time) | 0.96 / 0.96 | 0.97 / 0.97 |
| fast burn / slow burn | 2.79 | 2.79 |
| fast speed / slow speed | 1.98 | 1.98 |
| slow speed | 152 | 150 |
| capacity / (slow burn · max distance) | 2.72 | 2.66 |
| fuel / (slow burn · max distance) | 0.57 | 0.51 |
| refuel rate / (slow burn · max distance) | 1.09 | 1.08 |
| distance between distinct cities | 742 | 752 |
| mean initial fuel level (simple time) | 2.90 | 3.20 |

**Deviations:**
- Problem names also encode the number of cities (IPC: `ZTRAVEL-<planes>-<people>`).
- `simple_time` reuses the classical port, whose random stream skips the distances and the numeric plane values upstream draws; the distribution is the same.
