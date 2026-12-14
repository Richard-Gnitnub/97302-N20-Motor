# R01 wheel manufacture study using a Carvera Pro

Use [MMRS Figure 3A](MMRS_MANCHESTER_PROFILE_STUDY.md) for the current Class 37 tyre profile. The R01 notes below record the earlier Code 110 fixture study. The [0.005 mm Makera rotary study](MAKERA_R02_ROTARY_STUDY.md) records the R02 finishing simulation and flange comparison. Update the workholding and tool reach for R02 after qualifying its contour master.

**Status** `NOT RUN`. This study covers the steel tyres for the R01 free outer wheelset. It assumes the full-size Makera Carvera desktop mill and a compatible fourth-axis module. Confirm the exact machine and rotary revision before designing the fixture. Makera documents simultaneous rotary milling and lists steel as suitable for limited use. The tyre process needs its own material and repeatability evidence. [Carvera specifications](https://www.makera.com/products/carvera) · [Fourth-axis module](https://www.makera.com/products/carvera-4th-axis-module)

## Source demonstration

Makera's 4 March 2026 tutorial makes a tailstock support on a **Carvera Air**. The description lists brass and 6061 aluminium. The video shows a flat-bed setup and boundary scan, proceeds through milling and final cutout, then shows the part and rotary assembly. Its evidence applies to fixture manufacture and setup. [Makera tailstock support tutorial](https://www.youtube.com/watch?v=2UFUMSbSxOs)

| Video reference | Application to the tyre study |
| --- | --- |
| [0:18 Calibration and boundary scan](https://www.youtube.com/watch?v=2UFUMSbSxOs&t=18s) | Confirm the fixture footprint. Verify the rotary centreline and holder clearance separately with the proposed blank, chuck and tailstock. |
| [0:28 Roughing](https://www.youtube.com/watch?v=2UFUMSbSxOs&t=28s), [0:38 finishing](https://www.youtube.com/watch?v=2UFUMSbSxOs&t=38s) and [1:32 cutout](https://www.youtube.com/watch?v=2UFUMSbSxOs&t=92s) | Plan stock removal, finish and release as separate operations. Keep the thin ring positively retained through release. |
| [1:48 Finished support and rotary setup](https://www.youtube.com/watch?v=2UFUMSbSxOs&t=108s) | Evaluate tailstock support for a protruding blank or arbor. Register the tyre from its bore and back face. |

## Candidate setup

Use the nominal **Ø12 mm seat bore** as the radial datum and the **tyre back face** as the axial datum. The R01 study calls for a **Ø14.333 mm tread** and **2.794 mm tyre width**. This leaves about **1.17 mm** of radial steel above the main seat at the tread. Use a supported blank or a registered arbor that locates the bore without squeezing the finished ring. Verify arbor runout near the chuck and at the working end. Check alignment again with the tailstock engaged. [R01 wheel geometry](README.md#track-interface) · [Makera setup and clearance guidance](https://www.makera.com/blogs/cnc-projects/tips-and-tricks-for-making-multi-sided-cnc-projects)

Study how to establish the bore, shoulder and back-face datum before finishing the tread and flange. If the part needs a second setup, re-register from the finished bore and back face and measure the transfer error. Simulate the full cutter and holder envelope to check access to the shoulder and flange root and clearance from the chuck, fixture and tailstock. Use the R01 Code 110 profile as the comparison contour. [R01 wheel construction](README.md#wheel-construction)

## Qualification

1. Prove registration, cutter access and retained release on a soft-metal coupon. Repeat with the intended steel grade to establish finish and dimensional repeatability.
2. Inspect the released steel ring for bore diameter and roundness, shoulder position, tread diameter, axial width and flange contour at the gaging plane. Measure tread radial runout and back-face axial runout on an independent arbor. Compare dimensions before and after release to check for clamp distortion.
3. Make a matched pair once the steel measurements are repeatable. Record the CAD revision, machine, rotary module, steel grade, fixture and actual CAM file. Repeat runout after pressing in the centres, then record retention, electrical isolation and turnout passage. Set working tolerances from the intended track and measured fit. [R01 physical trial record](../../docs/TRIAL_RECORDS.md#r01-free-outer-wheelset-trial)
