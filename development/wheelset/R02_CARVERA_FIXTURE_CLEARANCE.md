# R02 Carvera mandrel and cap clearance

[Open the editable FreeCAD fixture assembly](R02_Carvera_Rotary_Fixture.FCStd). The [saved R02 tyre](Wheelset_R02_Manchester_Study.FCStd) supplies the reference solid. Its SHA-256 is `d7b9faf0c866d198148645471665d30afa8f2b439c12534494f47c6660472136`. The flange back is X = 0 at the mandrel shoulder. Positive X points outboard along the A axis.

## Fixture model

| Feature | CAD value |
| --- | --- |
| Chuck shank and rear collar | Ø12 mm shank to X = −4 mm. Ø13 mm collar from X = −4 mm to the flange-back face. |
| Tyre register | Ø11.98 mm trial register, ending at X = 1.40 mm. The nominal Ø12 mm seat gives 0.020 mm diametral clearance. The bore step is 0.182 mm beyond the register. Turn the actual register to the measured seat. |
| Cap location and bearing land | Ø8 mm nose into a Ø8.03 mm location pocket. The cap relief leaves a Ø12.1–13.0 mm bearing band opposing the rear collar. |
| Axial screw | M4 × 8 with a Ø7 mm socket-head envelope. The tapped hole uses a simplified thread envelope in CAD. |
| Tall rear hardware | For the conditional holder check, the chuck and jaws stay at or behind X = −12 mm. The compact layout assumes no tailstock. |

The mandrel, cap and screw envelope are separate editable bodies driven by the **Fixture dimensions** spreadsheet. The R02 tyre is a fixed fit reference. The chuck plane and tool dimensions are assumptions for the check. Physical register fit, clamp force, slip and deflection remain untested. [First tyre cut plan](R02_CARVERA_FIRST_TYRE.md)

## Makera Studio playback

In Studio 0.1.4.0, the saved 487-ring path played through with the FreeCAD fixture mesh visible alongside the cutter. The preview project uses a Ø15.551 mm cylinder as an upper bound for semi-finished stock. This is display and stock-simulation evidence. To check automated fixture detection, the same fixture mesh was raised 14 mm into the tool assembly. FreeCAD/OCCT measured 22.526 mm³ of cap-to-nose overlap at the control pose, and Studio completed playback without a visible warning. Use the independent swept-envelope results below for fixture clearance. [Verification record and file hashes](evidence/r02-rotary-fixture-clearance.json)

## Swept clearance

The check replays the [saved 487-ring finish](MAKERA_R02_ROTARY_STUDY.md), with actual 0.005 mm axial spacing. It covers each full turn, all entries and retracts, and the links between rings at the programmed clearance height. The ball is Ø0.40 mm. The tip-to-holder-nose distance is **12.0 mm**, adopted from the study tool definition. The holder uses the published Makera CAD/CAM profile with a maximum Ø16.6 mm envelope. A 0.015 mm offset allowance covers eccentricity within the nominal cap locating clearance. [Makera holder profile](https://github.com/MakeraInc/CarveraProfiles/blob/main/CAM_Post_Processors/Fusion360-profiles/Tool%20Files/hsmlib/Makera%20Other%20Tools.hsmlib)

| Checked pair | Minimum clearance |
| --- | ---: |
| Ball to mandrel, cap or screw | 0.296 mm to the cap |
| Ø3.175 mm shank to the fixture | 2.296 mm to the cap |
| Holder nose to the fixture | 12.296 mm to the cap |
| Ø16.6 mm holder to the rear chuck envelope conditional on X ≤ −12 mm | 3.501 mm |
| Tool shoulder to a cylindrical upper bound on the semi-finished tyre with 0.050 mm radial stock | 0.236 mm |

The closest cap pass is at X = +2.231 mm, beyond the outboard face. Tall rear hardware approaching closer than X = −8.499 mm can enter the holder envelope. The analytical sweep uses enclosing cylinders for the rotating geometry and a sphere or enclosing sections for the tool. An independent interference control moved the rear chuck proxy to X = −8 mm and detected holder overlap. The actual chuck position, holder, stick-out, any tailstock and the machine enclosure still require measurement. Roughing and tool-change motions are outside this pass. The physical clearance trial remains `NOT RUN`.

![Minimum cutter-to-cap and holder-to-chuck-proxy gaps](views/r02-rotary-fixture-clearance.png)

Verify the editable assembly or export the fixture mesh in the coordinate frame of the saved Studio path.

```bash
bash scripts/freecad_runtime.sh development/wheelset/build_r02_rotary_fixture.py --verify \
  --studio-stl reports/r02-rotary-fixture/R02_Fixture_Studio_mm.stl
```
