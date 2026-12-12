# depots (temporal/ipc)

Trucks move crates between depots and distributors and hoists stack them onto pallets, minimising time.

## Source

- **Domain:** Depots, IPC 2002 temporal track (Derek Long and Maria Fox): `domain.pddl` for "time" (durations from distances, speeds, weights and powers), `domain_simple_time.pddl` for "simple time" (fixed durations)
- **Generator:** wrapper of `classical/ipc/depots` (port of `pddl-generators/depots/depots.cc`, the IPC 2002 generator; typed encoding) plus the total-time metric and, for `time`, the speeds, powers, weights and distances `depots.cc` still draws but no longer prints; Python in `generator.py`
- **Reference tasks:** `data/temporal/ipc2002/depots-time-{automatic,hand-coded}`, `data/temporal/ipc2002/depots-time-simple-{automatic,hand-coded}`, `data/temporal/tests/ipc2002-depots-time*`

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_depots` (`-e`) | depots | automatic 1–6, hand-coded 2–10 |
| `num_distributors` (`-i`) | distributors | automatic 2–6, hand-coded 2–10 |
| `num_trucks` (`-t`) | trucks | automatic 2–6, hand-coded 4–10 |
| `num_pallets` (`-p`) | pallets, raised to one per place | automatic 3–20, hand-coded 6–50 |
| `num_hoists` (`-u`) | hoists, raised to one per place | automatic 3–15, hand-coded 4–30 |
| `num_crates` (`-c`) | crates | automatic 2–20, hand-coded 20–200 |
| `variant` | `time` (`domain.pddl`) or `simple_time` (`domain_simple_time.pddl`) | 44 tasks each |
| `max_weight` (`-w`) | crate weight bound (`time`) | automatic 100, hand-coded 1 |

## Distribution

### Objects
`depot0..`, `distributor0..`, `truck0..`, `pallet0..`, `crate0..`, `hoist0..`.

### Initial state
- As `classical/ipc/depots`: the first pallet and hoist of each place sit there, the rest at uniform places; trucks at uniform places; crates stacked onto uniform pallets; hoists `available`, tops `clear`.
- `time`: truck speed and hoist power uniform in 1..10, crate weight uniform in `1..max_weight`, and a distance uniform in 1..10 for every ordered pair of distinct places (asymmetric; 0 from a place to itself).

### Goal
`2·crates` draws of a uniform crate; a crate without a goal yet is stacked onto a uniform pallet's goal tower (about 86% of crates get a goal).

### Other
Metric `total-time`. Name `depot-<depots>-<distributors>-<trucks>-<pallets>-<hoists>-<crates>`.

## Comparison with reference tasks

All 88 IPC tasks regenerated at their sizes (`max_weight` 1 for the hand-coded ones), 10 seeds each:

| aspect | reference tasks | this generator |
|---|---|---|
| goals per crate (automatic time / simple time) | 0.86 / 0.86 | 0.88 / 0.87 |
| truck speed (automatic / hand-coded) | 5.3 / 5.2 | 5.6 / 5.1 |
| hoist power (automatic / hand-coded) | 4.9 / 5.3 | 5.0 / 5.5 |
| crate weight (automatic / hand-coded) | 51.4 / 1 | 50.0 / 1 |
| distance between distinct places | 5.3 / 5.5 | 5.5 / 5.5 |

**Deviations:**
- The numeric fluents follow the STRIPS facts instead of being interleaved with each object's facts.
- Problem names encode the parameters (IPC: `depotprob<seed>`).
