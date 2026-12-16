# Third-party attribution

## OrcaSlicer source and profiles

The native patch in `native/patches/` modifies OrcaSlicer at the pinned revision
in `native/source.json`. Reconstruct the full source using that upstream revision
and the cumulative patch. Preserve upstream source headers and license notices.

The stock profiles in `examples/profiles/` derive from the OrcaSlicer project at revision `eef7710c`. Exact source paths are recorded in `provenance.json`; the retrieval and inheritance resolver is `tools/fetch_demo_profiles.py`.

Source: https://github.com/OrcaSlicer/OrcaSlicer/tree/eef7710c/resources/profiles

License: GNU Affero General Public License, version 3. The accompanying OrcaSlicer license is retained at `docs/OrcaSlicer-LICENSE.txt`. Local adaptations flatten inheritance/includes, clear `inherits`, remove packaging metadata, and set `from` to `User`. Profiles are baselines, not calibrated machine configurations.

Orca Kinship is an independent proof of concept and is not an official OrcaSlicer release.

## Snapmaker U1 integration and color catalog

The U1 print-option and device-command integration follows the public protocols
in [Snapmaker Orca v2.4.1](https://github.com/Snapmaker/OrcaSlicer/tree/bac6fd5c1e1c23ddf057cf6471ba4ed7ed621c4c)
and [U1 Klipper](https://github.com/Snapmaker/u1-klipper/tree/7ac453b50fe6779b2ec0b759038a17da5e6d671d),
with HTTP start-response behavior checked against
[U1 Moonraker](https://github.com/Snapmaker/u1-moonraker/tree/ed7b3752a9a938c87ee086f3b7b21a9352a2a0c9).
The supported official color swatches in `snapmaker-colors.js` derive from
Snapmaker Orca's `resources/profiles/Snapmaker/filament/filaments_colours.json`
at that pinned revision. The source repository declares AGPLv3. Product names,
SKUs and colors retain their manufacturer attribution. See
[feature coverage](docs/snapmaker-features.md) for the adaptation and limits.

## Per-plate printer settings

PrusaSlicer's per-bed workflow inspired Kinship's approach to managing
different printers in one project. See the [workflow comparison](https://github.com/Masterful-Creations/orca-kinship/blob/main/docs/prusaslicer-3-assessment.md)
for the design choices and differences.

## Native wave overhangs

The native wave generator and associated slicing/settings/cooling integration
are adapted from [Dennis Klappe's OrcaSlicer-WaveOverhangs](https://github.com/dennisklappe/OrcaSlicer-WaveOverhangs),
revision `0e44f2bcef5e38c84607f3c955a03629342cdc32`.
The original source headers are preserved. The source declares AGPLv3 or later;
Kinship continues to distribute its source under AGPLv3 with the retained license.

- Wave-overhang algorithm: **Janis A. Andersons**.
- Arc-overhang precursor and PrusaSlicer integration: **Steven McCulloch**
  ([arc-overhang](https://github.com/stmcculloch/arc-overhang),
  [PrusaSlicer-WaveOverhangs](https://github.com/stmcculloch/PrusaSlicer-WaveOverhangs)).
- OrcaSlicer port and subsequent integration: **Dennis Klappe** and contributors.
- Research: **Janis A. Andersons, Salome Sanchez and Tom Vaneker**,
  [Wave-inspired path-planning strategy for support-free horizontal overhangs in FDM](https://doi.org/10.1016/j.addlet.2026.100392),
  Additive Manufacturing Letters 18 (2026), article 100392.

Kinship adaptations port the feature to its pinned Orca base and add a distinct
neon green Wave overhang Preview category, persistent G-code type identification, and
cantilever export/reload verification. These changes do not claim authorship of
the original wave algorithm. The imported revision uses the Andersons generator;
Kaiser's separate Python LaSO generator and support pins are not included.
