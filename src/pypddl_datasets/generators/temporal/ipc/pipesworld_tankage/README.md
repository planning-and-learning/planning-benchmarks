# pipesworld_tankage (temporal/ipc)

Batches of oil derivatives move through a fixed pipeline network in durative push/pop steps whose duration depends on the pipe; every area stores each product in a limited number of tank slots, and the constraints variant adds goal deadlines and conditional deadlines on the plan trajectory.

## Source

- **Domain:** Frederico Liporace and Jörg Hoffmann, IPC 2004 temporal track (credited on the [IPC-4 domain page](https://ipc04.icaps-conference.org/deterministic/domains.html)); `domain.pddl` is the split durative STRIPS tankage domain, lowercased, used unchanged by IPC 2006 pipesworld-metric-time. `domain_constraints.pddl` is Patrik Haslum's IPC 2006 "Pipesworld TimeConstraints" domain (the durative domain without tank slots).
- **Generator:** the IPC generator is not public; `generator.py` wraps the reconstruction in `classical/ipc/pipesworld_tankage` (`time`) or `classical/ipc/pipesworld_notankage` (`constraints`) and adds the temporal parts; goal deadlines come from `temporal/ipc/pipesworld_notankage`. The constraints are reconstructed (see Deviations).
- **Reference tasks:** `data/temporal/ipc2004/pipesworld-tankage-temporal-strips` and `data/temporal/ipc2006/pipesworld-metric-time` (the same 50 tasks, names `pNN-netN-bB-gG-tT`), `data/temporal/ipc2006/pipesworld-metric-time-constraints` (20 tasks, `pNN-netN-bB-gG`), and the `data/temporal/tests/ipc2004-pipesworld-tankage-temporal-strips`, `ipc2006-pipesworld-metric-time*` tasks.

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `network` | one of the five IPC networks | 1–5 |
| `num_batches` | batches; must exceed the pipe capacity of the network | time: net1 6–14, net2 10–18, net3 12–20, net4 14–22, net5 22–30; constraints: 8–30 |
| `num_goals` | batches with a goal area | time: 2–8; constraints: 2–7 |
| `tankage` | tank slots in percent (default 50); ignored by `constraints` (no tank slots) | time: 20–90 |
| `variant` | `time` (ipc2004 pipesworld-tankage-temporal-strips = ipc2006 pipesworld-metric-time) or `constraints` (ipc2006 pipesworld-metric-time-constraints) | 50 time, 20 constraints tasks |

## Distribution

### Objects
As in `classical/ipc/pipesworld_tankage` (`time`) or `classical/ipc/pipesworld_notankage` (`constraints`, no tank slots).

### Initial state
- The STRIPS initial state of the wrapped classical generator (IPC networks, `may-interface`, uniform products, uniform pipe filling and area placement, IPC tank-slot rule).
- `(= (speed s) n)` for every pipe holding n batches, as in every IPC task.

### Goal
As in the wrapped classical generator (`time` also has `(normal s)` for every pipe, `constraints` does not, as in the IPC tasks).

### Other
- `time`: metric `minimize (total-time)`.
- `constraints`: `(:requirements :constraints)`, no metric, and `(:constraints (and ...))` with
  - `(within t (on b a))` for every goal, `t` as the deadlines of `temporal/ipc/pipesworld_notankage` (earliest arrival + 0.1 + slack uniform in `[0, 3·goals]`);
  - min(20, uniform in `[batches/2, batches]`) `(always-within t (on b a) φ)`: `(on b a)` neither initially true nor a goal, `t` = 0.1 + an exponential draw with mean 6 (one decimal), φ (weights 37/38/25) `(on b' a)` for another batch, `(first b s)` / `(last b s)` for a pipe `s` at `a`, or `(follow b b')` / `(follow b' b)`.
- Problem name `pipesworld-net<N>-b<B>-g<G>[-t<T>]`.

## Comparison with reference tasks

`time`: the IPC temporal tasks are the IPC STRIPS tasks plus speeds and metric (checked for all 50), which this generator adds identically to the classical generator's tasks (see its README). `constraints`: all 20 IPC tasks regenerated at the parameters in their names, 5 seeds each:

| aspect | reference tasks | this generator |
|---|---|---|
| speeds (pipe length) | 20/20 | by construction |
| mean `within` deadline | 10.5 | 11.2 |
| mean `within` − earliest arrival | 6.4 | 7.1 |
| `always-within` per task | 14.2 (0–20) | 12.9 (4–20) |
| `always-within` time mean / median | 6.2 / 4.0 | 6.3 / 4.5 |
| φ kinds on / follow / first / last | 0.39 / 0.25 / 0.19 / 0.17 | 0.36 / 0.26 / 0.19 / 0.20 |

**Deviations:**
- The IPC 2006 constraints were read off a reference plan (each task is marked "verified (solution exists)"): goal deadlines from delivery times, `always-within` from what the plan does after a batch reaches an area. Here deadlines are a lower bound plus slack and `always-within` conditions and consequences are random with the IPC kinds and times, so a task may be unsolvable.
- The constraints variant lives here as assigned to the tankage family, although its domain (like the IPC tasks) has no tank slots; `tankage` is ignored for it.
