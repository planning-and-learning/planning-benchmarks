# airport (temporal/ipc)

Planes taxi over airport segments without blocking each other: inbound planes park at gates, outbound planes push back and take off.

## Source

- **Domain:** Airport, IPC 2004 temporal track (Sebastian Trueg; exports of the Astras airport simulator); ADL encoding `airport_durative`, `domain.pddl` from `airport-temporal-adl`, `domain_time_windows.pddl` (adds `:timed-initial-literals`) from `airport-temporal-time-windows-adl`
- **Generator:** reconstruction from the IPC tasks: the IPC maps are five real airports, so `generator.py` builds a synthetic airport with the same kinds of segments and relations
- **Reference tasks:** `data/temporal/ipc2004/airport-temporal-adl`, `data/temporal/ipc2004/airport-temporal-time-windows-adl` (and their `data/temporal/tests/ipc2004-*/test-1.pddl`)

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_inbound` | landed planes that must park | 0–4 |
| `num_outbound` | planes at gates that must take off | 0–11 |
| `variant` | `adl` (airport-temporal-adl) or `time_windows` (landing windows as TILs) | 50 tasks each |
| `num_gates`, `num_runways`, `num_taxiways` | airport size; the five IPC maps (17, 40, 44, 302, 457 segments) correspond to (1, 1, 8), (2, 1, 29), (4, 1, 29), (30, 1, 235), (30, 2, 383) | tasks 1–3, 4–9, 10–20, 21–35, 36–50 |
| `num_landings` | landing windows (`time_windows` only) | 1 (17 segments), 1 or 4 (40), 3–4 (44), 4–5 (302), 10–12 (457) |

## Distribution

### Objects
Planes `airplane_in1..`, `airplane_out1..` (plus `dummy_landing_airplane` with time windows), type `medium`, directions `north south`; per runway R the segments `rwR_a` (start end), `rwR` (main), `rwR_b` (far end) and four side segments `rwR_a1 rwR_a2 rwR_b1 rwR_b2`; taxiways `tw1..`; per gate G a connector `gcG` and a stand `gG`. Segment count `7·runways + taxiways + 2·gates`.

### Initial state
- One one-way loop: for each runway its three segments (facing south), then its share of the taxiways (first half facing north, second half south). `can-move`/`move-dir` along the loop and from taxiway `tw` into each gate (`tw → gcG → gG`, facing south); gate G hangs off taxiway `(G−1)·taxiways/gates + 1`.
- `is-blocked x medium s d`: a plane on `s` facing `d` blocks the segment it came from (move and pushback edges); a plane on a runway segment blocks the rest of that runway and its side segments.
- `is-start-runway rwR_a south` and `rwR_b north`; lengths uniform: main runway 400–1300, runway ends 50–150, side segments 10–100, taxiways 34–150, connectors 40–100, stands 60–100.
- Outbound planes stand at distinct random gates facing south, `is-pushing`, with `can-pushback`/`move-back-dir` from their stand to the taxiway. Inbound planes are `is-moving` on distinct random runway or taxiway segments (not runway ends) whose blocked segments do not overlap. Every plane has `has-type medium`, `engines` 2, `at-segment`, `facing`, `occupied` and `blocked` for its own and its blocked segments.
- With time windows, each landing window blocks all segments of a random runway for the dummy plane for 30 time units; the first starts at 5–250, the next follow after 60, 120, 180, 240 or 330.

### Goal
`(is-parked airplane_inI gG)` at distinct random gates (possibly one an outbound plane leaves, as in the IPC tasks) and `(airborne airplane_outI rwR_a)` from a random runway.

### Other
Metric `minimize (total-time)`; name `airport-<inbound>-<outbound>-<segments>`.

## Comparison with reference tasks

All 100 tasks regenerated at their map size, plane counts and landing windows, 5 seeds each (per map):

| map (segments) | aspect | reference tasks | this generator |
|---|---|---|---|
| 17 | can-move per segment / is-blocked per segment / mean length | 0.88 / 1.99 / 79 | 0.76 / 1.82 / 124 |
| 40 | can-move per segment / is-blocked per segment / mean length | 1.12 / 2.10 / 124 | 0.90 / 1.40 / 106 |
| 44 | can-move per segment / is-blocked per segment / mean length | 1.20 / 2.25 / 122 | 0.91 / 1.45 / 103 |
| 302 | can-move per segment / is-blocked per segment / mean length | 1.04 / 2.97 / 79 | 0.99 / 1.24 / 91 |
| 457 | can-move per segment / is-blocked per segment / mean length | 0.96 / 2.90 / 91 | 0.98 / 1.18 / 93 |

**Deviations:** the maps are synthetic loops, not the IPC's real airports: no two-way taxiways, crossings, dead ends or segments outside the movement graph beyond the runway side segments, so the blocking relation is sparser in the large maps. Pushback paths have two steps (three in most IPC tasks), parked planes cannot leave their gate forward, and every gate has exactly one connector. The IPC time-windows tasks drop a few `is-blocked` facts next to the runways; here both variants share one blocking relation.
