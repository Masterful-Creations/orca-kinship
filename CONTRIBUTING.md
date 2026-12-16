# Contributing to Orca Kinship

Kinship is an experimental fork of [OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer).
[@mmalpartida](https://github.com/mmalpartida) maintains it at Masterful Creations
STEAM Academy. Bug reports, focused fixes and reproducible test cases are welcome.

## Report a problem

Open an [issue](https://github.com/Masterful-Creations/orca-kinship/issues).
Include the Kinship version, operating system, printer model, firmware,
nozzle size and the steps that reproduce the problem. Describe what you
expected and what happened. For a multi-plate issue, mention the active plate
and whether saving and reopening affects the result.

Share only a minimal example. Check projects, screenshots and logs for
printer addresses, access codes and personal details. Never attach your
settings folder. If you tested on hardware, include the physical outcome
and distinguish it from a simulation or slice preview.

## Work on a change

1. Follow the [build guide](docs/building-native.md) to reconstruct
   `native/orca`. The [source record](native/source.json) identifies
   the exact upstream commit.
2. Make one focused change. Keep your personal configuration and test
   outputs outside the commit.
3. Run the relevant [tests](docs/validation.md). For printer changes,
   check switching plates, saving and reopening, tool assignments and
   the destination shown in Device.
4. For native changes, update the cumulative patch. In the nested checkout,
   review the changes against the pinned upstream revision, including new
   source files and binary resources. Keep upstream changes already in the
   patch. Verify that the new patch applies to a fresh upstream checkout.
5. Describe the behavior, checks and remaining limitations in your pull request.

Preserve attribution and license notices. When adapting someone else's work,
credit the authors and document the source, revision and changes in
[THIRD_PARTY.md](THIRD_PARTY.md).

## Project direction and upstream plan

Kinship ships separately so we can explore workflows for different printers
in one project. We bring in OrcaSlicer updates and contribute suitable fixes
upstream. Keep generally useful fixes separate from Kinship branding and
features, include a minimal reproduction and follow
[OrcaSlicer's contribution guidance](https://github.com/OrcaSlicer/OrcaSlicer/blob/main/CONTRIBUTING.md).
When a fix lands in an upstream release, adopt that version and remove the
duplicate change from the patch.
