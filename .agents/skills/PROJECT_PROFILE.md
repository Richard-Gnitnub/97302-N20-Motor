# 97302 N20 bogie project profile

Preserve the delivered [P03 assembly and manufacturing files](../../sources/P03/) under their [manifest](../../sources/P03-manifest.json). Treat P03 as the physical trial baseline. Use the [R01 assembly](../../development/bogie/Bogie_Assembly_R01.FCStd) to inspect the five installed modules and their interfaces. Its `P03SourceObject` properties identify the copied solids. The [R01 bogie builder](../../development/bogie/build_bogie.py) reproduces that reviewed layout from the preserved P03 bytes.

## Select the editable route

For original P03 construction, copy the full `sources/P03/` folder to a fresh working location outside `sources/` and run [Open_P03.FCMacro](../../sources/P03/Open_P03.FCMacro) from the copy in FreeCAD. It loads the gear proxy from the same directory. Save candidate revisions outside `sources/` and retain their proxy modules beside the model. P03’s four `Part::Cut` objects link fixed stock and tool solids. For a change to one of those inputs, rebuild the affected solid with editable construction and relink the cut.

| Module | Construction route | Check when affected |
| --- | --- | --- |
| Subframe | Use the P03 `OpenCarrier` and `AxleKeeper` cuts and their stock and tool links. | Bearing pockets, keeper seating, centre slider travel, bracket fasteners and bolster seating. |
| Bolster | Use the `YokeSeatA` cut and its stock and tool links in the P03 copy. Crowns, pivot hardware and the short body plates are retained references. Create editable features for any new body attachment. | Crown and sleeve seats, load path, lift retention, swing and fitted body clearance. |
| Complete wheelsets | Use P03 for the delivered axle, bearing, wheel and slider geometry. The driver’s `DrivenDAxle` is an exact D-flat witness. For the separate free-outer study, edit [build_wheelset.py](../../development/wheelset/build_wheelset.py). The [generated FCStd](../../development/wheelset/Wheelset_R01_Concept.FCStd) has separate solids and sections with read-only dimension values. | Back-to-back and check gauge for the intended track, runout and tyre envelope, journal and slider fit. Keep the tyre-to-centre and centre-to-axle fit allowances separate. |
| Drive | Use the `UprightMount` cut for bracket construction and edit the shared `BevelParameters` for the gear pair in the P03 copy. The two bevels recompute together. Use `ExactMotor` and `DrivenDAxle` as fit references for the actual parts. | Motor flange seating, paired gear mesh, the D-bores, driven-axle float, bearing gap and gear clearance through rotation. |
| Pickups | Use P03’s `PickupRelocated`, `PickupFlex` and `PickupDCCLead` as route references. Start editable wipers, clips and restraints as separate parts. | Left/right isolation, wheel travel and contact, bogie swing, strain relief and service removal. |

Use the [P03 interface and export map](../../docs/P03_TRACEABILITY.md#interfaces), [bogie research](../../docs/BOGIE_CHASSIS_RESEARCH.md), and the [wheelset design record](../../development/wheelset/README.md#track-interface) for the task in hand.

## Commands and outputs

Run from the repository root. Use the project CPython 3.12.3 environment for the regression wrapper. In a linked checkout, use the same interpreter by absolute path if needed. Native commands use [pinned FreeCAD 1.1.4, OCCT 7.8.1 and Python 3.13.16](../../docs/FREECAD_RUNTIME.md).

```bash
mkdir -p reports
bash scripts/freecad_runtime.sh development/bogie/build_bogie.py --verify
bash scripts/freecad_runtime.sh development/wheelset/build_wheelset.py \
  reports/Wheelset_R01_rebuilt.FCStd --back-to-back 14.50 --seat-diameter 12.0
.venv/bin/python scripts/run_regression.py reports/local-p03
```

Use fresh report and output paths. Use the bogie builder for P03 witness comparison, and the wheelset builder entry point for a revised study or representative parameter edit. To check a P03-format model against the original expectations, pass its FCStd and a fresh report path to [verify_cad.py](../../scripts/verify_cad.py) through the native wrapper. For intentional changes, check the changed interfaces against the revised dimensions. Run the [clean-checkout regression](../../docs/REGRESSION.md) and preserve the [offline R01 review route](../../.github/workflows/trusted-r01.yml). Refresh affected assembly views through the [existing renderer](../../development/bogie/README.md) when the published R01 geometry changes.

For a new candidate, export the affected final parts from FreeCAD to revision-labelled files, then use those files in the actual slicer project. The [preserved STLs and Bambu Studio projects](../../sources/P03/START_HERE.md#print) establish P03’s carrier and bevel plate inventories and orientations. The reused P02 sliders are loose STLs. Check the affected plate and layers, especially bevel tips/gaps, D-bores, fastener recesses or spring guides. Use the existing [manufacturing evidence](../../docs/P03_TRACEABILITY.md#manufacturing-evidence) for comparison.

## Handoff

Keep the short current handoff in [Bogie development order](../../development/bogie/README.md#development-order). Keep measurements and physical status in the [trial records](../../docs/TRIAL_RECORDS.md).
