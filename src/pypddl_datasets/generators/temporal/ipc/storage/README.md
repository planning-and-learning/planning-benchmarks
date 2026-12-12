# storage (temporal/ipc)

Hoists with durative lift, drop and move actions bring crates from containers into grid-shaped depots.

## Source

- **Domain:** Alfonso Gerevini and Alessandro Saetti, IPC 2006 Storage Time (`domain.pddl`, also the IPC 2011 file and, up to trailing blank lines, the IPC 2014 file) and Storage TimeConstraints (`domain_constraints.pddl`, `loadarea` a domain constant, crate compatibility, domain constraints)
- **Generator:** wrapper of `classical/ipc/storage` (port of `pddl-generators/storage/main.cpp`, the IPC 2006 generator) plus the total-time metric; the TimeConstraints additions (compatibility groups, problem constraints in three levels) are reconstructed from the IPC 2006 tasks
- **Reference tasks:** `data/temporal/ipc2006/storage-time`, `data/temporal/ipc2011/storage-temporal-satisficing`, `data/temporal/ipc2014/storage-temporal-satisficing` (`variant="time"`), `data/temporal/ipc2006/storage-time-constraints` (`variant="constraints"`), and the `test-1.pddl` of each in `data/temporal/tests`

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_crates` | crates | 2006: 1–20; 2011: 8–16; 2014: 8–12; constraints: 1–10 |
| `num_hoists` | hoists | 2006: 1–5; 2011/2014: 1–3; constraints: ⌈crates/2⌉ |
| `num_store_areas` | store areas over all depots | 2006: 1–40 (2 × crates from task 4 on); 2011/2014: = crates; constraints: 5 per depot, + 2 for even crate counts (5–27) |
| `num_depots` | depots | 2006: 1–5; 2011: 1–4; 2014: 2–3; constraints: ⌈crates/2⌉ |
| `num_containers` | containers; the default is ⌈crates/4⌉ | 2006 and constraints: ⌈crates/4⌉; 2011/2014: crates/4 |
| `variant` | `time` or `constraints` | — |
| `level` | constraint level 1–3 (`constraints` only) | tasks 1–10, 11–20, 21–30 |

## Distribution

### Objects
As `classical/ipc/storage`: store areas `depotD-R-C` and `container-K-J`, `hoist<i>`, `crate<i>`, `container<i>`, `depot<i>`, `loadarea` and `transit<i>` transit areas. With `constraints`, `loadarea` is not declared (domain constant).

### Initial state
- Everything as `classical/ipc/storage`: square depots, doors to `loadarea`, adjacent depots joined by a transit area with probability ½, hoists on distinct random store areas, crates in containers.
- `constraints`: crates are `compatible` (both directions) within ⌈crates/5⌉ balanced groups of consecutive crates (one group up to 5 crates, two halves up to 10).

### Goal
- `time`: every crate `in` a depot, spread as in `classical/ipc/storage`.
- `constraints`: empty goal; the problem constraints carry it.

### Other
- `(:metric minimize (total-time))` in both variants.
- `constraints`, level 1: `(at end ...)` every crate in some depot. Level 2 adds `sometime-before` from each of the first crates (one, or two with probability ⅓ for 3 or more crates) to every later crate and `within 8 × (largest depot's areas) + 18` for every crate in a depot. Level 3 adds `at-most-once` lifting per crate and `always-within 3.5` for every hoist at `loadarea` to be back in a depot.
- Name `storage-c<C>-h<H>-s<S>-d<D>-o<K>`.

## Comparison with reference tasks

All tasks regenerated at their crate, hoist, area, depot and container counts (and level), 5 seeds each:

| aspect | reference tasks | this generator |
|---|---|---|
| constraints: `compatible` facts per task | 16.6 | 16.6 |
| constraints: `sometime-before` per task | 3.53 | 3.37 |
| constraints: `within` deadline | 55.6 | 62.8 |
| constraints: transit areas besides `loadarea` | 0.80 | 1.08 |
| constraints: `clear` facts | 13 | 13 |
| 2011: transit areas / `connected` facts | 0.85 / 51.7 | 0.75 / 51.5 |
| 2014: transit areas / `connected` facts | 0.90 / 47.7 | 0.73 / 47.4 |

**Deviations:**
- The IPC 2006 tasks (both variants) always have exactly one transit area between depots; the generator joins each adjacent depot pair with probability ½ (as the IPC 2011/2014 tasks and upstream do), see `classical/ipc/storage`.
- The IPC `within` deadlines are 42, 66 or 74 (for largest depots of 5, 6, 7 areas); the generator's 8 × areas + 18 gives 58, 66, 74.
- No ASCII depot map comment; problem names differ.
