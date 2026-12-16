# Sample projects and test data

Start with [two-plates.3mf](two-plates.3mf). It contains a small cube on
each plate. Open a copy in Kinship, choose a different slicing profile for
each plate and compare the results in Preview.

| Files | Purpose |
| --- | --- |
| [fleet.json](fleet.json) | Expected profiles, beds, tools and layer heights for the four-printer test. |
| [loopback-connections.json](loopback-connections.json) | Local test addresses and a dummy key. The last plate deliberately has no destination. |
| [two-printers.json](two-printers.json) and [u1-experimental.json](u1-experimental.json) | Sample assignments for the optional Python routing tools. |
| [Profile sources](profiles/provenance.json) | Original OrcaSlicer profile paths and revisions. |

## Inspect a project offline

Run these commands from the repository root with Python 3.12 or later.
The Python tools support project inspection and routing tests. The
[Windows application](../README.md#try-the-windows-preview) runs independently.

```powershell
python -m orca_kinship inspect examples/two-plates.3mf
python -m orca_kinship --help
```

The `plan` and `slice` commands use the executable specified in the JSON
assignment file. Edit a local copy to point to your OrcaSlicer executable
and use only trusted manifests. The sample profiles are test inputs.
Use calibrated printer and filament settings for actual prints.

For the GUI workflow with simulated printers, see the
[isolated application tests](../docs/building-native.md#isolated-application-tests).
