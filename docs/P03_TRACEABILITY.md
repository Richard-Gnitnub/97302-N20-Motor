# P03 engineering traceability

P03 is the candidate for a single driven axle on Bogie A. The supplied trial table is blank and the delivery records no owner approval. The [baseline manifest](../sources/P03-manifest.json) binds this revision to the source archive, the native model and the print files.

## Interfaces

FreeCAD entries below use internal object names from the [installed assembly](../sources/P03/97302_N20_Bogie_A_P03.FCStd). Fit requirements come from the [first-run notes](../sources/P03/START_HERE.md). Historic CAD measurements and physical trial status are recorded below.

| Interface | Documented requirement | Native objects | Manufacturing and fit route |
| --- | --- | --- | --- |
| Motor mount | N20 upright at the inboard axle, shaft down. Two M2 × 12 mm bracket screws into 4 mm across-flats M2 nuts. Install motor screws before the pinion and match the gearbox thread. Seat the flange flat and check housing clearance. | `ExactMotor`, `UprightMount`, `UprightMountTools`, `OpenCarrier`, `MotorBevel` | `P03_Upright_N20_Mount.stl` and `P03_Open_Carrier.stl` on the carrier plate. Use the supplied motor model as a fit witness for the purchased motor and fasteners. |
| Bogie-to-body mounting | Fit the A yoke seat from below with the retained crowns, sleeve and M3 retainer. Use two M2 × 10 mm screws with heads at most Ø3.0 × 1.2 mm. Fit the short cab and tank plates and provide structural attachments before loaded body trials. The one-piece R05 board fouls the upright motor. | `YokeSeatA`, `R02ADatumCrownLeft`, `R02ADatumCrownRight`, `R02APivotSleeve`, `DriveAPivotScrew`, `DriveAPivotNut`, `R02APivotBridge`, `R02ADatumLandLeft`, `R02ADatumLandRight`, `LocalCabPlateA`, `LocalTankPlate` | `P03_A_Yoke_Seat.stl` on the carrier plate. The short plates are native body-fit witnesses. Their structural attachments have no supplied print export. |
| Bearing pockets and centre travel | Fit six Ø2 × Ø5 × 2 mm bearings, original spacers and two sprung centre sliders. Tighten four M2 × 8 mm keeper screws evenly, then check wheelset freedom and centre return. Retain P02 travel on the free outer axle and centre sliders. | `OpenCarrier`, `AxleKeeper`, `DriveABearing1L/R`, `DriveABearing2L/R`, `DriveABearing3L/R`, `R02DriveACentreSliderL`, `R02DriveACentreSliderR` | `P03_Open_Carrier.stl` and `P03_Axle_Keeper.stl` on the carrier plate. The two `R05_R02DriveACentreSlider{L,R}.stl` files are loose [P02 reuse exports](../sources/P03/STL/Reuse_P02/). |
| Driven axle and bevel mesh | Use a Ø2 × 22.40 mm steel axle. If filing a D-flat, place it 0.75 mm from the shaft axis, Y+1.50 to +4.00 mm, and keep the journals round. Limit total lateral float to 0.06 mm. The 18T gear's rear face is nominally Y+3.85 mm, with 0.30 mm to the adjacent bearing. The 15T pinion hub ends about 5.65 mm below the flange. The matched 90° pair uses 0.50 mm module, 20° pressure angle and 1.75 mm face width. | `DrivenDAxle`, `AxleBevel`, `MotorBevel`, `BevelParameters`, `DriveABearing1R` and `DriveABearing1L` | `P03_BevelAxle.stl` and `P03_BevelPinion.stl` on the 0.2 mm gear plate. The driven steel axle is made or modified to the native witness. Deburr the printed D-bores and check retention and free hand rotation in both directions. |
| Installed running clearance | Check body fit against the short plates, with bogie swing and pickup routing. The plug and lead geometry define a route. Clips, strain relief and a service loop remain open. Verify loaded fit, removal and minimum curve in a physical trial. | `BodyWitness` containing `LocalTankPlate`, `LocalCabPlateA`, `R03BodyShellGearRelief`, `PickupRelocated`, `PickupFlex` and `PickupDCCLead`; moving `ExactMotor`, `UprightMount`, `OpenCarrier`, `AxleKeeper`, `YokeSeatA`, `MotorBevel` and `AxleBevel` | Check the printed bogie in the assembled body. Wiring restraints, service loop and body attachment pieces have no supplied print exports. Use direct wiring for the initial bench run as the release specifies. |

In the bearing names, `L/R` denotes the two separate left and right objects. The six P03 STL names map to the [stock exports](../sources/P03/STL/) and their live build items.

For research on bearing guidance, suspension load paths and drive articulation, see [Bogie chassis design research](BOGIE_CHASSIS_RESEARCH.md).

## CAD evidence

- The initial regression reopens the exact delivered assembly with the supplied custom bevel proxy and checks the assembly groups, gear links and selected geometry. Its reports identify the tested commit and candidate source.
- The [assembly verification](../sources/P03/P03_Assembly_Verification.json) identifies its upstream reference as `BR_Universal_Motor_Drive_R05.FCStd` (SHA-256 `f9d3419c5d4d1e86d806abbdcd1b1fa926b0e90283c08a7b05dcc35b9b3ce926`). The local R05 model matched that digest. The record also identifies the original motor STEP by hash. That separate STEP is absent from P03. The delivered P03 assembly has SHA-256 `e0d380c06cb1e33e89758847862be2195d259aaf24f9465c4288930d692bbbae`. The historic assembly check establishes source provenance and records sampled travel. It does not bind those results to the delivered P03 model's bytes.
- The [saved model sweep](../sources/P03/Verification/P03_Saved_Model_Sweep.json) reports no interference at 13 poses. The minimum recorded shell clearance is 0.724 mm at the mount and 1.017 mm at the motor. The [bevel mesh check](../sources/P03/Verification/P03_Bevel_Mesh_Check.json) reports 39 samples with zero intersection and a smallest sampled clearance of 0.01211 mm at a −0.03 mm driven-axle offset. These archived checks lack an embedded model digest.
- The [pickup clearance record](../sources/P03/Verification/P03_Pickup_Clearance.json) describes 13 sampled poses and includes earlier R05 geometry witnesses, including the infilled running board. It lacks an embedded P03 model digest. Installed wire fit and service routing remain physical trials.

## Manufacturing evidence

- The [carrier slice](../sources/P03/Verification/P03_Carrier_Slice_Check.json) binds the 0.4 mm nozzle, 0.12 mm layer profile to the delivered carrier 3MF and its four source STLs by SHA-256. The report records nominal layer contact, including the flagged mount and carrier layers. Check the cooled print for finish and fit.
- The [bevel gear slice](../sources/P03/Verification/P03_Gear_Slice_Check.json) binds the 0.2 mm nozzle, 0.08 mm layer profile to the delivered gear 3MF and its two source STLs by SHA-256. All sampled tip and gap rays survived in that digital slice. The bevel mesh record describes shortened tips in an earlier 0.4 mm gear slice. That prior plate and its digest were not supplied.
- The two P02 slider STLs ship as loose exports without a delivered slice record. The new inventory check verifies the two 3MFs and all eight STLs. The deliberate omission case exercises a missing printable part while leaving the part definitions in the copied plate.

## Physical evidence

All statuses below apply to the exact P03 candidate in the [manifest](../sources/P03-manifest.json). The [delivered trial sheet](../sources/P03/START_HERE.md#fit-for-the-first-run) has no measured results. The slice and CAD reports cover digital checks.

| Physical trial | Status | Evidence to capture |
| --- | --- | --- |
| Print and part inspection | `NOT RUN` | Inspect gear tips, D-bores, spring guides, fastener recesses and flagged overhangs after cooling. |
| Bench assembly and fits | `NOT RUN` | Check the seated motor, gear and shaft fits, neutral gear locations, driven-axle float, wheelset freedom and centre spring return with the keeper tightened. |
| Single-bogie running | `NOT RUN` | Record hand rotation in both directions, motor-alone and assembled current at the same voltage, light-load crawl, wear, noise and gear retention. |
| Loaded body fit and minimum curve | `BLOCKED` | Complete structural body attachments and wire restraint. Record swing, wiring clearance, service removal and track behaviour with the reduced axle float. |
| Installed two-motor running | `BLOCKED` | P03 supplies Bogie A. A separate Bogie B build and an installed two-motor trial are required. |

For any trial, record the tested Git commit, model and print-file digests, reused part revision, hardware and actual print settings alongside measurements and photos. Attribute any earlier result to the revision and parts that produced it.
