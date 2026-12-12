# pipesworld_notankage (temporal/ipc)

Batches of oil derivatives move through a fixed pipeline network in durative push/pop steps whose duration depends on the pipe; areas store any number of batches, and in the deadlines variant goal batches must arrive before a timed deadline.

## Source

- **Domain:** Frederico Liporace and Jörg Hoffmann, IPC 2004 temporal track (credited on the [IPC-4 domain page](https://ipc04.icaps-conference.org/deterministic/domains.html)); split durative STRIPS version, lowercased. `domain.pddl` is the temporal domain, `domain_deadlines.pddl` the deadlines domain (adds `deliverable`, required at the end of every pop/push that takes a batch out of a pipe).
- **Generator:** the IPC generator is not public; `generator.py` wraps the reconstruction in `classical/ipc/pipesworld_notankage` (same initial states and goals as the IPC STRIPS tasks, which the temporal tasks extend) and adds the temporal parts. Deadlines are reconstructed (see Deviations).
- **Reference tasks:** `data/temporal/ipc2004/pipesworld-no-tankage-temporal-strips` (50 tasks), `data/temporal/ipc2004/pipesworld-no-tankage-temporal-deadlines-strips` (30 tasks), and their `data/temporal/tests/ipc2004-pipesworld-no-tankage-temporal-*` tasks; parameters in the names `pNN-netN-bB-gG`. The compiled deadlines set is out of scope.

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `network` | one of the five IPC networks | 1–5 |
| `num_batches` | batches; must exceed the pipe capacity of the network | time: net1 6–14, net2 10–18, net3 12–20, net4 14–22, net5 22–30; deadlines: 6–22 |
| `num_goals` | batches with a goal area | time: 2–8; deadlines: 2–8 |
| `variant` | `time` (ipc2004 pipesworld-no-tankage-temporal-strips) or `deadlines` (ipc2004 pipesworld-no-tankage-temporal-deadlines-strips) | 50 time, 30 deadlines tasks |

## Distribution

### Objects
As in `classical/ipc/pipesworld_notankage`: `b0..` (batch-atom), `a1..` (area), pipes `s<from><to>`.

### Initial state
- The STRIPS initial state of `classical/ipc/pipesworld_notankage` (IPC networks, `may-interface`, uniform products, uniform pipe filling and area placement).
- `(= (speed s) n)` for every pipe holding n batches, as in every IPC task (a push or pop takes `2/n`).
- `deadlines`: `(deliverable b)` for every batch; per goal batch a timed initial literal `(at t (not (deliverable b)))` with `t` = earliest possible arrival of the batch at its goal area + 0.1 + slack uniform in `[0, 3·goals]`, one decimal. The earliest arrival assumes free pipes: crossing a pipe of n batches takes `(n+1)·2/n`; a batch inside a pipe leaves it after the pushes or pops between it and the chosen end.

### Goal
As in `classical/ipc/pipesworld_notankage`: `num_goals` batches at the areas a random walk of push/pop moves takes them to (never their start).

### Other
Metric `minimize (total-time)` in both variants. Problem name `pipesworld-net<N>-b<B>-g<G>`.

## Comparison with reference tasks

Initial states and goals are those of the classical generator (see its README for that comparison); the IPC temporal tasks are the STRIPS tasks plus speeds and metric, which this generator adds identically. Deadlines: all 30 IPC deadlines tasks regenerated at the parameters in their names, 5 seeds each:

| aspect | reference tasks | this generator |
|---|---|---|
| speeds (pipe length) | 30/30 | by construction |
| mean deadline | 13.2 | 12.0 |
| mean deadline − earliest arrival | 9.1 | 7.8 |
| minimum deadline − earliest arrival | 0.10 | 0.40 |
| `deliverable` facts | every batch | every batch |

**Deviations:**
- The IPC deadlines are a reference plan's delivery time of each goal batch plus slack ("Plan delivery time is …" comments); without a planner they are reconstructed from a lower bound on the delivery time plus uniform slack, so a task may be unsolvable (deadlines are never below the lower bound).
- Deadlines have one decimal instead of the IPC's two (the IPC's hundredths are 0.01 epsilons of the plan schedule).
