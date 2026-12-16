# Community print settings by project goal

Choose **freestanding display, costume/wearable, miniature, functional part, or
prototype** in Settings guide. The first selected card is the goal's starting approach,
followed by the community examples behind it. Original presets, published creator
settings and firsthand reports are all useful evidence. An exact printer, spool
or downloadable-file match is **not required** to use these recommendations.

Each example keeps its source setup, known settings, reported outcome and links.
Adapt it using your own printer/nozzle preset and calibrated filament settings.
Unknown fields are not filled with invented defaults, and mixed outcomes remain
visible. The viewer does not automatically replace profiles or import calibration.

## Screw holes and inserts

To create a hole, right-click a single model in Prepare and choose **Add Negative
Part > Screw hole...**, above the generic primitives. Select M2, M2.5, M3, M4,
M5, M6 or M8 and one of seven connection types. Clearance and head/nut recesses
start with ISO 273 medium clearance; a tapping starter starts with the metric
coarse cutting-tap drill size. All diameters remain editable. Pilot diameters,
straight insert pockets and head/nut dimensions require values for the actual
hardware. Choosing a different size clears hardware-specific dimensions.

Choose a blind depth or a through cut, an entry side, and horizontal/vertical
offsets from that face's center. Offsets follow the face as viewed from outside.
The tool finds the first solid model surface along that axis, so a blind depth
is measured from the surface rather than the bounding-box plane. A missed surface
shows an explanation in the panel without changing the project. Pick surface can
also place the entry directly on the model, following its surface normal. The
preview remains a draft until Add hole is clicked. The result is one closed
negative mesh with a single Undo step, attached to the selected object; its
instances share the hole just as they share other parts. Move/Rotate can adjust
it afterwards. Click the hole or its viewport marker, or select it in the object
list, to reopen editable properties with the matching guide below. Dimension edits
commit on Enter or when leaving a field, and each committed edit supports Undo.
Drag directly from the hole or its on-model marker to move the existing cutout.
The marker follows the drag, and the entry coordinates refresh when released.
Dragging uses the normal move threshold and supports Undo/Redo.
Changing depth preserves the entry point. Save as 3MF to retain both the cutout
and its screw settings; these settings survive reopening and duplication.
Holes made by the earlier screw-hole tool open directly for editing: the original
name supplies the screw size/type, and the original mesh supplies its dimensions.
Recognition preserves the mesh, placement and part identity. The through/blind
setting is inferred from the cutter's reach through the model; check it before
editing. The first committed edit stores the recovered settings in the same part.
A reshaped, unevenly scaled or unrecognized cutout retains its geometry and offers
an explicit replacement workflow.
The tool makes smooth holes and recesses; tapping and insert installation happen
after printing, and modeled helical threads require threaded CAD geometry.

Countersinks use the entered included angle to derive their depth. Counterbores
and hex nut pockets use the entered recess depth. Recesses must be shallower than
the total blind depth. Check local material thickness in Preview: a requested
depth can break through a thin wall, and a deep recess can remove the clamping
shoulder. Straight insert pockets must match an insert that accepts that geometry.

The preset dimensions are checked against [Albany County Fasteners' ISO 273
chart](https://www.albanycountyfasteners.com/media/6b/b8/g0/1764944339/clearance-hole-chart.pdf)
and [Accu's coarse cutting-tap chart](https://www.accu.co.uk/p/449-tapping-drill-size-chart-clearance-holes).
The standalone `tools/test_native_screw_hole.py --cmake <cmake.exe>` checks all
49 size/type combinations for manifold edges, outward winding and analytic
volumes, all six face transforms, invalid dimensions, versioned parameter
round-trips and the fixed entry anchor. These are geometry
checks, not physical fit tests.

Open **Settings guide > Screw holes & inserts...** for the same sidebar panel
used to add and edit holes. Its beginner reference is available for every project
goal, including before a populated
plate has a saved printer setup. Project recommendations still require that setup.

Start with what the screw needs to do, then choose a topic:

| Topic | What it explains |
| --- | --- |
| Clearance hole | Let the screw slide through to a nut, insert or another threaded part |
| Pilot hole | Let a suitable screw form or cut its own threads in plastic |
| Hole for tapping | Leave material for threads cut with a tap after printing |
| Printed threads | Model and print the actual thread geometry |
| Heat-set insert | Size a pocket for the specific insert, with room for installation and the screw tip |
| Captive nut | Hold a nut in an accessible pocket with a clearance path for the screw |
| Head recess | Distinguish a conical countersink from a flat-bottomed counterbore |
| Print and test | Check diameter, depth, walls, orientation, compensation and the assembled fit |

The opening topic includes an enclosure example: the lid has clearance holes,
while the base holds inserts. The reference explains nominal screw size, pitch,
diameter versus radius, blind versus through holes, and screw bottoming out.
It directs users to hardware-specific dimensions and a small fit sample instead
of treating an undersized-hole chart, three walls or twice-diameter engagement as
a universal recipe. Reading the guide does not apply print settings; use Add hole
in the same panel to create geometry. Its English text ships offline in the existing catalog resource;
each topic has clickable external references.

Each topic includes a labeled, scalable vector diagram and a plain-language
caption. Teal indicates printed plastic, gray indicates screws or nuts, and gold
indicates a metal insert. Labels, outlines and arrows also identify each part.
The pilot and tapped topics show before/after steps; the insert topic shows
installation and the final screw fit. Captive nuts include top and side views,
head recesses compare countersink and counterbore, and the fit-check drawing
shows diameter, blind-hole depth, surrounding material and screw-tip space.
These are schematics, not dimensioned manufacturing drawings.

Select the **Topic** dropdown to switch both the drawing and explanation. The
full explanation expands below the diagram, within the same scrolling sidebar.
Drawing primitives and captions ship in the same offline catalog as the text.
They are generated with `python tools/build_hardware_diagrams.py`; optional
`--preview-dir work/screw-guide-diagrams` writes review images using Pillow.

The clearance and tapping topics include these common metric references:

| Screw | ISO 273 medium clearance diameter | Coarse pitch | Cutting-tap drill diameter |
| --- | --- | --- | --- |
| M2 | 2.4 mm | 0.4 mm | 1.60 mm |
| M2.5 | 2.9 mm | 0.45 mm | 2.05 mm |
| M3 | 3.4 mm | 0.5 mm | 2.50 mm |
| M4 | 4.5 mm | 0.7 mm | 3.30 mm |

Clearance values come from the [ISO 273 standard
preview](https://cdn.standards.iteh.ai/samples/4183/1a8db2e6de054d2e9bed7d40be64d6e1/ISO-273-1979.pdf);
tap-drill values come from [Allied Machine's metric
chart](https://www.alliedmachine.com/getmedia/344b089b-9a91-47c6-9807-5a711c6b3fad/tdc-iso-metric.pdf).
These are mechanical reference dimensions, not universal FDM model dimensions.
Measure and test the printed result; prepare the hole to the tap manufacturer's
requirements before tapping. Pilot holes and insert pockets use the specific
hardware maker's recommendations.

The organization follows [Autodesk Fusion's distinction between hole fit and head
recess](https://help.autodesk.com/view/fusion360/ENU/?contextId=MODEL-HOLE-CMD).
Hardware-specific sizing follows [Bossard's screw-and-material pilot-hole
workflow](https://www.bossard.com/us-en/knowledge-hub/resources/online-calculators-and-converters/pilot-hole-design-for-ecosyn-plast-calculator/)
and [SPIROL's guidance for inserts in printed
assemblies](https://www.spirol.com/resources/white-papers/how-to-select-a-threaded-insert-for-your-3d-printed-assembly/).
[UW-Madison's lab guide](https://medesignlab.me.wisc.edu/3d-printing/heat-set-inserts/)
provides beginner context for supporting plastic, tool access and installation.
These sources were reviewed December 13, 2026; they are technical references,
not Kinship physical-print validation or additions to the source-profile counts.

## Community profile coverage

The catalog combines **five goal guides and sixteen source examples**. Sources
were reviewed November 26, 2026. Full reproduction status and original-file hashes
are background provenance, not a gate to reading useful community guidance.

## Freestanding display

For a large freestanding display, retain the deliberate wall/roof-support strategy already chosen for the project. The reindeer example uses four walls and 5% lightning; those are the owner's design choices, not a new community-tested universal recipe.

**Why:** The shell and connections carry the intended structure while lightning supplies backing beneath closing roofs. A low sparse-infill percentage does not describe solid backing near slopes or strength at an ankle/socket.

**Choose based on the project:** Use the shell-first approach for a light display. Review local reinforcement at feet and joints if it will be handled. For tabletop scenery, compare the actual Trinity example: three walls, 10% grid, 0.08 mm layers with a 0.2 mm nozzle. The Ellis decorative ABS example is a separate older workflow.

**Adaptation:** Keep your matching printer/nozzle and material calibration. Compare roof coverage and joint paths in preview; source scenery settings are context, not a required match to a large statue.

Sources: [Prusa Research: Infill patterns](https://help.prusa3d.com/article/infill-patterns_177130), [Prusa Research: Modifiers](https://help.prusa3d.com/article/modifiers_1767), [Trinity Labs 3D: Trinity v1.1 author test statement and hardware](https://github.com/TrinityLabs3D/Trinity-system/blob/4ef4c6225797dbb5caf72daead3f304e731a5d14/README.md), [Andrew Ellis: Original profiles, personal V2 use and legacy SuperSlicer requirement](https://github.com/AndrewEllis93/Ellis-SuperSlicer-Profiles/blob/e6842a9dd333f91aa8fe8dcf94b48f0fabcac4aa/README.md).

## Costume or wearable

For broad PLA armor and helmet shells, the creator-published starting range is 0.20 mm layers, at least three walls, 10-15% gyroid and 60-80 mm/s print speed with a 0.4 mm nozzle. Compare the actual H2D faceshell example, which used three walls and 5% gyroid, and the X1C helmet that used two walls and adaptive cubic.

**Why:** These are real printed shell examples, not settings we invented. The H2D owner kept the shell but reported crown defects; the X1C owner accepted internal dome droop under padding. That outcome matters when the goal includes sanding or hidden interiors.

**Choose based on the project:** Use the broad-shell range for a light wearable, then compare the source cases for surface finish and internal support cleanup. At glue joints the creator suggests 5-6 walls over the last 20 mm on either side; 20% local infill at screws, magnets or mounts. The H2D zero-gap support example used dedicated Bambu Support for PLA interface, not same-PLA contact.

**Adaptation:** Adapt wall strategy and external finish speeds to your machine and geometry. Keep current filament calibration. Check how supports can be removed through openings and how straps/joints are attached; no exact profile file is required to use the source evidence.

Sources: [T Carter Designs: 7 Cosplay 3D Printer Settings That Stop Weak, Ugly Props](https://www.tcarterdesigns.com/post/7-cosplay-3d-printer-settings-that-stop-weak-ugly-props), [tgirandy: Physically printed H2D faceshell; mixed finish result](https://forum.bambulab.com/t/how-to-prevent-this-hump-and-stair-stepping-on-crown-of-a-helmet/258767), [u/OrangeSockNinjaYT: X1C helmet print and author follow-up settings](https://www.reddit.com/r/BambuLab/comments/16syzhh/im_continually_surprised_by_how_much_i_can_fit_in/), [Prusa Research: Modifiers](https://help.prusa3d.com/article/modifiers_1767).

## Miniature detail

For fine-nozzle miniature work, compare source-tested approaches: Trinity's 0.2 mm-nozzle character profile uses five walls, 15% gyroid and 12 mm/s outer walls. FDG's published v20 alternative uses four walls, 15% cubic, 0.08 mm layers and 35 mm/s outer walls. Loot publishes a different three-wall, 5% gyroid strategy.

**Why:** Detail, tiny-feature cooling and removal damage compete with time. Different calibrated printers and sculpts can justify different values; the catalog preserves each source's combination and outcome rather than averaging them into a made-up best profile.

**Choose based on the project:** With a 0.4 mm nozzle, the creator-published reference uses 0.12 mm layers, 40-45 mm/s outer walls and 10-15% gyroid; it does not supply wall count or exact support gaps. With a fine nozzle, choose the character, vehicle or scenery example resembling the geometry. Thinner layers alone cannot create detail wider extrusion cannot resolve.

**Adaptation:** Start from your installed nozzle's printer preset and your calibrated material. Compare thin features, shortest layer times and contact points. Leave unreported source fields at your own known settings, clearly treated as your adaptation.

Sources: [DnD Miniatures STL print team: FDM settings used for their miniature catalog](https://www.dndminiaturestl.com/guides/fdm-settings-dnd-miniatures/), [Trinity Labs 3D: Trinity v1.1 author test statement and hardware](https://github.com/TrinityLabs3D/Trinity-system/blob/4ef4c6225797dbb5caf72daead3f304e731a5d14/README.md), [Fat Dragon Games: Creator profile page and public v20 screenshots](https://www.fatdragongames.com/fdgfiles/bambu-studio-slicer-profiles-a1-mini-3d-printer/), [Loot Studios: Published miniature workflow and setup context](https://app.lootstudios.com/knowledge-hub/loot-studios-fdm-settings-in-other-slicers/).

## Functional part

Separate a loaded shell/joint from an organizer or a tiny fitted part. The Ellis PIF example uses four walls and 40% grid with 0.20 mm layers in its ABS/Voron workflow. The Kobra S1 Gridfinity benchmark instead reports three walls, 15% grid and 0.20 mm layers. The MK4S fitted-stem author uses four perimeters with a 0.4 mm nozzle.

**Why:** The tested job determines what the example demonstrates: printed printer parts, light organizers and accurate small stems are different use cases. A successful print is not a general load rating. Local material at fasteners can matter more than filling a whole enclosure.

**Choose based on the project:** Choose a source resembling the part's load path, material and fit requirement. Read the Kobra bundle mismatch: its downloaded two-wall/20%-crosshatch defaults are not the reported three-wall/15%-grid benchmark.

**Adaptation:** Keep your own material, temperature, flow and motion calibration. Use the source wall/infill/support strategy as a starting point and inspect the actual loaded connections and mating surfaces. Legacy source software versions are context, not a gate to reading the recommendation.

Sources: [Andrew Ellis: Original profiles, personal V2 use and legacy SuperSlicer requirement](https://github.com/AndrewEllis93/Ellis-SuperSlicer-Profiles/blob/e6842a9dd333f91aa8fe8dcf94b48f0fabcac4aa/README.md), [u/isopropoflexx: Kobra S1 matched comparison, hardware and public bundle](https://www.reddit.com/r/anycubic/comments/1jj80tm/optimized_kobra_s1_profile/), [wolfwood: Printed fitted stems and explicit MK4S/nozzle/material workflow](https://github.com/wolfwood/navcaps/blob/915738e5142f06c159c3ed8c88f4411b0eb2630a/README.md), [Prusa Research: Modifiers](https://help.prusa3d.com/article/modifiers_1767), [smokintbird: Functional-part material test statement](https://github.com/smokintbird/PrusaSlicerFilamentProfiles/blob/a3dde84416ac79c61a96f625538ad68303da97ee/README.md).

## Prototype

Choose fast shape checking or accurate mating-part checking. CHEP's published Extra Fast sample uses 0.28 mm layers and reports a shorter print. For tiny fitted stems, the MK4S/Prusament PLA workflow instead uses 0.20 mm layers, four perimeters and no required support. A separate P2S report used SUNLU PETG-CF and SUNLU's profile for GoPro prototypes.

**Why:** A rough draft can save iteration time, while a fit prototype needs representative stiffness and contour accuracy. A material-use report does not supply missing speed or support numbers. The source's actual job and outcome are kept beside the recommendation.

**Choose based on the project:** Use the fast-sample approach for overall shape. Use the fitted-stem workflow for small mating features. Treat the P2S report as evidence for its actual material/prototype combination, without copying another commenter's H2D calibration.

**Adaptation:** Use your printer's suitable draft or fit-check setup, retain calibrated limits, and compare only the settings the source actually reported. Unknown filament/nozzle details in the older CHEP statement remain visible, but do not block the other community examples.

Sources: [CHEP / Filament Friday: Extra Fast 0.28 profile, printed extruder-top comparison](https://thangs.com/designer/CHEP/3d-model/Filament%20Friday%20Extra%20Fast%20Cura%20Profile-56518), [wolfwood: Printed fitted stems and explicit MK4S/nozzle/material workflow](https://github.com/wolfwood/navcaps/blob/915738e5142f06c159c3ed8c88f4411b0eb2630a/README.md), [u/YellowLT: Firsthand P2S prototype parts using SUNLU profile](https://www.reddit.com/r/BambuLab/comments/1v7wihs/sunlu_petgcf/), [u/isopropoflexx: Kobra S1 matched comparison, hardware and public bundle](https://www.reddit.com/r/anycubic/comments/1jj80tm/optimized_kobra_s1_profile/).

## Read the examples together

For cosplay, functional parts and prototypes, see the [complete non-miniature
evidence table](non-miniature-profile-evidence.md), including H2D support
material, Kobra benchmark/file differences, MK4S precision fits and P2S material
use. The details below preserve original values and evidence provenance.

## Inspected original profile bundles

| Record | Reported printer | Nozzle | Material evidence | Slicer evidence | Status |
| --- | --- | --- | --- | --- | --- |
| Trinity Miniature | Elegoo Centauri Carbon | 0.2 mm | Author names Elegoo PLA Space Gray; lot unknown | OrcaSlicer / ELEGOO Slicer; tested app version unknown | Author reports physical testing; no independent replication verified |
| Trinity Vehicle | Same reported setup | 0.2 mm | Same reported reference filament; separate paired filament profile | Same; file metadata version 1.3.2.9 is not proof of app version | Same evidence level |
| Trinity Scenery | Same reported setup | 0.2 mm | Same reported reference filament; separate paired filament profile | Same | Same evidence level; tabletop terrain, not a large statue |
| Ellis PIF Standard, 15 mm3/s, no input shaper | Author's personal Voron V2; exact build unknown | 0.4 mm in source | ABS; preset label `ABS - KVP`, manufacturer field unknown; color/lot unknown | SuperSlicer 2.4.58.5 | Legacy author-used profile family; exact variant not tied to an individual test |
| Ellis Decorative Standard, same variant | Same reported setup | 0.4 mm in source | Same incomplete filament evidence | Same legacy version | Legacy reference, no automatic Orca conversion |

[Trinity author statement and original files](https://github.com/TrinityLabs3D/Trinity-system/tree/4ef4c6225797dbb5caf72daead3f304e731a5d14)
identify three matching process/filament pairs and the reference material. The
originals remain linked under their CC-BY-NC-SA license; they are not redistributed
inside Kinship. Physical testing is the author's report, not our independently
reproduced result.

[Ellis originals and test context](https://github.com/AndrewEllis93/Ellis-SuperSlicer-Profiles/tree/e6842a9dd333f91aa8fe8dcf94b48f0fabcac4aa)
are historical and explicitly version-specific. A profile label does not establish
the tested filament manufacturer or batch. No license for redistribution has
been established, so these files are linked only.

## Literal values from the files

Speeds are the original requested outer / inner / sparse-infill values, in mm/s.
They are not achieved-speed measurements. Setting names and values are preserved;
missing values are never filled from Kinship defaults.

| Profile | Layer, mm | Walls | Infill | Outer / inner / infill | Supports in original |
| --- | --- | --- | --- | --- | --- |
| Trinity Miniature | 0.06 | 5 | 15% gyroid | 12 / 42 / 55 | Automatic organic trees, 0.18 mm top gap, 3 top interfaces, 0.20 mm interface spacing |
| Trinity Vehicle | 0.06 | 5 | 22% gyroid | 14 / 42 / 52 | Same listed support values |
| Trinity Scenery | 0.08 | 3 | 10% grid | 22 / 65 / 80 | Same listed support values |
| Ellis PIF Standard | 0.20 | 4 | 40% grid | 80 / 150 / 300 | Off; dormant contact/interface settings remain in the original file |
| Ellis Decorative Standard | 0.20 | 3 | 10% monotonic | 80 / 150 / 300 | On, grid style, 0.10 mm contact distance, 2 interfaces, 0.20 mm interface spacing |

These summaries do not replace the paired source bundle or import its custom
G-code. The Trinity README requires matching process and filament pairs; its
speeds/calibration are not automatically adapted to another machine.

## Candidates with incomplete evidence

- **Fat Dragon Games v20:** the creator's public screenshot package was downloaded
  and visually inspected. Profile titles identify A1, 0.2 mm, 0.08 mm layers;
  screenshots show four walls, 15% cubic and 35/45/45 mm/s feature speeds. They do
  not establish the actual spool brand; an inherited Bambu Lab vendor label is
  insufficient. The importable JSON storefront download returned HTTP 403, and
  support settings are absent from the screenshot package. This is a screenshot
  reference, not an inspected complete profile bundle.
  [Creator page](https://www.fatdragongames.com/fdgfiles/bambu-studio-slicer-profiles-a1-mini-3d-printer/)
- **Loot Studios:** the article names a Bambu-tested workflow but does not identify
  the exact printer model, spool product or tested app version. No complete
  downloadable artifact was verified. Its published values are not expanded with
  chosen defaults.
  [Creator reference](https://app.lootstudios.com/knowledge-hub/loot-studios-fdm-settings-in-other-slicers/)

## Coverage and compatibility

Miniature characters, vehicles and tabletop scenery have the author-reported
Trinity references. Functional and decorative printing also have the explicitly
legacy Ellis references. Cosplay and prototype firsthand reports are now available, and an original Kobra
S1 bundle has been inspected. Its process defaults differ from its reported test.
Exact-file test linkage remains documented, but it no longer blocks the goal
guides or firsthand examples. The source setup is adaptation context; the catalog
does not claim that every source was tested on the active X400.

The native **Settings guide** dialog shows reported printer, nozzle, filament, version
unknowns, evidence level, original values, links and file hashes. It does not
partially apply or translate those profiles, import creator G-code, or install
material calibration.

## Verify original profiles

The [catalog](../orca_kinship/data/community_recommendations.json) records the
source URL, checksum and location of each value in its original file. Use a
local cache to check the files and displayed values. Add `--download` to
retrieve missing originals from the recorded sources.

```powershell
$cache = Join-Path $env:USERPROFILE 'Documents\OrcaBuilds\opbuild\downloads\community-profiles'
python tools/verify_community_profiles.py --cache $cache --download
```

This checks file contents. It does not run G-code, install presets or verify
reported print quality. [Community reports](non-miniature-profile-evidence.md)
document the source printers and known limitations separately.

## Fat Dragon Games print reports

| Reporter | Reported printer/nozzle | Reported material | Important missing link |
| --- | --- | --- | --- |
| [u/yngve85](https://www.reddit.com/r/TheAstraMilitarum/comments/1rcdoei/fdm_printed_kill_team_proxys/) | Bambu Lab A1, 0.2 mm | SUNLU PLA Meta; color/lot unknown | FDG version and exact file not provided |
| [u/Jealous_Werewolf5208](https://www.reddit.com/r/FDMminiatures/comments/1slcy95/printed_and_painted_someone_who_did_nothing_wrong/) | A1 Mini, 0.2 mm, 0.06 mm layers | PolyTerra PLA; color/lot unknown | Version/file not provided; resin-style supports were used |

These are community-reported physical prints, not proof that the currently linked
v20 artifact or its unchanged settings were replicated. They do not fill in the
creator's unknown tested spool, nor establish transfer to X400. The catalog keeps
these reports with the incomplete FDG candidate rather than labeling v20 verified.

Firsthand print reports are now separate catalog records under their project
types. Mixed outcomes, unknown fields and missing artifact linkage stay visible.
They are not included in the count of settings verified from original files.
