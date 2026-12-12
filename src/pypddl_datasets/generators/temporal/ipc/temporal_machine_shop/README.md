# temporal_machine_shop (temporal/ipc)

Fire a kiln, bake ceramic pieces of three types in it, and bake pairs of baked and treated pieces into structures.

## Source

- **Domain:** Temporal Machine Shop (Light), Frederic Maris and Pierre Regnier, IPC 2011 and 2014 temporal satisficing tracks (both years use the same domain file)
- **Generator:** reconstruction from the IPC tasks (no generator was published)
- **Reference tasks:** `data/temporal/ipc2011/temporal-machine-shop-temporal-satisficing`, `data/temporal/ipc2014/temporal-machine-shop-temporal-satisficing`

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_type1`, `num_type2`, `num_type3` | pieces of each ceramic type | 2n, 3n, 5n with n = 5–24 (IPC 2011), n = 10–29 (IPC 2014) |

The total number of pieces must be even.

## Distribution

### Objects
One kiln `kiln0 - (either kiln8 kiln20)`; pieces `pone0..` (`piecetype1`), `ptwo0..` (`piecetype2`), `pthree0..` (`piecetype3`).

### Initial state
`(energy)` only.

### Goal
The pieces are shuffled and paired up; each pair is a `(baked-structure p q)` goal, so every piece is in exactly one goal.

### Other
Metric `minimize (total-time)`. Name `tms-<type1>-<type2>-<type3>`.

## Comparison with reference tasks

All 40 tasks regenerated at their sizes, 10 seeds each:

| aspect | reference tasks | this generator |
|---|---|---|
| object section identical | 40 / 40 | 40 / 40 |
| goals pairing two pieces of the same type | 0.373 | 0.374 |

**Deviations:** none known.
