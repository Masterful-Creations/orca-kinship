# Community reports for wearables, functional parts and prototypes

Primary reports and original files reviewed November 26, 2026. A physical print
report, an inspected preset file and a successful transfer to another printer are
different claims. Unreported fields remain unknown.

| Goal / actual job | Printer | Nozzle | Reported filament | What was actually established |
| --- | --- | --- | --- | --- |
| Cosplay Spider-Man faceshell | Bambu H2D | 0.4 mm | Bambu PLA Basic; Bambu Support for PLA interface | Owner printed and kept the shell; crown defects remained. Detailed settings published, no process file. |
| Cosplay helmet | Bambu X1 Carbon | Not reported | eSUN; formulation not reported | Owner liked the helmet; internal dome droop was accepted under foam. Exact profile revision unknown. |
| Functional Gridfinity benchmark | Stock Kobra S1, compared with stock P1S | OEM 0.4 mm on both | eSUN High Speed PLA | Author reports repeated matched print jobs and links an original bundle. Downloaded process defaults differ from the described benchmark. |
| Fitted stems / small mating-part development | Prusa MK4S | 0.4 mm | Prusament PLA | Author reports rigid, accurate printed stems and gives settings. No complete process preset or speed data. |
| Functional material preset | Mostly stock Prusa i3 MK3S+ | Not reported | Overture Easy Nylon, according to uploaded filename | Author says each material preset produced functional parts. Filament-only file retains another vendor's identity/inheritance; not a complete or fully tuned process. |
| Prototype GoPro parts | Bambu P2S | Standard supplied 0.4 mm | SUNLU PETG-CF | User reports approximately half a spool used on prototypes with SUNLU's website profile. Exact file/version and strength results unknown. |
| Fast sample / draft lead | Ender 3 Pro | Not reported in inspected test statement | Not reported | CHEP reports an extruder-top print in 23 rather than 37 minutes using FF_0.28(Extra-Fast). Original project not inspected here. |

## Cosplay

[H2D faceshell report](https://forum.bambulab.com/t/how-to-prevent-this-hump-and-stair-stepping-on-crown-of-a-helmet/258767):
0.16 mm layers after a 0.20 mm first layer, three walls, 5% gyroid, 100 mm/s outer
wall, manual organic trees from the plate, three interfaces, zero top gap and
zero interface spacing. **Zero-gap contact used a different support-interface
material.** This is a mixed-result print, with a raised crown and stair-stepping;
it is not an unqualified best-finish recommendation.

[X1C helmet report](https://www.reddit.com/r/BambuLab/comments/16syzhh/im_continually_surprised_by_how_much_i_can_fit_in/):
two walls, adaptive cubic and tree supports were reported. Do not infer the nozzle,
infill percentage, eSUN formulation, or contact gap. A different helmet's linked
MakerWorld profile is not substituted for this report's unidentified project.

## Functional parts

[Kobra S1 benchmark and original download](https://www.reddit.com/r/anycubic/comments/1jj80tm/optimized_kobra_s1_profile/):
the author reports 0.20 mm layers, three walls, three top/bottom layers and 15%
grid on 6U Gridfinity bins. The original downloaded archive contains a nested
`.anycubic_printer` bundle with machine, filament, `Defaults v2` and `Defaults v2.1`
process files. Its base process contains **two walls and 20% crosshatch**. These
are recorded separately; the downloaded process is not labeled an unchanged
replication of the described test. Its calibration and machine G-code are not
installed by Kinship.

[MK4S fitted-stem workflow](https://github.com/wolfwood/navcaps/blob/915738e5142f06c159c3ed8c88f4411b0eb2630a/README.md):
the author reports 0.20 mm layers, 0.4 mm nozzle, four perimeters and no required
support. Rectilinear is recommended and 0% is offered as an option; the exact
tested percentage is not isolated. Print at least two stems or another taller
part for cooling. This is evidence for tiny fitted parts, not a tested fast-draft
profile for large enclosures.

[MK3S+ material-test statement](https://github.com/smokintbird/PrusaSlicerFilamentProfiles/blob/a3dde84416ac79c61a96f625538ad68303da97ee/README.md):
the owner explicitly reports functional-part prints before uploading each
filament preset, and says they are not fully tuned. The Overture-named INI retains
Filatech PA inheritance/vendor fields. Nozzle size and process settings cannot be
filled in from the stock printer specifications.

## Prototypes

[P2S prototype report](https://www.reddit.com/r/BambuLab/comments/1v7wihs/sunlu_petgcf/):
the relevant user is **u/YellowLT**, who names P2S, standard 0.4 mm nozzle and
SUNLU's profile. Neighboring H2D calibration values belong to a different user
with a tungsten-carbide nozzle; they are not the settings used for the P2S test.
The exact manufacturer profile artifact/revision has not been established.

[CHEP's Extra Fast project and test](https://thangs.com/designer/CHEP/3d-model/Filament%20Friday%20Extra%20Fast%20Cura%20Profile-56518):
the 0.28 mm project is a real creator-published draft/sample lead, with a reported
time comparison. Its missing nozzle and spool details remain missing. Newer paid
HyperFast profiles are separate versions, not substitutes for the old test.
