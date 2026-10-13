# Status

Version 0.1.0, prototype. Everything below runs on synthetic data from a fictional pit. Nothing has been connected to a real site, real equipment or real users.

## Implemented

- Haul road graph with grades from elevations, loaded and empty speed limits, a grade-speed table and Dijkstra routing (`core/haul_core/network/`)
- Upper-stage linear program on SciPy HiGHS: loaded and empty flows with conservation, dig rates at a 92 percent planning utilisation, dump capacities, truck hours with an efficiency factor, the ROM calorific-value and ash band, a soft ROM minimum feed, a second stage that minimises trucks, binding constraints and the value of one more truck (`core/haul_core/plan/`)
- Lower stage: each empty truck goes to the face furthest behind its planned flow net of travel and half the predicted queue; simultaneous decisions are matched with the Hungarian method; loaded trucks go to the planned route furthest behind its share; every decision stores a reason, the candidates and the runner-up (`core/haul_core/dispatch/`)
- Fixed-assignment baseline with supervisor-style fallback to the nearest working face of the same material
- Fuel scheduling with a floor, a refuel window and a first-come-first-served bay-wait prediction, against the shift-change practice (`core/haul_core/fuel/`)
- Single-lane ramp reservations with clearance and headway, a physical entry gate that refuses opposing traffic, and loaded-uphill priority: a loaded truck books every climb on its route as it sets off, chained from one climb to the next, and displaces empty trucks that have not entered yet (`core/haul_core/traffic/`, `core/haul_core/sim/travel.py`)
- The 10/10/20 payload policy, a payload histogram, and reconciliation of weighed tonnes against plan and truck factors (`core/haul_core/payload/`)
- Sensor adapters and synthetic feeds for 1 Hz GPS, CCTV queue counts (excavators, fuel bay, intersections), weighbridge and on-board payload tickets and fuel telemetry; a vision-ready queue counter behind a detector protocol; congestion detection from GPS speeds confirmed by CCTV counts, which leaves out loading, dumping and fuel areas and attributes trucks stopped at a junction or passing bay to the single-lane ramp they hold for (`core/haul_core/sensors/`)
- SimPy 12-hour shift with truck and excavator breakdowns, re-planning on every equipment change, waves of trucks at shift start, ramp traffic and refuelling; KPIs; replications with common random numbers, 95 percent t-intervals and paired differences; two ablation policies that switch on fuel scheduling or ramp control alone (`core/haul_core/sim/`)
- Published synthetic results in `docs/results/`: the three-policy comparison, the ablation and two fleet sizes, with a test that recomputes their intervals and reruns the first replication of the comparison from the code
- FastAPI service: health with version, network, current plan with per-road flows, what-if plan, live state with operator names, decision list and detail, KPIs with series, payload report, site feeds with congestion alerts, policy comparison and ablation, a WebSocket stream of live frames, the error envelope and request ids; it serves the built web app (`api/haul_api/`)
- Web dashboard: live pit map with moving trucks, queues and ramp occupancy, KPI tiles, decision feed, truck card with its operator and the reason for its last dispatch, excavator board; decision log with full reasoning; haul plan with flow map, limits, blend gauges and what-if; payload compliance with the latest tickets; site feeds with a traffic-watch map, congestion alerts, CCTV counts, fuel telemetry and payload tickets; policy comparison with confidence intervals and the ablation; loading, empty, error and not-found states; layouts from 390 px to 1440 px without horizontal page scroll (`web/`)
- Command line `haul-sim plan` and `haul-sim compare` (`--ablation`, `--trucks`, `--hours`, `--replications`, `--seed`)

## Tested, and how

| Area | Tests | What they check |
| --- | --- | --- |
| Linear program | 14 in `core/tests/test_plan_lp.py` | Hand-computed optima for dig, dump and truck limits; the efficiency factor; calorific floor and ash ceiling; an impossible band with a reported shortfall; empty trucks crossing to the nearer face; stage-two truck counts; the demo pit's match point |
| Lower stage | 15 in `core/tests/test_dispatch.py` | Gap in minutes of planned digging; furthest-behind choice with runner-up and reason; size neutrality; travel and queue netting; the 30-minute cap; spare trucks start loading soonest; joint assignment beating sequential choice; a burst spreading over faces; destination choice and its wording when every route is ahead; fixed loops and fallback |
| Fuel | 10 in `core/tests/test_fuel.py` | Bay-wait prediction with nozzles and first come first served; floor, window and deferral; the shift-change rush; burn rates |
| Ramp safety | 9 in `core/tests/test_traffic.py` plus 6 in `core/tests/test_sim.py` | Opposing pushes, headway, loaded-uphill priority, no displacement of a truck already on the segment, the entry gate, stale bookings, a Hypothesis property test over 300 random booking sequences, and zero opposing overlaps in the recorded occupancy of all five policies and of five more seeds |
| Payload | 9 in `core/tests/test_payload.py` | Exactly 10 percent above 110 passes, more fails, any load above 120 fails, boundaries at 110 and 120, mean above target, bands, histogram, plan integration across plan changes, reconciliation |
| Simulation and results | 18 in `core/tests/test_sim.py` (6 of them the ramp checks above), 4 in `core/tests/test_replications.py`, 5 in `core/tests/test_published_results.py` | Same seed gives the same shift; common random streams across policies; ramp control removes stops part way up a climb while trucks still hold at the face; fuel scheduling cuts the bay wait; each ablation policy switches on one mechanism; fuel never negative; tonnes reconcile with tickets; every decision has a reason; Hungarian matching at shift start; re-planning on breakdowns; the t-interval against a hand computation; paired differences; the published intervals follow from the published runs, and the first published replication of each compared policy reruns to the same KPIs |
| Sensors and congestion | 7 in `core/tests/test_sensors.py`, 5 in `core/tests/test_congestion.py` | Adapters and their errors, 1 Hz GPS within noise, CCTV coverage, ticket round trip with a time cut-off, the vision counter; slow GPS confirmed by a camera, trucks being served left out, a hold at a junction counted against its ramp, the nearest road elsewhere, free speed over both directions loaded and empty |
| Network, logs, CLI, repository text | 14 in the remaining core test files | Grades and routing, invalid networks, JSON log lines with redaction, the version source, both CLI commands and the ablation flag, no em or en dash, Markdown list punctuation |
| API | 25 in `api/tests/` | Health and request ids, network, plan and road flows, what-if and its validation errors, live state with operator names, decision filters and detail, not-found envelopes, KPIs and payload, site feeds and congestion thresholds, the shared half-minute report, the comparison lifecycle and its cache, published and computed sources, the ablation, the WebSocket frame, the internal-error envelope without exception text, the replay clock, settings and the local `.env` file, serving the built web app |
| Web | 43 in `web/src/**/*.test.ts(x)` | Formatting, scales, geometry, truck states, the API client's error mapping, logger redaction including phone numbers and operator names, 15 contrast pairs including pill text on its tint, KPI tile, error state, pit map rendering, live KPI tones, the truck card's operator and decision link, site feed tiles and congestion alerts, policy verdicts and the ablation rows |

Latest local run (2026-10-14, Windows 11, Python 3.12.15, Node 24.19): 135 Python tests passed (`npm run test:py`: 110 core, 25 API), 43 web tests passed (`npm run test:web`), Ruff and Biome clean, mypy strict clean on 73 files, TypeScript clean, production build passed, `docker compose config` valid.

## Synthetic results

Ten paired 12-hour shifts per policy, 24 trucks, seed 2026, common random numbers (`npm run results`, files in `docs/results/`). Paired differences against fixed assignment, mean with the 95 percent interval:

| Measure | Dynamic dispatch | Dynamic + fuel scheduling + ramp control |
| --- | --- | --- |
| Tonnes per hour | +211 (148 to 275) | +216 (158 to 273) |
| Excavator idle, percentage points | -1.3 (-2.5 to -0.1) | -1.3 (-2.5 to -0.1) |
| Queue minutes per truck per shift | +10.0 (3.3 to 16.8) | +8.5 (2.1 to 14.9) |
| Fuel-bay wait per refuel, minutes | +0.1, inconclusive | -6.1 (-7.9 to -4.2) |
| Loaded trucks stopped part way up a climb, per shift | -1.9, inconclusive | -27.0 (-30.0 to -24.0) |
| Loads above 110 percent of target, percentage points | -0.26 (-0.33 to -0.18) | -0.23 (-0.34 to -0.13) |
| Coal tonnes in hours inside the quality band, percentage points | -3.7, inconclusive | -5.0, inconclusive |

Fixed assignment averaged 6,741 t/h, a fuel-bay wait of 6.2 minutes per refuel and 27.1 loaded stops part way up a climb per shift. The payload measure changes only because the policies send trucks to different faces; dispatch does not change how a face loads.

Ablation against dynamic dispatch on the same shifts (`haul-sim compare --ablation`):

| Measure | Fuel scheduling alone | Ramp control alone | Both |
| --- | --- | --- | --- |
| Tonnes per hour | +14, inconclusive | -7, inconclusive | +4, inconclusive |
| Fuel-bay wait per refuel, minutes | -6.1 (-7.9 to -4.4) | -0.1, inconclusive | -6.1 (-7.9 to -4.4) |
| Loaded trucks stopped part way up a climb | -0.8, inconclusive | -25.1 (-29.6 to -20.6) | -25.1 (-29.6 to -20.6) |

Fleet size (`haul-sim compare --trucks 20` and `--trucks 28`), tonnes per hour against fixed assignment:

| Trucks | Fixed assignment | Dynamic dispatch | Dynamic + fuel + ramp |
| --- | --- | --- | --- |
| 20 | 6,182 | +289 (248 to 331) | +240 (198 to 283) |
| 24 | 6,741 | +211 (148 to 275) | +216 (158 to 273) |
| 28 | 7,097 | +61, inconclusive | +74 (5 to 142) |

These are simulation outputs on a fictional pit, not measured performance.

## Not validated

- Real hardware and feeds: no GPS, CCTV, weighbridge, on-board payload or fuel system has been connected; the adapters parse invented message formats
- Real data: the pit geometry, speeds, dig rates, payload spread, breakdown rates, fuel burn and coal qualities are assumptions, not survey or historical data
- Real users: no supervisor or planner has used the dashboard, and no dispatch decision has been followed on a site
- Production: no authentication, persistence, high availability, deployment, load test or security review; the Docker files are validated with `docker compose config` only
- A vision model for queue counts: only the interface and a fake detector exist
- Congestion detection against real traffic: the thresholds are design choices, not tuned on site data

## Known limits

- The simulation is not calibrated against observed shifts, so its policy differences show the mechanism, not an expected gain
- One truck class with one payload target; the plan mixes coal and overburden tonnes in one objective
- The lower stage tracks tonnes, not the realised blend, so hourly coal-in-band compliance is no better than fixed loops in the runs above
- Dynamic dispatch raises queue minutes per truck while it lowers excavator idle; the score weights were chosen by comparing a few variants during development, not by a systematic search, and those runs are not scripted in the repository
- With 20 trucks, scheduled refuelling and ramp control give back part of the dynamic dispatch gain (+240 against +289 t/h)
- The shift-change baseline pushes part of its refuelling into the next shift, which a single simulated shift does not count; scheduled refuelling pays for more refuels inside the shift
- A loaded truck held part way up a climb costs a fixed 0.4-minute restart; the model has no tyre, drivetrain or rollback cost, so the ramp-control benefit is counted only in stops and minutes
- Breakdowns take effect at the next decision point or load, not mid-segment
- Trucks queue at a node, not along the road, and travel times have no road-level interaction, so congestion alerts come mainly from trucks holding at ramp junctions and passing bays
- The live view replays a precomputed shift; there is no live input path from sensors to the dispatcher
- Operator names are invented for the demo screens
