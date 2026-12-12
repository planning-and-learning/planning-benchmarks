# rovers (temporal/ipc)

Rovers take soil/rock samples and images and send the data to a lander, with durative actions, energy and recharging in the sun.

## Source

- **Domain:** Rovers (Derek Long and Maria Fox), IPC 2002 temporal track: `time` (`domain.pddl`, energy and recharge rates), `simple_time` (`domain_simple_time.pddl`, fixed durations only); IPC 2006 `metric_time` (`domain_metric_time.pddl`, the `time` domain without `:duration-inequalities`)
- **Generator:** port of `pddl-generators/rovers/rovgen.cc` in its temporal modes (`rovgen -t`, `rovgen -s`): the STRIPS task of `classical/ipc/rovers` (the pre-2021 rovgen that produced the IPC 2002 tasks) plus the temporal additions; Python port in `generator.py`
- **Reference tasks:** `data/temporal/ipc2002/rovers-time-{automatic,hand-coded}`, `data/temporal/ipc2002/rovers-time-simple-{automatic,hand-coded}`, `data/temporal/ipc2006/rovers-metric-time` (and their `data/temporal/tests` tasks)

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_rovers` | rovers | automatic 1–8, hand-coded 5–10, `metric_time` 1–14 |
| `num_waypoints` | waypoints | automatic 4–25, hand-coded 15–50, `metric_time` 4–100 |
| `num_objectives` | objectives | automatic 2–8, hand-coded 5–10, `metric_time` 2–14 |
| `num_cameras` | cameras requested (imaging rovers without one get one more) | automatic 1–7, hand-coded 5–15, `metric_time` 1–18 |
| `num_goals` | goal-count parameter `g` of rovgen (about half the goals) | automatic 1–10, hand-coded 3–12, `metric_time` 1–34 |
| `variant` | `time`, `simple_time` or `metric_time` | — |

IPC 2002 automatic and hand-coded tasks share the domain and differ only in size. The 40 IPC 2006 `metric_time` tasks are the 20 automatic and the last 10 hand-coded IPC 2002 `time` tasks plus 10 larger ones; `metric_time` gives the same tasks as `time`, for its own domain file.

## Distribution

### Objects
`general` lander, modes `colour high_res low_res`, `rover<i>` with `rover<i>store`, `waypoint<i>`, `camera<i>`, `objective<i>` (as `classical/ipc/rovers`).

### Initial state
- Everything symbolic as in `classical/ipc/rovers` (visibility graph, traversal areas, equipment, cameras, IPC prefix visibility of objectives, samples).
- `time` and `metric_time`: each waypoint is in the sun with probability 0.3; like upstream `makeChargeable`, a rover none of whose traversal sources is sunny gets the source of a random traversal made sunny. Every rover has energy 50 and a recharge rate uniform in 11..20 (rovgen `rnd1(10)+10`).
- `simple_time`: no sun, energy or recharge rates.

### Goal
As `classical/ipc/rovers`: soil, rock and image data to communicate, every type present.

### Other
`(:metric minimize (total-time))` in every variant. Name `roverprob<seed>`.

## Comparison with reference tasks

All reference tasks (instances and test task) regenerated at their rover, waypoint, objective and camera counts with `num_goals` half their goal count, 5 seeds each:

| aspect | reference `time` (42) | generator `time` | reference `metric_time` (41) | generator `metric_time` |
|---|---|---|---|---|
| goals | 11.5 | 13.2 | 20.5 | 22.8 |
| sunny waypoints | 0.307 | 0.319 | 0.303 | 0.311 |
| recharge rate | 15.2 | 15.7 | 15.2 | 15.7 |
| energy | 50 | 50 | 50 | 50 |
| every rover can recharge | 42/42 | 210/210 | 41/41 | 205/205 |
| total-time metric | 42/42 | 210/210 | 41/41 | 205/205 |

`simple_time` (42 tasks) has the same symbolic statistics as `time` and no numeric facts, as the reference tasks.

**Deviations:** none found beyond `classical/ipc/rovers`'. The IPC generator's seeds are unknown, so goal counts per task can only be matched in distribution.
