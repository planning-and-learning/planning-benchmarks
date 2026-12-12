# Temporal IPC generators

Generators for the IPC 2002-2014 temporal-track domains, one package per domain. Each covers
every set in `data/temporal/ipc<year>/` whose tasks share one domain file; `variant` picks the
set where a domain has several (each package's `README.md` lists them, with its parameters,
distribution and a comparison with the reference tasks). Sets with a domain file per task
(the `*-compiled-*` sets, airport/openstacks/parc-printer/trucks `*-strips`) have no generator,
as for classical Pathways. All output is lowercase and each `domain*.pddl` is the reference
domain file.

| generator | reference sets | generator source |
|---|---|---|
| airport | ipc2004/airport-temporal-adl, airport-temporal-time-windows-adl | reconstruction from the IPC tasks (synthetic maps) |
| crew_planning | ipc2008/crew-planning-temporal-satisficing-strips, ipc2011/crew-planning-temporal-satisficing | port of `crewplanning/output.ml` |
| depots | ipc2002/depots-time-{automatic,hand-coded}, ipc2002/depots-time-simple-{automatic,hand-coded} | wrapper of classical/ipc/depots (`depots.cc`) + temporal fluents |
| driverlog | ipc2002/driverlog-time-{automatic,hand-coded}, ipc2002/driverlog-time-simple-{automatic,hand-coded}, ipc2014/driver-log-temporal-satisficing | wrapper of classical/ipc/driverlog (`dlgen`) + temporal fluents |
| elevators | ipc2008/elevator-temporal-satisficing-strips, ipc2011/elevator-temporal-satisficing, ipc2008/elevator-temporal-satisficing-numeric-fluents | wrapper of classical/ipc/elevators (`generate_pddl.c` temporal/numeric mode) |
| floortile | ipc2011/floor-tile-temporal-satisficing, ipc2014/floor-tile-temporal-satisficing | wrapper of classical/ipc/floortile |
| map_analyzer | ipc2014/map-analyzer-temporal-satisficing | reconstruction (after citycar) |
| match_cellar | ipc2011/match-cellar-temporal-satisficing, ipc2014/match-cellar-temporal-satisficing | reconstruction |
| model_train | ipc2008/model-train-temporal-satisficing-numeric-fluents | reconstruction |
| openstacks | ipc2006/openstacks-time, ipc2006/openstacks-metric-time, ipc2008/openstacks-temporal-satisficing-adl, ipc2008/openstacks-temporal-satisficing-adl-numeric-fluents | wrapper of classical/ipc/openstacks + reconstruction |
| parking | ipc2011/parking-temporal-satisficing, ipc2014/parking-temporal-satisficing | wrapper of classical/ipc/parking |
| pathways | ipc2006/pathways-metric-time | wrapper of numeric/ipc/pathwaysmetric (port of pddl-generators pathways/main.c) |
| pegsol | ipc2008/peg-solitaire-temporal-satisficing-strips, ipc2011/peg-solitaire-temporal-satisficing | wrapper of classical/ipc/pegsol |
| pipesworld_notankage | ipc2004/pipesworld-no-tankage-temporal-strips, ipc2004/pipesworld-no-tankage-temporal-deadlines-strips | reconstruction (wraps classical/ipc/pipesworld_notankage) |
| pipesworld_tankage | ipc2004/pipesworld-tankage-temporal-strips, ipc2006/pipesworld-metric-time, ipc2006/pipesworld-metric-time-constraints | reconstruction (wraps classical/ipc/pipesworld_tankage) |
| road_traffic_accident_management | ipc2014/road-traffic-accident-management-temporal-satisficing | reconstruction |
| rovers | ipc2002/rovers-time-{automatic,hand-coded}, ipc2002/rovers-time-simple-{automatic,hand-coded}, ipc2006/rovers-metric-time | port of `rovgen -t`/`-s` (reuses `classical/ipc/rovers`) |
| satellite | ipc2002/satellite-time-{automatic,hand-coded}, ipc2002/satellite-time-simple-{automatic,hand-coded}, ipc2004/satellite-time-strips, ipc2004/satellite-time-time-windows-strips, ipc2004/satellite-complex-time-windows-strips, ipc2014/satellite-temporal-satisficing | port of `satgen -t`/`-s`/`-c` (reuses `classical/ipc/satellite`); IPC 2004 windows reconstructed |
| sokoban | ipc2008/sokoban-temporal-satisficing-strips, ipc2011/sokoban-temporal-satisficing | wrapper of classical/ipc/sokoban (multi-player, square/hex) |
| storage | ipc2006/storage-time, ipc2011/storage-temporal-satisficing, ipc2014/storage-temporal-satisficing, ipc2006/storage-time-constraints | wrapper of classical/ipc/storage + reconstruction |
| temporal_machine_shop | ipc2011/temporal-machine-shop-temporal-satisficing, ipc2014/temporal-machine-shop-temporal-satisficing | reconstruction |
| tpp | ipc2006/tpp-metric-time, ipc2006/tpp-metric-time-constraints | reconstruction (roads from classical/ipc/tpp) |
| transport | ipc2008/transport-temporal-satisficing-numeric-fluents | wrapper of classical/ipc/transport (city, two-cities) + reconstruction (hubs) |
| trucks | ipc2006/trucks-time, ipc2006/trucks-time-constraints, ipc2006/trucks-time-constraints-timed-initial-literals | port of pddl-generators trucks/trucks.c (-time, -constraint, -timetil) |
| turn_and_open | ipc2011/turn-and-open-temporal-satisficing, ipc2014/turn-and-open-temporal-satisficing | reconstruction |
| umts | ipc2004/umts-temporal-strips, umts-temporal-time-windows-strips, umts-flaw-temporal-strips, umts-flaw-temporal-time-windows-strips | reconstruction from the IPC tasks |
| woodworking | ipc2008/woodworking-temporal-satisficing-numeric-fluents | port of pddl-generators woodworking/temporal/create_woodworking_instance.py |
| zenotravel | ipc2002/zenotravel-time-{automatic,hand-coded}, ipc2002/zenotravel-time-simple-{automatic,hand-coded} | port of `zenogenerator.cc` (`-c`), classical/ipc/zenotravel for simple time |
