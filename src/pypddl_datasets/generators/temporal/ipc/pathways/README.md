# pathways (temporal/ipc)

Biochemical pathways with durative reactions: choose initial substances and combine molecule quantities until enough of the goal molecules exist, trading off substances chosen against makespan.

## Source

- **Domain:** Pathways-MetricTime (IPC 2006) by Yannis Dimopoulos, Alfonso Gerevini and Alessandro Saetti, lowercased
- **Generator:** wrapper of `numeric/ipc/pathwaysmetric` (port of `pddl-generators/pathways/main.c` in numeric mode with the upstream reaction database), rewritten into the MetricTime encoding that `main.c` prints: self-associations as catalysed associations with two need values, and upstream's `-L` metric
- **Reference tasks:** `data/temporal/ipc2006/pathways-metric-time` (30 tasks) and `data/temporal/tests/ipc2006-pathways-metric-time`

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `min_reactions` | minimal number of reactions in the network (`-R`) | 12–480 |
| `num_goals` | goal pairs (`-G`) | 1–40 |
| `num_initial` | desired number of initial substances in the metric (`-L`) | 3–35 |

The IPC command lines (`pddl-generators/pathways/README`) use `-R 12 -G 1 -L 3` up to `-R 480 -G 40 -L 27`.

## Distribution

### Objects
Used simple and complex molecules from the upstream reaction database.

### Initial state
- As in `numeric/ipc/pathwaysmetric`: every used simple molecule `possible`, every molecule `available` 0, `num-subs` 0, need/produce quantities uniform in 1..4, durations per reaction type (association `1 + (0.2 − f/10)`, catalysed `2 + (0.4 − f/5)`, synthesis `4 + (0.8 − f/2.5)`, one decimal).
- A catalysed association of a molecule with itself is written as upstream does: `(catalyzed-association-reaction x x c)` with two `need-for-catalyzed-association x x c` values (the same fluent, both 1..4; the numeric port's sum is split back uniformly among the pairs with that sum, which reproduces two independent draws).

### Goal
Goal `i`: `(>= (+ (available a) (available b)) k)` for a molecule pair from late reachability levels, `k` the sum of two draws in 1..4.

### Other
Metric `minimize (+ (* 25 (- (num-subs) L)) (total-time))` with `L = num_initial`. Problem name `pathways-r<R>-g<G>`. Upstream warns tasks may be unsolvable; no filter.

## Comparison with reference tasks

All 30 IPC command lines regenerated (3 seeds each, starting at the IPC seed):

| aspect | reference tasks | this generator |
|---|---|---|
| goals per task | 20.4 | 20.4 |
| molecules per task | 240.5 | 219.9 |
| reactions per task | 301.9 | 279.8 |
| catalysed self-associations per task | 0.57 | 0.54 |
| mean need/produce quantity | 2.50 | 2.50 |
| mean duration | 2.07 | 2.09 |
| mean goal threshold | 5.03 | 5.05 |
| metric `L` | from `-L` | from `num_initial` |

**Deviations:** tasks are not byte-identical to the IPC ones (Python RNG instead of glibc), so the networks drawn for the same `-R` differ (about 8 % fewer reactions on average). Upstream assigns the same need fluent twice for self-associations; that is kept, and a planner sees whichever value its parser keeps.
