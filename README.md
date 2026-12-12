# Class 97302 N20 motor bogie

P03 is the candidate baseline for the OO Bogie A upright N20 drive. Owner approval and physical qualification are pending.

| Review item | File |
| --- | --- |
| Native assembly | [Open in FreeCAD](sources/P03/97302_N20_Bogie_A_P03.FCStd). Show **04 · 97302 body, split-plate and flex routing witness** in the model tree to see the installed fit. The delivery contains one FCStd, with the bogie in the **Carrier**, **Drive** and **Wheels** groups. |
| Edit the coupled bevel gears | Run [Open_P03.FCMacro](sources/P03/Open_P03.FCMacro) from the checked-out source folder to load the supplied Python gear proxy before opening the model. |
| Installed views | [Side elevation and driven-axle section](sources/P03/P03_Installed_Layout.png) |
| Print exports | [Carrier plate](sources/P03/Bambu_Studio/97302_N20_P03_Carrier_X1C_PLA.3mf), [bevel gear plate](sources/P03/Bambu_Studio/97302_N20_P03_Bevel_Gears_X1C_02_PLA.3mf), [STLs](sources/P03/STL/) |
| Fit-trial instructions | [P03 print and first-run notes](sources/P03/START_HERE.md) |
| Baseline identity | [Archive and file manifest](sources/P03-manifest.json) |
| Engineering evidence | [Interface traceability and physical trial status](docs/P03_TRACEABILITY.md) |
| Chassis design research | [PenBits sprung diesel bogies](docs/BOGIE_CHASSIS_RESEARCH.md) |

## Development

- [Modular bogie assembly](development/bogie/README.md) with separate subframe, bolster, complete wheelsets, drive unit and pickups.
- [Insulated wheelset R01](development/wheelset/README.md) with a steel tyre, printed centre and brass axle.

## Run the regression

Use PyCharm with the project's `.venv/bin/python` interpreter (CPython 3.12.3). The regression uses the pinned native FreeCAD runtime for CAD imports. [Runtime setup](docs/FREECAD_RUNTIME.md)

From the project root on a clean checkout, use a new report directory for each run.

```bash
.venv/bin/python scripts/run_regression.py reports/local-p03
```

Add `--archive /path/to/97302_N20_Bogie_A_P03_Installed_Prototype.zip` to compare the original ZIP and its members with the manifest.

The checks verify source integrity, reopen the native assembly, measure selected CAD interfaces and read the actual print inventory. The omission test removes a required printable item from a temporary copy of a plate while retaining its metadata. The physical trial status is recorded in the traceability notes.

The `n20-bogie-regression` job runs on pull requests to `main` and pushes to `main`. The run page retains reports keyed to the tested commit. [GitHub Actions runs](https://github.com/Richard-Gnitnub/97302-N20-Motor/actions/workflows/regression.yml)
