# Insulated wheelset R01

The current Class 37 tyre design uses [MMRS Figure 3A in the R02 Manchester study](MMRS_MANCHESTER_PROFILE_STUDY.md). See the [0.005 mm Makera rotary study](MAKERA_R02_ROTARY_STUDY.md) for the simulated finish and flange comparison. The R01 design below records the earlier Code 110 concept and its trial inputs. The [first R02 steel tyre plan](R02_CARVERA_FIRST_TYRE.md) covers the mandrel, cut order and inspection.

[Open the FreeCAD wheelset study](Wheelset_R01_Concept.FCStd). The first iteration is a free outer wheelset with two steel tyres, two printed insulating centres and one plain Ø2 mm brass axle. It plugs into the [complete wheelset module](../bogie/README.md) of the modular bogie. The separate [P03 chassis trial](../../sources/P03/START_HERE.md#fit-for-the-first-run) uses its delivered wheelset arrangement.

## Track interface

The model keeps P03’s Ø14.333 mm tread, 14.50 mm back-to-back, 13.50 mm across the inner hub faces and Ø2 × 22.40 mm axle envelope. The first trial assumes British OO on 16.5 mm track, so it uses the NMRA HO track and wheel limits. The NMRA OO row describes approximately 19.1 mm track. The 2026 S-4.2 HO limits are 14.38–14.61 mm for back-to-back and 15.14–15.37 mm for check gauge. The actual turnout and measured check gauge determine the final press fixture setting. [NMRA S-3.2 track](https://www.nmra.org/sites/default/files/standards/sandrp/Mech/S/s-3.2_track_standard_scale.pdf#page=11) · [NMRA S-4.2 wheels](https://www.nmra.org/sites/default/files/standards/sandrp/Mech/S/s-4.2_wheels_standard_scale.pdf#page=10)

| RP-25 Code 110 reference | Nominal mm |
| --- | ---: |
| Tyre width `N′` | 2.794 |
| Flange width `T` at the gaging plane | 0.762 |
| Tread width `W` at the gaging plane | 2.032 |
| Flange depth `D′` | 0.635 |
| Gaging height `P` | 0.254 |
| Radii `R1`, `R2`, `R3` | 0.3556, 0.4572, 0.4572 |

R01 uses the published July 2009 Code 110 reference with the allowed flat tread. The native section uses tangent blends across the flange crest as a construction choice. Check the full contour before cutting a production tyre, including the gaging plane and the maximum flange width. The 14.50 mm setting gives a nominal 15.262 mm wheel check gauge. A 14.40 mm study setting gives 15.162 mm if the intended turnouts call for DOGA Intermediate dimensions. [NMRA RP-25 drawing](https://intermountain-railway.com/ho/RP-25-2009.07.pdf) · [DOGA Intermediate wheel dimensions](https://doubleogauge.com/wp-content/uploads/2021/12/DOGA-Intermediate-Wheel-standards.pdf)

At 14.50 mm back-to-back the candidate extends 0.494 mm farther outboard per side than the P03 wheel witness. Nominal axle-end projection is 1.156 mm per side. With the R01 tyres at the free outer axle, the smallest sampled distance to the P03 carrier, drive and body witnesses was 0.657 mm to the keeper. The CAD sample covered 0 and ±0.15 mm sideplay, with body clearance checked at 0 and ±7.475° yaw. Full installed motion, sideframes, brake rigging and physical wipers still need clearance checks.

## Wheel construction

See the [Carvera Pro wheel manufacture study](CARVERA_WHEEL_MANUFACTURE.md) for a proposed fourth-axis fixture and steel tyre qualification trial.

Turn the tyre bore and running surface concentric. The concept uses a Ø12 mm bore and an axial shoulder to locate the printed centre. Press the centre in from the back, leaving exposed steel for a wiper. The model uses nominal contact at both press fits. Establish the two interferences independently with coupons in the actual material and print orientation, using a measured tyre bore and actual axle stock. Record insertion force, retention after dwell and any cracking or distortion.

Start with press-on centres on plain brass journals and a back-to-back fixture. A screw-retained variant can use the same tyre and centre envelope if a plain register centres the wheel, a torque feature carries drive and the isolated fastener supplies axial retention. Keep the bearing journals round. Qualify a driven brass axle separately against the P03 steel axle, D-flat, gear retention, mesh and axial float.

The insulating centre separates each tyre from the axle. Use independent left and right wipers on exposed steel and route the leads through the pickup module. Verify tyre-to-axle and tyre-to-tyre isolation on the bare wheelset, then check each wiper circuit with the harness installed.

## Trial sequence

1. Establish each press fit and the concentric assembly method using coupons. Record the steel bore, axle stock, print settings and press results.
2. Assemble one free outer wheelset. Measure back-to-back, check gauge in both directions, tread runout and back-face runout. Repeat the retention and isolation checks after cycling.
3. Check wheel contact, bearing freedom, pickup clearance and passage through the tightest curve and representative turnout before replicating the wheelset. Qualify centre-slider return before adding the driven axle variant.

Physical trials are `NOT RUN`. Dimensions in the FreeCAD study are design inputs for review. Rebuild a study at a fresh path with the project's native FreeCAD runtime.

```bash
mkdir -p reports
bash scripts/freecad_runtime.sh development/wheelset/build_wheelset.py \
  reports/Wheelset_R01_rebuilt.FCStd --back-to-back 14.50 --seat-diameter 12.0
```
