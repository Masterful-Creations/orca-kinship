# Where the per-plate idea came from

PrusaSlicer 3.0's [multi-bed workflow](https://blog.prusa3d.com/prusaslicer-3-0-preview-built-for-the-future-of-3d-printing_137672/)
inspired the way Kinship groups a model, a plate and a printer. The comparison
below refers to the [PrusaSlicer 3.0 preview](https://github.com/prusa3d/PrusaSlicer/tree/e6c85c50dcc56f9968a61dfdd7a3b695e1004037).

| Task | PrusaSlicer 3.0 preview | Orca Kinship |
| --- | --- | --- |
| Find a part | Follow the printer, bed and object in the [object tree](https://help.prusa3d.com/article/first-print-with-prusaslicer-3-0-0_1079761). | Select the plate in Prepare to restore its printer, bed and tools. |
| Set up another printer | Add a printer with its own bed and configuration. | Choose a slicing profile for the plate. Choose a physical destination separately. |
| Keep the project | Save the native project as a 3MF. | Save the 3MF with printer settings, shared choices and plate overrides. |

A shared file extension does not guarantee that printer settings transfer
between slicers. Keep the original project, review the profiles and slice
again when switching applications. See [plate settings](project-settings-family-view.md)
for how Kinship resolves overrides.
