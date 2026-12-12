# road_traffic_accident_management (temporal/ipc)

Police cars certify accidents, fire brigades untrap victims and put out burning cars, ambulances bring victims to hospitals and tow trucks bring cars to garages, on a road map around Huddersfield.

## Source

- **Domain:** Road Traffic Accident Management (RTAM), IPC 2014 temporal satisficing track
- **Generator:** reconstruction from the IPC tasks (no generator was published); the map, stations, speeds and the round-robin placement of vehicles are those of every IPC task
- **Reference tasks:** `data/temporal/ipc2014/road-traffic-accident-management-temporal-satisficing`

## Parameters

| parameter | meaning | reference range |
|---|---|---|
| `num_accidents` | accidents (and accident locations) | 4–10 |
| `num_victims` | accident victims | 5 · accidents + 10 (30–60) |
| `num_cars` | crashed cars | 25–57 |
| `num_ambulances` | ambulances | 1, 4, 7 |
| `num_fire_brigades` | fire brigades | 1, 3, 5 |
| `num_police_cars` | police cars | 1, 3, 5, 7, 9, 11 |
| `num_tow_trucks` | tow trucks | 3, 7, 11 |

## Distribution

### Objects
`accident0..`, `accident_location0..`, `acc_victim0..`, `ambulance0..`, `fire_brigade0..`, `police_car0..`, `tow_truck0..`, `car0..`; the fixed stations (2 fire stations, 4 police stations, 3 hospitals, 4 garages), 8 cities and 12 routes of the IPC map.

### Initial state
- Speeds: ambulance 1, police car 1.2, fire brigade and tow truck 0.8.
- Each accident location `in_city` a uniform town other than huddersfield and brighouse; the stations `in_city` their towns.
- The 12 routes `route_available` and `connects` both ways, each with `route-length` uniform in 2..10.
- Each victim at a uniform accident location, `uncertified`, `trapped` or `untrapped` with probability 1/2.
- Each car at a uniform accident location, `uncertified`, `on_fire` or `off_fire` with probability 1/2.
- Every vehicle `available`; the i-th vehicle of a type at station i mod k of its k stations (hospitals, fire stations, police stations, garages), in the IPC order.

### Goal
Every victim and car `delivered`, and every vehicle back at its station.

### Other
Metric `minimize (total-time)`. The `accident` objects are declared but unused, as in the IPC tasks. Name `rtam_<accidents>_<victims>_<cars>`.

## Comparison with reference tasks

All 20 tasks regenerated at their sizes, 10 seeds each:

| aspect | reference tasks | this generator |
|---|---|---|
| map, stations, speeds, vehicle homes, object section | identical | identical |
| trapped victims | 0.50 | 0.49 |
| burning cars | 0.51 | 0.52 |
| mean route length | 6.1 | 6.3 |

**Deviations:** the accident towns are uniform over the six towns the IPC tasks use (no IPC accident lies in huddersfield or brighouse); the IPC route lengths look uniform in 2..10 but come from few draws. The IPC problem names `RTAM_<accidents>_<level>_<victims>` encode a vehicle level that is not a function of the vehicle counts, so names use the car count instead.
