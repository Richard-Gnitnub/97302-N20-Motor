# Modular bogie assembly R01

[Open the complete bogie in FreeCAD](Bogie_Assembly_R01.FCStd). The R01 review assembly uses five top-level bogie modules. Each has a defined interface so a single module can be developed against the existing ones. The native geometry is derived from the [P03 installed assembly](../../sources/P03/97302_N20_Bogie_A_P03.FCStd). The module boundaries follow the [PenBits technical description](https://www.penbits.co.uk/Content/TechDesc.html).

| Subassembly | Scope | Interface to the rest of the bogie |
| --- | --- | --- |
| Bogie subframe | Open carrier and removable keeper | Locates bearings or sliders, motor bracket fixing points and the bolster seat. Carries wheelset reactions to the bolster. |
| Bogie bolster | Yoke seat, crowns, sleeve and pivot retainer | Connects the subframe to the body. Track steering motion, load transfer and lift retention at this interface. |
| Complete wheelsets | Driven, sprung centre and free outer wheelsets with bearings, spacers and sliders | Present the bearing and slider geometry to the subframe and the driven axle seat to the drive unit. Keep wheel back-to-back, hub face spacing and journal dimensions measurable here. |
| Drive unit | Upright N20, bracket, motor pinion and driven bevel | Locates on the subframe and couples to the wheelset through the driven axle. Check bevel mesh, axial float and running clearance at that boundary. |
| Pickups | Plug and route witnesses, with wheel-contact hardware to develop | Provide separate paths from left and right steel tyres to the body harness. Check wheel motion, bogie swing and service removal with the leads fitted. |

## Development order

For the insulated free-outer wheelset, use the [R02 Manchester-profile study](../wheelset/MMRS_MANCHESTER_PROFILE_STUDY.md). Confirm the contour master and then prepare separate tyre-to-centre and centre-to-axle fit specimens using the measured tyre bore, axle stock and intended print process. Qualify the free outer wheelset before developing centre and driven variants against their slider and bevel interfaces.

For the existing P03 chassis, use the [first-run notes](../../sources/P03/START_HERE.md) and record the bench trial in the [trial sheets](../../docs/TRIAL_RECORDS.md). Both physical trials remain open. Loaded fit still needs body attachments and service wiring. Use the [project profile](../../.agents/skills/PROJECT_PROFILE.md) to select the editable model and check. Update this section with the resulting revision and files, checks completed, open issues and next action.

R01 contains native solids copied from the delivered model for review. Use the source assembly for the original editable P03 features. Toggle **Installed body references** and **Pickups and wiring (routing witnesses)** in the model tree to see the nominal installed routes. Verify the supplied model or build a fresh copy under `reports/` with the native FreeCAD runtime.

```bash
bash scripts/freecad_runtime.sh development/bogie/build_bogie.py --verify
mkdir -p reports
bash scripts/freecad_runtime.sh development/bogie/build_bogie.py reports/Bogie_Assembly_R01_rebuilt.FCStd
```

Refresh the README thumbnails and linked views from the shipped assembly with the same runtime. Each PNG records its source model SHA-256 and module ID.

```bash
bash scripts/freecad_runtime.sh development/bogie/render_thumbnails.py
```
