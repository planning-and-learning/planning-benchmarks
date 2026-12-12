# openstacks (temporal/ipc)

Orders are started, products made with make times once all their orders are started, and orders shipped, under a stack limit or a stack cost.

## Source

- **Domain:** Patrik Haslum, IPC 2006 Openstacks Time (`domain.pddl`, fixed number of stacks as `count` objects) and MetricTime (`domain_metric_time.pddl`, `max-in-use` in the metric); IPC 2008 temporal satisficing ADL (`domain_adl.pddl`) and ADL numeric-fluents (`domain_adl_numeric.pddl`, `max-stacks` fluent). Instances of IPC 2006 from the 2005 Constraint Modelling Challenge (Barbara Smith, Ian Gent)
- **Generator:** wrapper of `classical/ipc/openstacks` (order/product matrix, port of `pddl-generators/openstacks/generator.py`) plus make times, stack limit and metric reconstructed from the IPC tasks; no temporal generator is published
- **Reference tasks:** `data/temporal/ipc2006/openstacks-time` (`variant="time"`), `data/temporal/ipc2006/openstacks-metric-time` (`metric_time`), `data/temporal/ipc2008/openstacks-temporal-satisficing-adl` (`adl`), `data/temporal/ipc2008/openstacks-temporal-satisficing-adl-numeric-fluents` (`adl_numeric`), and the `test-1.pddl` of each in `data/temporal/tests`

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_orders` | orders | 2006: 10–50; 2008: 5–34 |
| `num_products` | products | 2006: 10–59 (≥ orders); 2008: = orders |
| `density` | 2006 (`uniform`): percentage of ones; 2008 (`clustered`): upstream density parameter | 2006: 10–63 %; 2008: ≈ 5 + 18 (n − 5)/25 |
| `variant` | `time`, `metric_time` (IPC 2006), `adl`, `adl_numeric` (IPC 2008) | — |
| `num_stacks` | stack limit (not for `metric_time`); default: IPC rule, raised to a solvable limit | 2006: orders − 2 (18 for one 25-order task); 2008: orders − 1 − ⌊(orders − 1)/10⌋ |

## Distribution

### Objects
`o1..` orders, `p1..` products; `time` and `adl` add counts `n0..n<stacks>`.

### Initial state
- Every order `waiting`; `includes` from `classical/ipc/openstacks` (`uniform` model for 2006, `clustered` for 2008; orders and products shuffled, none empty).
- `make-time` per product: orders × uniform 1..10 (2006) or 10 × uniform 1..10 (2008).
- `time`, `adl`: `next-count` chain and `(stacks-avail n<stacks>)`; `metric_time`: `stacks-in-use` and `max-in-use` 0; `adl_numeric`: `stacks-in-use` 0 and `max-stacks` = stacks.
- Stacks default to the IPC rule, raised to the open stacks of a greedy product sequence (next: the product starting the fewest new orders) when that is larger, so every task is solvable.

### Goal
Every order `shipped`.

### Other
`(:metric minimize (total-time))`; `metric_time`: `(+ (* w (max-in-use)) (total-time))` with w uniform in half steps over [0.75, 5] × orders. Name `os-<variant>-o<O>-p<P>-d<density>`.

## Comparison with reference tasks

All tasks regenerated at their order and product counts and densities (2008: the density rule above), 5 seeds each:

| aspect | reference tasks | this generator |
|---|---|---|
| 2006: density bias (ones − density) | — | −0.002 |
| 2006: make time / orders | 5.84 | 5.65 |
| 2006: stacks (`time`) | 21.9 | 22.3 (17 % raised above the rule) |
| 2006: `max-in-use` weight / orders | 2.89 | 2.97 |
| 2008: density | 0.103 | 0.096 |
| 2008: make time | 53.7 | 56.0 |
| 2008: stacks | 17.1 | 17.1 (never raised) |

**Deviations:**
- The 2006 Challenge matrices are hand-made families; the `uniform` model matches their densities only (see `classical/ipc/openstacks`). The IPC make times come from one fixed sequence of factors; ours are drawn per task.
- The IPC 2006 stack limits are given per task (orders − 2 but for three tasks); ours follow the rule unless that could make the task unsolvable.
- The IPC `max-in-use` weights have no visible rule; the uniform range is a fit (one IPC weight, 35.3, is not a half step).
