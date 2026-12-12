# match_cellar (temporal/ipc)

Light matches and mend fuses while a match burns, one fuse at a time.

## Source

- **Domain:** Match Cellar, IPC 2011 and 2014 temporal satisficing tracks (both years use the same domain file)
- **Generator:** reconstruction from the IPC tasks (no generator was published); the tasks are fully determined by the numbers of matches and fuses, and this generator reproduces all of them up to the problem name
- **Reference tasks:** `data/temporal/ipc2011/match-cellar-temporal-satisficing`, `data/temporal/ipc2014/match-cellar-temporal-satisficing`

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_matches` | matches | IPC 2011: 3–22; IPC 2014: 15–34 |
| `num_fuses` | fuses | IPC 2011: 2 · matches (6–44); IPC 2014: matches + 4 (19–38) |

## Distribution

### Objects
`match0..`, `fuse0..`.

### Initial state
`(handfree)` and every match `unused`.

### Goal
Every fuse `mended`.

### Other
Metric `minimize (total-time)`. Name `matchcellar-<matches>-<fuses>`. No randomness.

## Comparison with reference tasks

All 40 tasks regenerated at their sizes: 40 of 40 are identical to the reference tasks up to whitespace and the problem name.

**Deviations:** none besides the problem name.
