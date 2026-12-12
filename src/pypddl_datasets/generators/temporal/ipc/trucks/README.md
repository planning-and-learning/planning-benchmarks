# trucks (temporal/ipc)

Trucks with ordered storage areas deliver packages between locations with Euclidean drive times, some by a deadline.

## Source

- **Domain:** Yannis Dimopoulos, Alfonso Gerevini and Alessandro Saetti, IPC 2006 Trucks Time (`domain.pddl`), Trucks TimeConstraints (`domain_constraints.pddl`, identical but for its name) and Trucks Time-TIL (`domain_til.pddl`, `deliverable` and `at-destination`)
- **Generator:** port of `pddl-generators/trucks/trucks.c` (gen-Trucks, same authors) in its temporal modes `-time`, `-constraint` and `-timetil`, which upstream has commented out; the deadline computation reproduces the IPC `within` values up to the rounding of drive times. As in the IPC tasks (not upstream's code), deadline packages are `delivered` goals in Time-TIL.
- **Reference tasks:** `data/temporal/ipc2006/trucks-time` (`variant="time"`), `data/temporal/ipc2006/trucks-time-constraints` (`constraints`), `data/temporal/ipc2006/trucks-time-constraints-timed-initial-literals` (`til`), and the `test-1.pddl` of each in `data/temporal/tests`

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_trucks` | trucks | 1–5 (locations − 2) |
| `num_locations` | locations | time: 3–7; constraints, til: 3–6 |
| `num_packages` | packages | time: 3–32; constraints, til: 3–22 |
| `num_areas` | storage areas per truck | time: 2–6; constraints, til: 2–5 (locations − 1) |
| `variant` | `time`, `constraints` or `til` | — |

## Distribution

### Objects
`truck<i>`, `package<i>`, `l<i>`, `a<i>` (no time objects).

### Initial state
- Each truck at a uniform location, all its areas `free`; `(closer a_i a_j)` for i < j.
- Packages in groups of `num_areas` at a uniform location per group; locations completely `connected`.
- Locations at uniform integer points in [0, 1000)²; `drive-time` the Euclidean distance (one decimal).
- `til`: `(deliverable p l)` for every deadline package and `(at <deadline> (not (deliverable p l)))`.

### Goal
Every package to a uniform location other than its start. With probability 1 − 1/num_areas a package has a deadline: the 1.1-fold drive time of upstream's estimated tour (wave w of `num_areas` packages served by truck w mod trucks: from the truck or its last drop-off to the pickup, then along the drop-offs). `time`: every package `delivered`. `constraints`: deadline packages as `(within <deadline> (delivered p l))` constraints, the others `delivered` goals. `til`: deadline packages `delivered`, the others `at-destination`.

### Other
`(:metric minimize (total-time))`; `constraints` problems with deadlines declare `(:requirements :constraints)` as the IPC tasks (strict parsing rejects it unused). Name `truck-t<T>-l<L>-p<P>-a<A>`.

## Comparison with reference tasks

All tasks regenerated at their truck, location, package and area counts, 10 seeds each:

| aspect | reference tasks | this generator |
|---|---|---|
| mean drive time (time / constraints) | 494 / 469 | 509 / 506 |
| packages with a deadline (constraints, til) | 0.670 | 0.672 |
| mean deadline (constraints, til) | 2749 | 2784 |
| objects, init facts other than drive times and TILs | — | same kinds and counts |

**Deviations:** only the random draws differ (upstream used C `random()` and single-precision floats, so deadlines may differ in the last decimal); problem names differ (IPC `truck-<n>`).
