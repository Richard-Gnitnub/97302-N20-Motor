# Physical trial records

Use a fresh copy of each record for a trial. Keep the completed record with its raw measurements and photos. Record the commit and the SHA-256 of the CAD, print inputs and actual sliced job used. If an inspection fails, retain the measured result and identify the changed setup in the next record.

## P03 chassis bench trial

Use the delivered P03 wheelset arrangement and steel driven axle. Follow the [P03 first-run assembly instructions](../sources/P03/START_HERE.md#fit-for-the-first-run). Identify parts from the [P03 source manifest](../sources/P03-manifest.json).

| Record | Actual setup |
| --- | --- |
| Date, operator and tested Git commit | |
| P03 assembly and carrier and gear plate SHA-256, plus sliced job SHA-256 | |
| Printer, slicer version and material, brand and batch | |
| Carrier plate nozzle, layer height, orientation, walls and supports | |
| Gear plate nozzle, layer height, orientation, walls and supports | |
| N20 motor, wheelset and bearing IDs, axle, shims and reused parts | |
| Gauges, supply voltage and current limit | |

The supplied carrier plate uses a 0.4 mm nozzle and 0.12 mm layers. The supplied gear plate uses a 0.2 mm nozzle and 0.08 mm layers. Both use Bambu PLA Basic, Arachne and supports off. Record the settings actually used for each plate.

| Check in order | Status | Measured result or evidence |
| --- | --- | --- |
| Inspect cooled gear tips and bores, spring guides, bracket ends and fastener recesses | `NOT RUN` | |
| Check all wheelsets turn freely and the sprung centre returns with the keeper tightened evenly | `NOT RUN` | |
| Check motor flange seating, pinion housing clearance, gear positions and retention on flats | `NOT RUN` | |
| Measure total driven-axle lateral float against the P03 maximum of 0.06 mm | `NOT RUN` | |
| Turn the mesh through several revolutions by hand in both directions and check for tight spots | `NOT RUN` | |
| Once hand rotation is free, use direct wiring and a current-limited supply. Compare bare-motor and assembled current at the same voltage in each direction | `NOT RUN` | Fwd bare / assembled, rev bare / assembled |
| Observe light-load crawl, noise, wear and gear movement | `NOT RUN` | |
| Check loaded body fit, removal, bogie swing and minimum curve after structural attachments and wire restraint are fitted | `BLOCKED` | |

## R01 free outer wheelset trial

Test one free outer wheelset after qualifying both press interfaces. The [R01 design record](../development/wheelset/README.md#trial-sequence) describes the nominal geometry and trial sequence. Decide the fixture setting from the intended track and turnout.

| Record | Actual setup |
| --- | --- |
| Date, operator, Git commit, R01 CAD SHA-256 and print input and sliced job SHA-256 | |
| Steel tyre source, measured bore for each tyre and measuring tool | |
| Brass stock source, measured axle diameter at both seating positions and measuring tool | |
| Target track gauge, turnout make and model, tightest curve radius and chosen wheelset gauge setting | |
| Printer, slicer, nozzle and layers, centre material and batch, print orientation and fixture | |

| Check in order | Status | Measured result or evidence |
| --- | --- | --- |
| Qualify each press fit with the actual stock and intended print settings | `NOT RUN` | Record measured mating diameters, insertion force, retention after dwell, dwell length and cracks or distortion for tyre–centre and centre–axle separately. |
| Measure assembled back-to-back, check gauge in both directions, radial tread runout and axial back-face runout | `NOT RUN` | Record readings, gauge method and any wheel movement. |
| Test electrical isolation between tyres and from each tyre to the brass axle | `NOT RUN` | Record readings and meter range. Repeat retention and isolation after cycling. |
| Check bearing freedom and wheel contact, then pass the intended curve and turnout in both directions | `NOT RUN` | Record track and load configuration, direction and any contact or derailment. |
| Verify separate pickup paths when wipers are installed | `BLOCKED` | Record each wiper's continuity and isolation with the harness fitted. |
