# woodworking (temporal/ipc)

Boards are cut into parts on saws, which are planed, ground, varnished or glazed on machines; durations grow with part sizes (numeric fluents `goal-size`, `board-size`).

## Source

- **Domain:** IPC 2008 temporal Woodworking (authors not named in the sources)
- **Generator:** port of pddl-generators `woodworking/temporal/create_woodworking_instance.py`, the IPC 2008 temporal generator; Python port in `generator.py`
- **Reference tasks:** `data/temporal/ipc2008/woodworking-temporal-satisficing-numeric-fluents`

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_parts` | parts | 3–12 for each task type |
| `task_type` | `sawing`, `painting` or `general` (upstream's three task kinds) | 10 tasks each |

## Distribution

### Objects
Machines of the seven kinds `highspeed-saw0 …`, `glazer0 …`, …: `sawing` has `parts // 5 + 1` highspeed saws and one saw only; `painting` one of each kind plus `ceil(N(0.3·parts, 1))` extra painters (spray-varnisher, glazer, glazer or immersion-varnisher); `general` one of each plus `ceil(N(0.4·parts, 1))` extra machines of uniform kind. The first `max(round(0.7·parts), 2)` of 6 colours, `max(round(0.25·parts), 2)` random woods of 7 (Python 2 rounding), parts `p0 …`, boards `b0 …`.

### Initial state
- Per part a random goal finish (treatment varnished/glazed, surface smooth/verysmooth, colour incl. `natural` except in painting, wood). Outside sawing a part is `available` with probability 1/5 with a random treatment, surface and colour not meeting its goal; otherwise `unused`. `goal-size` uniform 5–15.
- Unused parts of each wood are shuffled and packed four to a board of `ceil(sum · factor)` (`factor` 1.0 for sawing, 1.2 otherwise); board surface rough with probability 3/4.
- Colours of needed goals go to 60 % (varnished, glazed) or 30 % (treatment unspecified) of the matching painters; a painter without a colour gets a random one. Outside sawing: `grind-treatment-change` and `is-smooth` facts.

### Goal
Per part `available` plus: sawing, the wood with probability 1/2; painting, the colour; general, 2, 2, 2, 3 or 4 random properties.

### Other
`(:metric minimize (total-time))`. Name `wood-prob`; header comment with task type, parts and machines, like IPC.

## Comparison with reference tasks

Each reference task regenerated at its parts and task type, 10 seeds each (sawing / painting / general):

| aspect | reference tasks | this generator |
|---|---|---|
| machines | 3.1 / 9.4 / 10.1 | 3.1 / 9.6 / 10.5 |
| boards | 2.6 / 2.6 / 2.5 | 2.7 / 2.3 / 2.4 |
| board size | 26.5 / 28.6 / 34.0 | 27.8 / 30.9 / 29.8 |
| part size | 9.3 / 9.9 / 9.8 | 10.1 / 9.9 / 9.8 |
| parts initially available | 0 / 0.19 / 0.11 | 0 / 0.19 / 0.19 |
| parts with wood goal | 0.51 / 0 / 0.69 | 0.53 / 0 / 0.67 |
| parts with colour goal | 0 / 1 / 0.69 | 0 / 1 / 0.66 |
| `has-colour` facts | 0 / 13.2 / 10.0 | 0 / 13.1 / 10.6 |

**Deviations:**
- Sets (goal properties, colours of a machine) are iterated in sorted order and goal properties are listed in sample order, so fact order differs from the IPC files; the distribution is upstream's. Few available parts in the 10 general reference tasks (0.11 vs 1/5) is sampling noise of upstream's draw.
- Upstream prints an empty board list when every part starts available; the line is left out here.
- The random seed line of the IPC header comment is omitted.
