# elevators (temporal/ipc)

Fast and slow elevators with limited capacity and floor-dependent travel times carry passengers between floors of a building divided into areas.

## Source

- **Domain:** Elevators, IPC 2008 temporal satisficing track (author unknown); `domain.pddl` is the STRIPS file (`elevators-time`, also IPC 2011), `domain_numeric.pddl` the numeric-fluents file (`elevators-time-numeric`)
- **Generator:** wrapper of classical/ipc/elevators (port of `pddl-generators/elevators/generate.py`, which draws like the IPC's `generate_data.c`), with the travel times of `generate_pddl.c` in temporal mode (numeric mode for `variant="numeric"`)
- **Reference tasks:** `data/temporal/ipc2008/elevator-temporal-satisficing-strips`, `data/temporal/ipc2011/elevator-temporal-satisficing`, `data/temporal/ipc2008/elevator-temporal-satisficing-numeric-fluents`

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_areas` | areas; floors = `num_areas * area_size + 1` | 2 (p8, p16), 3 (p24) |
| `area_size` | floors per area | 4 (p8), 8 (p16, p24) |
| `num_passengers` | passengers | 4–13 (p8), 8–26 (p16), 12–39 (p24) |
| `num_fast_elevators` | fast elevators | 2 |
| `num_slow_elevators` | slow elevators per area | 1 |
| `fast_capacity` / `slow_capacity` | elevator capacities | 3/2 (p8), 4/3 (p16), 6/4 (p24) |
| `variant` | `strips` or `numeric` | IPC 2008/2011 strips sets: `strips`; numeric-fluents set: `numeric` (same sizes) |

## Distribution

### Objects
`strips`: counts `n0..` (floors and capacities); `numeric`: floors `f0..`. Passengers `p*`, `fast*` and `slow<area>-<i>` elevators.

### Initial state
- `above` (and in `strips` `next`) define the floor order.
- Fast elevators reach every `area_size // 2`-th floor; slow elevators of area a its floors and the first floor of the next area.
- Each elevator starts at a uniformly random reachable floor, empty: `strips` `(passengers e n0)` and `can-hold` up to the capacity; `numeric` `(= (passengers e) 0)` and `(= (capacity e) c)`.
- Passengers start on uniformly random floors.
- `travel-slow` = 4 + 8·d and `travel-fast` = 4 + ceil(2·sqrt(d / 0.2)) for every pair of floors d apart that an elevator of that kind reaches.

### Goal
Every passenger on a uniformly random floor different from its start.

### Other
`(:metric minimize (total-time))`; problem name `elevators-time-p<floors-1>_<passengers>`.

## Comparison with reference tasks

All 30 tasks of each set regenerated at their sizes and capacities, 10 seeds each:

| aspect | reference tasks | this generator |
|---|---|---|
| objects per task | 46.33 | 46.33 |
| floor/capacity facts per task (strips / numeric) | 227.67 / 200 | 227.67 / 200 |
| sum of `travel-fast` / `travel-slow` per task | 226 / 1973.33 | 226 / 1973.33 (same formula, every value equal) |
| passengers whose goal is their start | 0 | 0 |

**Deviations:**
- Problem names have no trailing instance number (`p8_4` instead of `p8_4_1`).
- Capacities are parameters with default 3/2; the larger IPC tasks need 4/3 or 6/4 passed explicitly.
