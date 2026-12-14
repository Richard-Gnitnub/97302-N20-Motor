# R02 Manchester tyre on the Makera fourth axis

An externally compensated 0.005 mm rotary pass cleared the working flange where Makera Studio’s original pass gouged it. This is a simulation against the saved [R02 FreeCAD model](Wheelset_R02_Manchester_Study.FCStd), with SHA-256 `d7b9faf0c866d198148645471665d30afa8f2b439c12534494f47c6660472136`. The [Manchester profile study](MMRS_MANCHESTER_PROFILE_STUDY.md#controlling-profile) defines the target contour and records the crest dimensions awaiting confirmation against a master.

## Rotary setup and compensation

The study uses Makera Studio 0.1.4.0, a Ø18 × 4 mm round blank and a virtual Ø0.40 mm ball-nose cutter. Each pass is one complete A-axis rotation at a fixed axial position. Studio’s native Vertical Rotary Carving operation generated 41 stations at 0.050 mm actual spacing even with 0.005 mm entered as the stepover. Replaying the saved path put the cutter about 0.04053 mm below the clearance required on the steep working flange. Sampling the CAD contour at the observed native pitch reproduced that error.

The external calculation uses the saved R02 section to find the minimum cutter-tip radius that clears the whole section within reach of the ball at each station. It then sets stations exactly 0.005 mm apart, with a 0.000010 mm radial guard before rounding the input upwards. The 407-ring version spans the tyre width. The 487-ring version extends the cutter’s axial access by 0.200 mm at each end so the ball can reach the back of the crest. This version assumes approach room beyond both faces. [Measurements and file hashes](evidence/r02-makera-rotary-study.json)

## Makera playback and flange comparison

Studio’s **Device** view played both imported paths offline and showed the cutter trace. A separate **CAM** preview used a copy of the Studio project with the 487-ring coordinates in its preview data. The preview removed a band from the simulated stock. A control that kept the cutter outside the blank left the stock intact. CAM playback is qualitative. The table comes from an independent ball-cutter sweep compared against the R02 section at 0.000050 mm axial intervals. [Makera local-preview documentation](https://wiki.makera.com/carvera/manual/software#h-1-file-management-and-selection)

| Path | Actual spacing | Working flange | Flange root | Extreme back edge |
| --- | ---: | ---: | ---: | ---: |
| Studio-generated pass, 41 rings | 0.050 mm | 0.04053 mm overcut | — | — |
| Compensated pass, 407 rings | 0.005 mm | Up to 0.00047 mm stock left | Up to 0.00071 mm stock left | Up to 0.10176 mm stock left |
| Compensated pass with end access, 487 rings | 0.005 mm | Up to 0.00047 mm stock left | Up to 0.00071 mm stock left | Up to 0.00559 mm stock left |

Both compensated sweeps cleared the sampled outer contour. The back edge accounts for the largest residual on the 487-ring pass. Physical steel cutting, workholding, bore and face operations, runout and turnout performance are `NOT RUN`. The [first R02 steel tyre plan](R02_CARVERA_FIRST_TYRE.md) records the proposed fixture, cut order and inspection.

![Radial section and error plots comparing the native working-flange gouge with the compensated rotary pass](views/r02-makera-flange-comparison.png)

## 0.050 mm on the finished wheel

The earlier 0.050 mm bottom allowance is radial stock for finishing. A uniform allowance of that size adds 0.100 mm on diameter. A 0.050 mm radial error on the finished flange is about 9% of its 0.5588 mm height above the R02 tread datum. Manchester Figure 3A gives the nominal geometry. [Manchester Figure 3A](https://mmrs.co.uk/wp-content/uploads/2015/01/Wheel-Fig3A.pdf)

DOGA Intermediate uses ±0.050 mm for its track check gauge and flangeway. To assess this wheelset, measure assembled back-to-back and both wheel check gauges, then check running and crossing support on the intended 16.5 mm turnout. [DOGA Intermediate track dimensions](https://doubleogauge.com/intermediate-track/)
