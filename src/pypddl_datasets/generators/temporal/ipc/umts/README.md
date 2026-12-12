# umts (temporal/ipc)

Mobile applications are set up through timed UMTS network modules (TRM, CT, AM, AEEM, RRC, RAB, AEEI, BS) under shared resource limits.

## Source

- **Domain:** UMTS call setup, IPC 2004 temporal track (Roman Englert, Stefan Edelkamp, November 2003); `domain.pddl` from `umts-temporal-strips`, `domain_flaw.pddl` (adds the FLAW action) from `umts-flaw-temporal-strips`
- **Generator:** reconstruction from the IPC tasks (no generator was published); `generator.py`
- **Reference tasks:** `data/temporal/ipc2004/umts-temporal-strips`, `umts-temporal-time-windows-strips`, `umts-flaw-temporal-strips`, `umts-flaw-temporal-time-windows-strips` (and their `data/temporal/tests/ipc2004-*/test-1.pddl`); the flaw sets' tasks are byte-identical to the plain ones

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_goals` | applications whose bearer service must be set up | 1–10 (five tasks each), every set |
| `variant` | `time` (umts-temporal-strips), `time_windows` (TILs, same domain), `flaw` (FLAW domain), `flaw_time_windows` (FLAW domain, TILs) | 50 tasks each |

## Distribution

### Objects
`ms1 ms2` (message), `a1..a10` (application), `m1..m10` (mobile), `l1..l10` (list), `ae` (agent), as in every IPC task.

### Initial state
- Module durations `time-<module> aI` uniform over 20 values from a lowest value: trm 51, ct 41, am 31, aeem 61 (51 for a2), rrc 171, rab 61, aeei 71, bs 11; applications 1 and 6 take longer: trm 61, am 61, rrc 201, aeei 31, bs 21.
- Every application `aI` is `initiated` on `m1` with `qos-params aI lI`; application needs on `m1`: cpu, display, energy and list PDU uniform from a lowest value over 20 (or 15) values — a1 (game) 71, 31, 11, 119; a2 (ticker) 1, 1, 11, 55; a3..a8 1, 1 (15 values), 1 (15 values), 247; a9 and a10 fixed at 10, 5, 10/5, 256. Keyboard and channel needs are 1 with probability 0.5, else uniform 1..11 (fixed 1 for a9, a10).
- `location`/`authentification` for every mobile, `message-trm m1 ms1`, `message-aeei aI ms2`; the fixed resource limits of the IPC tasks (e.g. `max-mobile-cpu` 300, `max-ggsn-bitrate` 10000) and all `has-*` usage counters 0.
- `begin-init ae` and `begin-aeei ae`, or in the time-windows variants the TILs `(at 70 (begin-init ae))`, `(at 761 (not ...))`, `(at 1430 (begin-aeei ae))`, `(at 2151 (not ...))` — 861, 1630 and 2351 with ten goals, as in the IPC tasks.

### Goal
`(bs-ok aI m1 lI ae)` for applications 1..`num_goals`.

### Other
Metric `minimize (total-time)`; time-windows tasks declare `(:requirements :timed-initial-literals)` like the IPC tasks; problem name `bs`.

## Comparison with reference tasks

All 100 tasks of `umts-temporal-strips` and `umts-temporal-time-windows-strips` against 25 seeds for each goal count 1..10 in `time` and `time_windows`:

| aspect | reference tasks | this generator |
|---|---|---|
| mean module duration | 72.6 | 72.8 |
| mean `time-rrc` | 186.3 | 186.8 |
| mean `app-cpu a1` | 80.1 | 80.8 |
| mean `app-cpu` a2..a8 | 10.3 | 10.7 |
| mean `app-display` a2..a8 | 7.2 | 8.3 |
| mean `app-energy` a2..a8 | 9.8 | 10.1 |
| mean `list-pdu` l3..l8 | 256.2 | 255.4 |
| P(`app-keyboard` = 1), a2..a8 | 0.54 | 0.63 |
| P(`app-channels` = 1), a2..a8 | 0.59 | 0.58 |

**Deviations:** the IPC tasks often repeat one application's values across several others in a cyclic pattern (e.g. a2 = a5 = a8) and favour some values (cpu 10, display 5); here every value is drawn independently. The number of applications is fixed at ten, as the domain comment ("Applicable for 10 applications") and every IPC task have it.
