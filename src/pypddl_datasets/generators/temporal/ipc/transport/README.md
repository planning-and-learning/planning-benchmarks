# transport (temporal/ipc)

Trucks with fuel and a capacity budget deliver packages of different sizes over road networks with petrol stations.

## Source

- **Domain:** Transport, IPC 2008 temporal satisficing track, numeric fluents (authors not named in the domain file)
- **Generator:** `city` and `two-cities`: wrapper of classical/ipc/transport (port of `pddl-generators/transport/{city,two-cities}-generator.py`) plus fuel, petrol stations and package sizes; `hubs`: reconstruction of the IPC "city-hubs" tasks (no generator was published), after IBM-Labs/generalized-temporal-planning-benchmark `transport/generator.py` (MIT)
- **Reference tasks:** `data/temporal/ipc2008/transport-temporal-satisficing-numeric-fluents`

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `kind` | `city` (p01–p10), `two-cities` (p11–p20), `hubs` (p21–p30) | 10 each |
| `num_nodes` | locations per city | `city` 5–50; `two-cities` 3–25; `hubs` 1–6 |
| `num_trucks` | trucks (`hubs`: hub trucks) | 2–4 |
| `num_packages` | packages | 2–20 |
| `degree` | target road degree (`city`, `two-cities`) | `city` 3–5; `two-cities` 2–5 |
| `num_hubs` | hubs (`hubs`) | 3–7 |

## Distribution

### Objects
`city`: `city-loc-<i>`; `two-cities`: `city-<c>-loc-<i>`; `hubs`: `hub-<i>`, `city-<i>-<j>`. Trucks `truck-*` (`hubs`: also one `ctruck-<i>-0` per city), packages `package-*`.

### Initial state
- `city`/`two-cities`: roads, truck and package positions as in classical/ipc/transport (area 1000 / min distance 100, `two-cities` 700 / 70, as in the IPC names); road length ceil(d/10) and fuel demand ceil(d/5) for distance d, the `two-cities` highway fuel ceil(d/20). One petrol station: `city-loc-1`, or both highway ends. Trucks capacity 100, fuel-left = fuel-max = 3 × the largest fuel needed from a station within its city (`two-cities`: at least twice the highway fuel). Package sizes uniform in 1..99.
- `hubs`: hubs on a ring (length 20, fuel 15; every odd edge 20/14 forward and 25/16 back), each with a petrol station; each city a ring with one random edge removed (plus a random chord from 4 locations on), roads 10/12, one random location joined to its hub (3/2). Hub trucks (capacity 100, fuel-max 15 × hubs) on consecutive hubs from a random offset, city trucks (capacity 30, fuel-max 2·(2 + 12·(nodes-1))) at their hub, all with fuel-left 0. Package p of size 10/20 (alternating) at location (nodes/2 + p) mod nodes of city p mod hubs.

### Goal
- `city`: every package at a uniformly random other location; `two-cities`: packages start in city 1 and go to random locations of city 2, trucks start in city 2.
- `hubs`: package p to location (nodes/2 - p) mod nodes of the opposite city (p mod hubs + hubs/2), and every truck back at its start.

### Other
`(:metric minimize (total-time))`; problem name `transport-<kind>-<nodes>nodes-<trucks>trucks-<packages>packages`.

## Comparison with reference tasks

All 30 IPC tasks regenerated at the parameters in their names, 10 seeds each:

| aspect | reference tasks | this generator |
|---|---|---|
| `city` roads per location / road length / fuel per length | 4.09 / 21.4 / 1.98 | 4.14 / 22.0 / 1.97 |
| `city` fuel-max / package size | 608 / 52.2 | 646 / 49.3 |
| `two-cities` roads per location / road length / fuel per length | 3.90 / 21.4 / 1.92 | 3.59 / 22.4 / 1.91 |
| `two-cities` fuel-max / package size | 630 / 54.0 | 556 / 51.8 |
| `hubs` roads, lengths, fuel, fuel-max, package sizes, starts and goals | per task | identical counts and values; package placement identical in all 10 tasks |

**Deviations:**
- The wrapped generator gives road lengths only, so a fuel demand is 2 × length or one less (uniform), not ceil(d/5) of the exact distance.
- `two-cities` fuel-max follows no formula recoverable from the IPC tasks (567–728, falling with size); this generator's is lower on small tasks.
- The `; x,y -> x,y` coordinate comments of the IPC files are not generated.
