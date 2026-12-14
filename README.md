# Class 97302 N20 motor bogie

P03 is the candidate baseline for the OO Bogie A upright N20 drive. Owner approval and physical qualification are pending.

For modelling, start with the [project profile](.agents/skills/PROJECT_PROFILE.md) and the [current development order](development/bogie/README.md#development-order).

| Review item | File |
| --- | --- |
| Native assembly | [Open in FreeCAD](sources/P03/97302_N20_Bogie_A_P03.FCStd). Show **04 · 97302 body, split-plate and flex routing witness** in the model tree to see the installed fit. The delivery contains one FCStd, with the bogie in the **Carrier**, **Drive** and **Wheels** groups. |
| Edit the coupled bevel gears | Run [Open_P03.FCMacro](sources/P03/Open_P03.FCMacro) from the checked-out source folder to load the supplied Python gear proxy before opening the model. |
| Installed views | [Side elevation and driven-axle section](sources/P03/P03_Installed_Layout.png) |
| Print exports | [Carrier plate](sources/P03/Bambu_Studio/97302_N20_P03_Carrier_X1C_PLA.3mf), [bevel gear plate](sources/P03/Bambu_Studio/97302_N20_P03_Bevel_Gears_X1C_02_PLA.3mf), [STLs](sources/P03/STL/) |
| Fit-trial instructions | [P03 print and first-run notes](sources/P03/START_HERE.md) |
| Physical trial records | [P03 chassis and R01 wheelset trial sheets](docs/TRIAL_RECORDS.md) |
| Baseline identity | [Archive and file manifest](sources/P03-manifest.json) |
| Engineering evidence | [Interface traceability and physical trial status](docs/P03_TRACEABILITY.md) |
| Chassis design research | [PenBits sprung diesel bogies](docs/BOGIE_CHASSIS_RESEARCH.md) |
| Class 37 wheel manufacture | [A4 wheelset drawing](development/wheelset/97302-W01_R02_Manchester_Wheelset.pdf) · [Manchester-profile study](development/wheelset/MMRS_MANCHESTER_PROFILE_STUDY.md) · [MMRS references](references/README.md) |

## Bogie subassemblies

[Open the complete R01 assembly in FreeCAD](development/bogie/Bogie_Assembly_R01.FCStd) or see the [module interfaces](development/bogie/README.md). Select a thumbnail to open the larger CAD view. Digital status refers to the R01 assembly derived from P03.

| Preview | Subassembly | Revision | Digital status | Physical status |
| --- | --- | --- | --- | --- |
| [![CAD view of the ladder subframe and keeper](development/bogie/thumbnails/subframe.png)](development/bogie/views/subframe.png) | Bogie subframe | R01 | Native readback passed | `NOT RUN` print and keeper fit trial |
| [![CAD view of the bogie bolster and pivot hardware](development/bogie/thumbnails/bolster.png)](development/bogie/views/bolster.png) | Bogie bolster | R01 | Native readback passed | `BLOCKED` loaded fit awaits body attachments |
| [![CAD view of the driven, sprung and free wheelsets](development/bogie/thumbnails/wheelsets.png)](development/bogie/views/wheelsets.png) | Complete wheelsets | R01 | Three P03 wheelsets reopened. The [insulated wheelset](development/wheelset/README.md) is a separate study. | `NOT RUN` wheelset fit, retention and running trials |
| [![CAD view of the upright N20 drive and bevel gears](development/bogie/thumbnails/drive.png)](development/bogie/views/drive.png) | Drive unit | R01 | Motor, mount and bevels reopened | `NOT RUN` assembled drive trial |
| [![CAD view of pickup routing in the installed bogie](development/bogie/thumbnails/pickups.png)](development/bogie/views/pickups.png) | Pickups | R01 | Connector and route witnesses reopened | `BLOCKED` wheel wipers and service wiring open |

## Run the regression

Use PyCharm with the project's `.venv/bin/python` interpreter (CPython 3.12.3). The regression uses the pinned native FreeCAD runtime for CAD imports. [Runtime setup](docs/FREECAD_RUNTIME.md)

From the project root on a clean checkout, use a new report directory for each run.

```bash
.venv/bin/python scripts/run_regression.py reports/local-p03
```

Add `--archive /path/to/97302_N20_Bogie_A_P03_Installed_Prototype.zip` to compare the original ZIP and its members with the manifest.

The checks verify P03 source integrity, native CAD and print inventory. The R01 check measures the saved assemblies against the [R01 contract](baselines/R01/contract.json) and verifies failure for a missing module and a displaced wheelset. The physical trial status is recorded in the traceability notes.

The `n20-bogie-regression` job runs on pull requests to `main` and pushes to `main`. The run page retains reports keyed to the tested commit. [GitHub Actions runs](https://github.com/Richard-Gnitnub/97302-N20-Motor/actions/workflows/regression.yml)

See [Regression and evidence](docs/REGRESSION.md) for current coverage, the trusted review workflow, and what needs independent review.
