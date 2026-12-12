# parking (temporal/ipc)

Rearrange cars on a street of curbs where cars may be double- but not triple-parked; moves take 1 or 2 time units.

## Source

- **Domain:** Parking, IPC 2011 temporal track, reused in IPC 2014 (the two domain files differ only in a trailing newline)
- **Generator:** wrapper of `classical/ipc/parking` (port of pddl-generators `parking/parking-generator.pl`); drops `total-cost`, minimises `total-time`
- **Reference tasks:** `data/temporal/ipc2011/parking-temporal-satisficing`, `data/temporal/ipc2014/parking-temporal-satisficing`

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_curbs` | curb locations | IPC 2011: 7–13; IPC 2014: 16–26 |
| `num_cars` | cars, at most `2·(curbs − 1)` | IPC 2011: 11–22, always `2·curbs − 3`; IPC 2014: 10–15, always `(curbs + 4) / 2` |

## Distribution

### Objects
`car_<i>` and `curb_<i>`, zero-padded to the width of the largest index.

### Initial state
Cars in uniformly shuffled order; a uniform number between `ceil(cars/2)` and `min(curbs, cars)` of them stand at the first curbs, the rest double-park behind them in order. Facts `at-curb`, `at-curb-num`, `behind-car`, `car-clear`, `curb-clear` for the free curbs.

### Goal
The canonical layout: `car_i` at `curb_i` for the first `min(curbs, cars)` cars, the remaining cars behind cars 0, 1, … (IPC 2014 has more curbs than cars, so only `at-curb-num` goals).

### Other
`(:metric minimize (total-time))`. Problem name `parking-c<curbs>-n<cars>` (IPC: `parking`). Solvable whenever `cars ≤ 2·(curbs − 1)`.

## Comparison with reference tasks

Each reference task regenerated at its curbs and cars, 10 seeds each:

| aspect | reference 2011 | generator | reference 2014 | generator |
|---|---|---|---|---|
| fraction of cars directly at a curb | 0.57 | 0.57 | 0.73 | 0.76 |
| `behind-car` goals per task | 6.35 | 6.35 | 0 | 0 |
| free curbs initially | 0.65 | 0.65 | 12.05 | 11.68 |

**Deviations:** IPC 2014 files end with a comment drawing the initial and goal layout; generated tasks have no comments. Problem names differ.
