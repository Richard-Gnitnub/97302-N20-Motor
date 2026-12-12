# 97302 OO · N20 Bogie A P03 · Installed orientation

The N20 stands upright at the inboard axle with the output shaft down. A pair of 15T and 18T printed bevel gears turns the drive through 90°. Both gears sit between the wheels and the driven axle uses the original 22.40 mm overall length. The open ladder carrier, removable keeper and separate A yoke seat follow P02.

P03 uses the short cab and tank plates as the body-fit reference. The one-piece R05 running board fouls the upright motor. The split plates and body-mounted yoke still need their structural attachments and a physical service trial. The relocated plug and lead shapes in the model define checked routes. They still need clips, strain relief and a physical service loop. Use direct wiring for the first test.

[View the side elevation and driven-axle section](P03_Installed_Layout.png)

## Print

| Bambu Studio project | X1C settings | Estimated time and material |
| --- | --- | --- |
| Carrier, keeper, upright bracket and A yoke seat | Bambu PLA Basic, 0.4 mm nozzle, 0.12 mm layers, Arachne, supports off | 1 h 1 min, 7.11 g |
| Matched bevel pinion and axle gear | Bambu PLA Basic, 0.2 mm nozzle, 0.08 mm layers, Arachne, supports off | 29 min, 0.50 g |

Open each 3MF as a project. The 0.4 mm gear trial shortened tips on both gears. The 0.2 mm toolpaths retained all the sampled tips and gaps on both gear faces. Keep the gear and support faces in their supplied orientations. Check the thin toe ends, D bores, spring guides and screw recesses after the prints cool.

Open the FreeCAD file with `Open_P03.FCMacro` to load the matched parameter group. Both gears derive from that group. The body is a hidden witness group. Toggle it on for the assembled fit. Any change to the tooth count, module, backs or bore locations needs a new mesh and print check.

## Fit for the first run

1. Clean the split bearing pockets and fastener seats. Fit the A yoke seat from below before the wheelsets if the fixture needs it. It uses the retained R05 crowns, sleeve and M3 retainer. Use two M2 × 10 mm screws with measured heads no larger than Ø3.0 × 1.2 mm.
2. Place two M2 nuts, 4 mm across flats, in the carrier pockets from below. Secure the motor bracket from above with two M2 × 12 mm screws. Put the N20 on the flange with the shaft down. Insert its screws from below before fitting the motor pinion. Use the actual motor’s gearbox thread. Check the flange is flat and the pinion does not rub the drive housing.
3. Use a Ø2 × 22.40 mm steel driven axle. The 18T bevel sits on its positive-Y side, between the bearing and the middle of the carrier. For a D flat, copy the native axle model. The flat is 0.75 mm from the shaft axis and runs from Y+1.50 to +4.00 mm. Keep the bearing and wheel journals round. Deburr and test the printed bores first. Make sure neither gear can creep along its shaft.
4. Set the neutral gear locations before checking the mesh. The axle gear’s rear face is nominally Y+3.85 mm from the middle of the carrier, leaving 0.30 mm to the inner face of the adjacent MR52. The motor pinion hub ends about 5.65 mm below the motor flange. The matched bevels are module 0.50, 20° pressure angle, 1.75 mm face width with shortened addenda. The ratio is 1.20:1. Shim the driven axle to no more than 0.06 mm total lateral float, with free rotation after tightening the keeper. The opposite outer axle and centre sliders use the P02 travel.
5. Fit the six Ø2 × Ø5 × 2 mm bearings, the original spacers and the two sprung centre sliders. Use four M2 × 8 mm keeper screws, tightened evenly. Hand-check the mesh through several turns both ways before applying power. If it tightens at one point, inspect the D fits, seat faces, centring and tooth finish before adjusting gear depth.
6. Run with a current-limited low-voltage supply. Compare the bare motor and the assembled bogie at the same voltage. Repeat in each direction. Before putting both bogies under a body, verify the short-plate attachments, pickups, loaded fit, complete removal route and the minimum curve with the reduced driven-axle float.

| First prototype checks | Physical result |
| --- | --- |
| Wheelsets rotate and centre axle returns after the keeper is tight | |
| Both bevel gears retain all tips and stay on their flats | |
| Driven-axle float and neutral gear mounting positions | |
| Hand rotation in both directions, no tight spots | |
| Motor-alone and assembled current at the same voltage | |
| Light-load crawl, wear, noise and axial gear movement | |
| Bogie swing and wiring clearance with the body fitted | |

In the digital records, the checked sweep poses establish nominal space for Bogie A. The changed driven-axle sideplay still needs track qualification. P03 drives one axle. Bogie B and an installed two-motor running trial are separate stages.
