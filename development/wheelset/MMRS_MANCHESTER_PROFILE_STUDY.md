# Class 37 Manchester-profile wheel study

[Open the R02 wheelset in FreeCAD](Wheelset_R02_Manchester_Study.FCStd). Each wheel has a turned steel tyre and a plain printed insulating disc on a Ø2 mm brass axle. The steam-driver tutorial supplies the running profile and turning method. The Class 37 centre needs a hub and a concentric tyre register. The study omits the steam wheel’s spokes, balance weights and crankpin.

[Download drawing 97302-W01 (A4 PDF)](97302-W01_R02_Manchester_Wheelset.pdf). The drawing shows the assembled wheelset in section, the right wheel from outboard and an enlarged tyre section with the Figure 3A datum and nominal centre fits. It records the source model hash and the current study status.

## Change wheel diameter

In FreeCAD, select **Manchester tyre design → Wheel dimensions**. Edit **Tread Diameter** in the **Data** tab and recompute. The model starts at Ø14.333 mm at the Figure 3A tread datum. A fully constrained sketch drives a native 360° revolution about the axle axis. Both tyres link to that solid. The radial move preserves the Manchester contour, the Ø12 mm seat, the shoulder and the Ø11.4 mm pilot. Check wall thickness and bogie clearance for any new diameter.

## Controlling profile

Use the Manchester Wheel Profile in Figure 3A of *Making your own wheels*. The values below are fixed for this project. Convert inches at exactly 25.4 mm per inch. Check the native section against the published callouts. The drawing link and checksum are in the [references](../../references/README.md). [MMRS article](https://www.mmrs.co.uk/technical-articles/making-wheels/) · [Figure 3A](https://mmrs.co.uk/wp-content/uploads/2015/01/Wheel-Fig3A.pdf)

| Figure 3A feature | Published value | Metric equivalent |
| --- | ---: | ---: |
| Overall tyre width | 0.080 in | 2.032 mm |
| Outboard edge chamfer | 0.004 in × 45° | 0.1016 mm × 45° |
| Tread taper | 1:20 | 0.05 mm radial change per mm axial |
| Flange working face from radial | 20° | 20° |
| Tread-to-flange root radius | 0.010 in | 0.254 mm |
| Flange station marked from back face | 0.018 in | 0.4572 mm |
| Crest above drawn tread datum | 0.022 in | 0.5588 mm |

The study places the 0.018 in station at the root-to-working-face junction marked in Figure 3A. It takes the radial datum from the extension of the tapered tread at that station. The carried-over Ø14.333 mm diameter is defined at that datum. Set wheelset check gauge independently.

Figure 3A shows the rounded crown without radii or a crest-land dimension. The article describes rounding the crest of the master by hand. The PDF outline is faceted and tracing it to scale gives about 0.587 mm at the 0.5588 mm height callout. The study follows the written height and uses the outline to reconstruct two tangent crown arcs of about 0.254 mm and 0.127 mm with a short tangent land. These are study dimensions derived from the artwork. Confirm the draft crown and datum interpretation against a Manchester-profile form tool, master section or more complete MMRS drawing before releasing the contour to cut. If a cutter cannot reach the specified contour, change the tool or process. [Figure 3A](https://mmrs.co.uk/wp-content/uploads/2015/01/Wheel-Fig3A.pdf) · [Form-tool article](https://www.mmrs.co.uk/technical-articles/making-wheels/)

The Ø12 mm tyre seat and the 14.50 mm wheel back-to-back are nominal packaging inputs. The narrower tyre puts the provisional seat shoulder 1.582 mm from the back face. Fit allowances remain subject to coupons. Manchester originated on the society’s finescale track. At 2.032 mm the tyre is narrower than the Double O Gauge Association’s 2.285 mm Finer Scale minimum. Establish back-to-back, check gauge and wheel support at the crossing using the intended 16.5 mm track. A failed turnout trial triggers an interface review. Figure 3A remains the tyre profile. [MMRS history](https://www.mmrs.co.uk/technical-articles/making-wheels/) · [DOGA Finer Scale drawing](https://doubleogauge.com/wp-content/uploads/2021/12/FWHEELSTD1.PDF.pdf#page=1)

## How a lathe operator would make it

MMRS turns a master contour, uses it to make a reusable inverse form tool, then uses that tool to cut repeated blanks on supported bar stock. The final tool’s side prongs define the tyre width. The wide cutting edge loads the stock more than an ordinary turning tool. MMRS separates the blanks and registers them concentrically for facing in a recessed ring chuck, collet or mandrel. Whitnall’s plain disc-wheel notes show how to keep the seat concentric, align the wheels while pressing and set back-to-back with a separate gauge. [MMRS Figures 3E–5 and method](https://www.mmrs.co.uk/technical-articles/making-wheels/) · [MMRS disc-wheel and ring-chuck notes](https://www.mmrs.co.uk/wp-content/uploads/2023/02/Modelling-notes-part-1.pdf#page=32)

For the Class 37 steel ring, the proposed sequence is:

1. Prove the finished contour on a trial piece using a verified inverse form tool. Check the complete silhouette against the confirmed master. Measure width, taper, face angle, fillet and crest independently.
2. Face and rough-turn a supported blank with surplus stock for gripping and separation. Establish the bore and tyre axis from the same setup, with axial registration from the back face. Use the same axis for the seat and the finished profile.
3. Form the outside while the stock can still support the cut. Finish the bore and centre shoulder to their fit allowances. Part off with allowance for the second face and retain the thin ring during finishing.
4. Finish to width using a shouldered arbor or turned-in-place split ring that locates the tyre without distorting it. Check the released ring for seat size, contour, bore-to-tread runout and back-face runout. Inspect a first steel ring before repeating the machining settings for its mate.
5. Press in the plain printed disc after machining. Check retention, runout and electrical isolation again after the disc goes onto the Ø2 mm brass axle. Gauge the paired wheels against the selected turnout before making more.

The same sequence informs a later Carvera trial. The [0.005 mm Makera rotary study](MAKERA_R02_ROTARY_STUDY.md) compares an externally compensated fourth-axis path with Studio's original path against this R02 section. The finished contour and datums transfer across processes. Cutter paths and fixtures need their own verification. [R01 Carvera fixture study](CARVERA_WHEEL_MANUFACTURE.md)

## Evidence before release

| Check | Status |
| --- | --- |
| Native model reopens, both steel tyres match the section, published callouts agree within CAD readback tolerance | `PASS` |
| Diameter edit updates both tyres and preserves the profile and the bore, then restores nominal geometry | `PASS` |
| Makera Studio fourth-axis stock preview and independent sweep of the compensated outer profile | [Simulation completed](MAKERA_R02_ROTARY_STUDY.md) |
| Crest and datum confirmed against an independent Manchester master | `BLOCKED` pending master |
| Lathe or Carvera cut, press fits, runout, electrical isolation and passage through selected 16.5 mm turnout | `NOT RUN` |

Verify the checked-in model or build a fresh study. The readback tolerance checks floating-point CAD values. Set physical inspection limits when the master and manufacturing process are confirmed.

```bash
bash scripts/freecad_runtime.sh development/wheelset/build_manchester_study.py --verify
mkdir -p reports
bash scripts/freecad_runtime.sh development/wheelset/build_manchester_study.py --build reports/Wheelset_R02_Manchester_Study.FCStd
bash scripts/freecad_runtime.sh development/wheelset/draw_manchester_study.py reports/97302-W01_R02_Manchester_Wheelset.pdf
```
