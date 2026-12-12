# satellite (temporal/ipc)

Satellites turn, power and calibrate instruments to take images, with durative actions, slew and calibration times and, in IPC 2004, time windows for sending the images.

## Source

- **Domain:** Satellite (Maria Fox and Derek Long), IPC 2002 temporal track: `time` (`domain.pddl`, slew and calibration times), `simple_time` (`domain_simple_time.pddl`, fixed durations; also the IPC 2014 domain); IPC 2004 (Jörg Hoffmann, Stefan Edelkamp et al.): `time_ipc2004` (`domain_time_ipc2004.pddl`, `time` without `:equality`/`:negative-preconditions`), `time_windows` (`domain_time_windows.pddl`, antennas visible in timed windows), `complex_time_windows` (`domain_complex_time_windows.pddl`, data capacities, send windows and image utilities)
- **Generator:** port of `pddl-generators/satellite/satgen.cc` in its temporal modes (`satgen -s`, `-t`, `-c`): the typed STRIPS task of `classical/ipc/satellite` (pre-2021 satgen) plus the temporal additions; the IPC 2004 time-window additions have no published generator and are reconstructed from the tasks; Python code in `generator.py`
- **Reference tasks:** `data/temporal/ipc2002/satellite-time-{automatic,hand-coded}`, `data/temporal/ipc2002/satellite-time-simple-{automatic,hand-coded}`, `data/temporal/ipc2014/satellite-temporal-satisficing`, `data/temporal/ipc2004/satellite-time-strips`, `data/temporal/ipc2004/satellite-time-time-windows-strips`, `data/temporal/ipc2004/satellite-complex-time-windows-strips` (and their `data/temporal/tests` tasks)

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_satellites` | satellites | 2002 automatic 1–12, hand-coded 5–15; 2004 1–15; 2014 5–7 |
| `max_instruments` | maximum instruments per satellite | 3 (2002/2004; automatic 18–20 have up to 10); 2014: `num_modes` (5–17) |
| `num_modes` | modes | 2002 automatic 3–10, hand-coded 3–5; 2004 3–10; 2014 5–17 |
| `num_targets` | calibration directions (inferred from the calibration targets) | 2002/2004 3–5; 2014 10–24 |
| `num_observations` | observable directions | 2002 automatic 4–25, hand-coded 40–250; 2004 4–250; 2014 20–34 |
| `variant` | `time`, `simple_time`, `time_ipc2004`, `time_windows`, `complex_time_windows` | — |

IPC 2002 automatic and hand-coded tasks share the domain and differ only in size. The 36 IPC 2004 tasks of every variant are the 20 automatic and 16 hand-coded IPC 2002 `time` tasks (the time-window variants with additions); the 20 IPC 2014 tasks are `simple_time` tasks with up to `num_modes` instruments per satellite.

## Distribution

### Objects
As `classical/ipc/satellite` (typed): `satellite<i>`, `instrument<i>`, modes `<type><i>`, targets `star<i>`/`groundstation<i>`, observations `star<i>`/`phenomenon<i>`/`planet<i>`. `time_windows` adds `antenna<i>`, `complex_time_windows` adds `window<i>` (sendwindow).

### Initial state
- Everything symbolic as in `classical/ipc/satellite` (instruments, modes, calibration targets, `power_avail`, initial pointing).
- All variants but `simple_time` (satgen `-t`): `slew_time` |a−b| with a, b uniform in [0, 100) for every ordered pair of distinct directions (symmetric), `calibration_time` 100·u per calibration target; printed with 4 and 3 significant digits as satgen, without exponents.
- `time_windows` and `complex_time_windows`: each image goal gets a `send_time` uniform in [5, 20). Each image is taken by a uniform satellite that supports its mode (any satellite if none does); a satellite starts at 20..60 and needs 4..16 per image. Sorted by time, the images form windows of 4; a window opens at its last image's (rounded) time, lasts 80.04 and is a TIL pair per satellite that took one of its images.
  - `time_windows`: windows are `(visible antenna<a> <satellite>)`; each window goes to the first antenna whose last window has closed, else to a new antenna; `(available antenna<a>)`.
  - `complex_time_windows`: window k is `window<k>` with `(active window<k> <satellite>)` and `(available window<k>)`; satgen `-c` data: `data_capacity` 1000 per satellite, `data` 1..min(300, 4000/O) per observation and mode, `data-stored` 0; `overall-image-utility` 0; `image-utility` per image goal and window: constant (1/3), falling linearly from [30, 40) by 30/W per window (8%), or uniform in [10, 40) per window (59%).

### Goal
As `classical/ipc/satellite`: `have_image` goals for interesting observations and `pointing` goals for 2/5 of the satellites; the time-window variants ask for `sent_image` instead of `have_image`.

### Other
`(:metric minimize (total-time))`, except `complex_time_windows`: `(:metric minimize (- (* a (total-time)) (* b (overall-image-utility))))` with `a` = images·(1..10)/2, `b` in 1..10. Name `satellite-s<S>-i<I>-m<M>-t<T>-o<O>`.

## Comparison with reference tasks

All reference tasks (instances and test task) regenerated at their inferred S, M, T and O (`max_instruments` 3, 2014: `num_modes`), 5 seeds each:

| aspect | reference `time` (38) | generator | reference `simple_time` (59) | generator |
|---|---|---|---|---|
| instruments per satellite | 2.22 | 2.01 | 3.21 | 3.13 |
| image goals | 52.9 | 54.0 | 49.5 | 50.2 |
| pointing goals per satellite | 0.339 | 0.347 | 0.348 | 0.377 |
| slew time | 33.4 | 33.4 | — | — |
| calibration time | 50.5 | 50.8 | — | — |

| aspect | reference `time_windows` (37) | generator | reference `complex_time_windows` (37) | generator |
|---|---|---|---|---|
| send time | 12.7 | 12.5 | 12.7 | 12.5 |
| windows per image goal | 0.274 | 0.273 | 0.274 | 0.273 |
| antennas / send windows per window | 0.835 | 0.83 | 1 | 1 |
| satellites per window | 3.63 | 3.40 | 3.65 | 3.40 |
| first window opens | 52.3 | 51.4 | 54.2 | 51.4 |
| last window opens | 173 | 169 | 177 | 169 |
| window length | 80.04 | 80.04 | 80.04 | 80.04 |
| data | — | — | 34.5 | 29.2 |
| image utility | — | — | 23.6 | 24.7 |
| constant utility profiles (W ≥ 3) | — | — | 0.332 | 0.324 |
| time weight per image goal | — | — | 2.35 | 2.78 |
| utility weight | — | — | 5.65 | 5.47 |

`time_ipc2004` matches `time` (same tasks).

**Deviations:**
- Inherits `classical/ipc/satellite`'s deviations (instruments per satellite uniform in 1..3, so slightly fewer than IPC's 2.2).
- The IPC 2004 windows come from planner runs (window = the times its four images were taken in a plan); the generator replaces the plan by a per-satellite clock (start 20..60, 4..16 per image), which matches the window counts and times on average but not plan structure; window start times are rounded integers as in IPC. About 7% of IPC random utilities lie below 10; ours do not.
- The data bound min(300, 4000/O) approximates IPC's per-task tightness (0.02–0.3).
