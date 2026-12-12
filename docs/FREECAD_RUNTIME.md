# P03 toolchain

The delivered assembly's `Document.xml` records `ProgramVersion="1.1R45039 (Git)"`. Flathub's build manifest maps revision count 45039 to FreeCAD 1.1.4 at commit `4fd3bf320d9566a27e60069fc8387448aaa3a094`. The pinned runtime reports that commit, OCCT 7.8.1 and CPython 3.13.16. [FreeCAD packaging manifest](https://github.com/flathub/org.freecad.FreeCAD/blob/6901a987da00b1687a752e8edcc4cedc9db549f1/org.freecad.FreeCAD.yaml)

| Component | Pin |
| --- | --- |
| `org.freecad.FreeCAD` x86-64 stable | `b7e0947f142c4e263d2cf950a7decb5a96f7243b0bf5adc9fda60d8e8d1eb811` |
| `org.kde.Platform` x86-64 6.11 | `2c059c881e5059ea801dc963cc970b83d775de03b98e9f570b31790e1f92ab5d` |
| Project Python | CPython 3.12.3 in `.venv` locally and GitHub Actions |
| Supplied slicer evidence | Bambu Studio `02.09.02.62`, identified in both 3MFs and both slice reports |

The source Python imports standard-library modules, the supplied bevel gear module and the native FreeCAD modules `FreeCAD` and `Part`. The regression's outer Python process uses the standard library. No PyPI dependencies were documented for P03.

The [CI runtime installer](../scripts/install_ci_runtime.sh) provisions the two exact system Flatpak commits on Ubuntu. The local wrapper expects those commits already installed. It loads the pinned native libraries with the platform's Python. Check the versions from the project root.

```bash
bash scripts/freecad_runtime.sh -c 'import FreeCAD, Part, sys; print(FreeCAD.Version()); print(Part.OCC_VERSION); print(sys.version)'
```

The manufacturing regression reads the supplied 3MF build items and STL exports and verifies the identity of the archived slice evidence. Fresh slicing and physical print quality remain separate checks.
