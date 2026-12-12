# Bogie chassis design research

PenBits Model Railways describes a sprung diesel bogie for converting proprietary OO models to EM or P4. The kit separates the axle bearing carriers, inner bogie subframe and bolster. This is a design reference for future Class 97302 chassis work. The P03 fit requirements and trial status are in the engineering traceability record. [PenBits technical description](https://www.penbits.co.uk/Content/TechDesc.html#Principal) · [P03 traceability](P03_TRACEABILITY.md)

## Bearing guidance and primary springing

PenBits locates turned brass bearings in etched carriers that slide in upward-facing subframe slots. Steel wire beams retain the carriers and transfer load to the axles. On the six-wheel bogie, four independent beams distribute the load between the axles. [Axle bearings](https://www.penbits.co.uk/Content/TechDesc.html#Axle) · [Bogie subframe](https://www.penbits.co.uk/Content/TechDesc.html#BogieS)

For 97302, use `OpenCarrier`, `AxleKeeper` and the sprung centre sliders to trace which surfaces guide, retain and load each wheelset. A bench comparison could measure centre slider return and check wheel contact on twisted track under representative chassis load with the keeper tightened. [P03 first-run notes](../sources/P03/START_HERE.md#fit-for-the-first-run)

## Bolster and body load path

The PenBits bolster arches over the drive and steers at the top pivot. Pitch, roll and vertical movement occur between the bolster and subframe through the secondary springs and guides. [Bogie bolster](https://www.penbits.co.uk/Content/TechDesc.html#BogieB)

For 97302, trace body load, steering and lift retention through `YokeSeatA`, the crowns, pivot sleeve and M3 retainer. Once the short-plate attachments are available, check loaded ride height and bogie swing with the pickup service loop fitted. [P03 body interface](P03_TRACEABILITY.md#interfaces) · [Physical trial status](P03_TRACEABILITY.md#physical-evidence)

## Drive constraint

PenBits locates its retained drive on the axles. Some six-wheel Bachmann drives are articulated so the axles can move relative to one another. [Drive unit](https://www.penbits.co.uk/Content/TechDesc.html#Drive)

P03 mounts the upright N20 to the carrier and limits the driven axle to 0.06 mm total lateral float. If a future revision adds driven-axle suspension travel, assess bevel mesh and gear-to-bearing clearance across that travel and the allowed lateral float. [P03 drive geometry and fit](../sources/P03/START_HERE.md#fit-for-the-first-run)
