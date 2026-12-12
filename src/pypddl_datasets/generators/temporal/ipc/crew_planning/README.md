# crew_planning (temporal/ipc)

Space station crew members follow a daily routine and fit medical conferences, filter changes, RPCM repairs and payload activities into their days.

## Source

- **Domain:** Crew Planning, IPC 2008 temporal satisficing track (Minh Do, PARC); the same file in IPC 2011
- **Generator:** port of `pddl-generators/crewplanning/output.ml` (Minh Do), with the corrections of IBM-Labs/generalized-temporal-planning-benchmark `crew-planning/generator.py` (MIT) that make it match the IPC files; Python port in `generator.py`
- **Reference tasks:** `data/temporal/ipc2008/crew-planning-temporal-satisficing-strips`, `data/temporal/ipc2011/crew-planning-temporal-satisficing` (20 of the IPC 2008 tasks again)

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_crew` | crew members | 1–3 |
| `num_days` | planning horizon in days | 1–3 |
| `utilization` | percent of the free time filled with payload activities | 40, 60, 80, 100 (1 day); 60, 80, 100 (2–3 days) |

## Distribution

### Objects
Days `d0..d<days+1>`, crew `c1..`, one medical state `mcs<j>` per crew member, `spaceshipfilter`, `rpcm<day>` per RPCM day, payload activities `pa<day>_<k>`, exercise equipment `e1..e<n>` with n uniform in 1..num_crew.

### Initial state
Every crew member in `d0`, having slept, available; `(initiated d1)`; the `next` chain of days; every equipment unused.

### Goal
- `done_sleep` for every crew member and day 1..days, and `(initiated d<days+1>)`.
- Per day: the medical conference of member 1 with probability 1/2, of member j > 1 surely if member j-1 has none, else with probability 1/2; a filter change with probability 1/2; an RPCM job with probability 1/4.
- Payload activities of day d: `trunc(T_d * utilization / 6000)`, T_d the minutes left until the end of day d: 525 free minutes per crew member and day minus 60 per medical conference and filter change, 420 per RPCM job and 60 per payload activity of earlier days.

### Other
`(:metric minimize (total-time))`; problem name `crewplanning_<c>crew_<d>day_<u>utilization` as in the IPC.

## Comparison with reference tasks

All 30 IPC 2008 tasks regenerated at their crew, days and utilization, 10 seeds each:

| aspect | reference tasks | this generator |
|---|---|---|
| medical conferences per crew member and day | 0.55 | 0.62 |
| filter changes per day | 0.66 | 0.55 |
| RPCM jobs per day | 0.30 | 0.26 |
| payload activities per task | 21.5 | 22.0 |
| exercise equipment | 1.57 | 1.37 |

The payload counts of every IPC task satisfy the formula above given its medical, filter and RPCM days.

**Deviations:**
- RPCM jobs have probability 1/4 instead of upstream's 1/2: the IPC tasks have one on 9 of 34 days.
- Random draws differ from the OCaml generator's, so no IPC task is reproduced exactly.
