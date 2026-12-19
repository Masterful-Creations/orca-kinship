# Working with parts and plates

## Screw holes and connectors

Cut suggests connector count, spacing, size and depth based on the pieces.
For printed threaded connectors, adjust pitch and fit clearance independently.

Right-click one model and choose **Add Negative Part > Screw hole...** to create
a sized clearance or pilot hole, a starter hole for tapping, an insert pocket,
a countersink, a counterbore or a hex nut pocket. Pick a size from M2 to M8, the entry
side and offsets, and a blind depth or through cut. Standard clearance and
cutting-tap dimensions fill automatically. Hardware-specific dimensions are entered
for pilots, inserts and recesses. Preview the cut before adding it. Click a screw
hole in the model or object list to open its dimensions and placement in the
sidebar, with the matching illustrated guide in that same panel. Press Enter or leave
a field to commit an edit. Use Undo to reverse it. Save as 3MF to retain its screw settings.
**Screw holes & inserts...** inside Settings guide opens this same panel with
beginner explanations of clearance and pilot holes, tapping, printed threads,
heat-set inserts, captive nuts and head recesses, with hardware references and
a test-fit workflow. Each topic includes a labeled vector diagram showing the
fastener fit. This reference can be read before assigning a plate setup.

Scaling an object also scales its screw holes. Review the warning and check
the resulting dimensions against your hardware before printing.

## Recover a failed print

In Preview, drag the upper handle of the vertical layer slider to the last
successfully printed layer, then choose **Recover above this layer...**. Review
the selected layer and cut height, choose the object, then **Create recovery plate**.
For a caliper measurement, enable the optional **Adjust completed height in mm**
control. It highlights the nearest actual sliced layer in Preview.
Kinship copies the upper portion onto a new **Print recovery** plate with the same
printer and print settings. The complete original model and plate stay available
for future reprints. Slice the recovery plate and print it separately, for joining
to the completed piece. Undo removes the recovery plate. Use the original slicing
settings and measure to the last solid surface, excluding loose strands. Recovery
currently supports printing by layer without a raft on non-belt printers. Objects
with shared instances must be made independent first.

## Experimental wave overhangs

Kinship includes native wave-overhang toolpaths adapted from
Dennis Klappe's Orca port of Janis A. Andersons' algorithm, building on Steven
McCulloch's arc work and PrusaSlicer integration. See [attribution](../THIRD_PARTY.md#native-wave-overhangs).

Enable **Print Settings > Wave overhangs > Use wave overhangs (Experimental)**,
slice, and select **Line Type** in Preview. **Wave overhang** paths are neon green
and have their own visibility control. Straight supported edges can produce straight
wavefronts. The round-post test fixture demonstrates curved fronts. Exported G-code retains this classification
when reopened in Kinship. The feature is off by default. Cooling, material and
span size need physical validation. No printer-specific wave preset is claimed.
