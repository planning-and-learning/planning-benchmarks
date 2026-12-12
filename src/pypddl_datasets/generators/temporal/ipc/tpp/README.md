# tpp (temporal/ipc)

Trucks buy goods at markets with prices and rebates, drive between places with costs and times, and store the goods at depots.

## Source

- **Domain:** Alfonso Gerevini and Alessandro Saetti, IPC 2006 TPP MetricTime (`domain.pddl`) and MetricTimeConstraints (`domain_constraints.pddl`, with domain constraints)
- **Generator:** market roads, depot links and truck depots from `classical/ipc/tpp` (port of `pddl-generators/tpp/tpp.c`, the IPC 2006 generator, which has no metric-time mode); supplies, prices, costs, rebates, metric and problem constraints reconstructed from the IPC tasks
- **Reference tasks:** `data/temporal/ipc2006/tpp-metric-time` (`variant="metric_time"`), `data/temporal/ipc2006/tpp-metric-time-constraints` (`variant="constraints"`), and the `test-1.pddl` of each in `data/temporal/tests`

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_markets` | markets | metric_time: 1–10; constraints: 1–5 |
| `num_goods` | goods | metric_time: 1–25; constraints: 3–12 |
| `num_trucks` | trucks | metric_time: 1 (one market), else = markets; constraints: 2–3 |
| `num_depots` | depots | metric_time: 1–4; constraints: 1–2 |
| `variant` | `metric_time` or `constraints` | — |
| `level` | constraint level 1–3 (`constraints` only) | tasks 1–10, 11–20, 21–30 |

## Distribution

### Objects
`market1..`, `depot1..`, `truck1..`, `goods1..`.

### Initial state
- `metric_time`: market roads as `classical/ipc/tpp` (complete graph, a uniform number of random cuts kept when the markets stay connected), each depot linked to one uniform market. `constraints`: every pair of places connected.
- Each road: `drive-cost` uniform in 1..999 (both directions), `drive-time` 3 × cost.
- Each good is on sale at one uniform market and at each other market with probability ½, quantity uniform in 1..20, `price` uniform in 1..50 (no `price` where nothing is on sale); `ready-to-load` 0.
- Trucks at uniform depots (as `classical/ipc/tpp`), `loaded` 0; `stored`, `bought`, `total-cost` 0; `rebate-rate` per market uniform in 0.75..0.90; `request` uniform in 1..total supply of the good.

### Goal
`(>= (stored g) (request g))` for every good.

### Other
- `(:metric minimize (+ (* w (total-cost))(total-time)))` with w uniform in 1.0..1.9.
- `constraints` draws one random storage order of the goods; every ordering constraint follows it, so they never contradict each other. Level 1: 1..⌊goods/3⌋ `(always (>= (stored a) (stored b)))` for a before b (for 4 or more goods, dropped when a's supply is below b's request). Level 2 adds `(forall (?m - market ?t - truck) (at-most-once (at ?t ?m)))` and ⌊goods/3⌋ `(sometime-before (> (stored a) 0) (>= (stored b) (request b)))` for b before a (`bought` instead of the second `stored` with probability ¼). Level 3 adds, for min(3, 1 + ⌊goods/5⌋) goods, `always-within` a limit of the longest drive time between a selling market and a depot plus 50..150 on carrying it.
- Name `tpp-m<M>-g<G>-t<T>-d<D>`.

## Comparison with reference tasks

All tasks regenerated at their object counts (and level), 5 seeds each:

| aspect | reference tasks | this generator |
|---|---|---|
| metric_time: on-sale share / mean quantity / mean price | 0.645 / 10.5 / 23.6 | 0.630 / 10.6 / 25.0 |
| metric_time: median request / supply | 0.52 | 0.55 |
| metric_time: mean drive cost | 471 | 518 |
| metric_time: market roads / depot links per task | 10.4 / 2.5 | 9.9 / 2.5 |
| metric_time: rebate rate / cost weight | 0.829 / 1.45 | 0.830 / 1.49 |
| constraints: on-sale share | 0.761 | 0.695 |
| constraints: market roads / depot links | 4.0 / 5.1 | 4.0 / 5.1 |
| constraints: `always` / `at-most-once` / `sometime-before` / `always-within` per task | 1.50 / 0.67 / 1.40 / 0.73 | 1.34 / 0.67 / 1.44 / 0.70 |
| constraints: `bought` orderings per task | 0.37 | 0.32 |
| constraints: `always-within` limit | 2182 | 2343 |

**Deviations:**
- The IPC tasks share supplies, prices and requests between tasks of equal size (the same random streams); ours are drawn per task.
- The `always-within` limits are a fit: the IPC limits are the drive time to a depot plus 74–132, from a rule not visible in the tasks.
- The IPC drive costs look uniform; whether they came from coordinates is unknown.
