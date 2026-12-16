# Feature-preserving mesh optimization

Right-click a single mesh part, or an object containing one part, in Prepare and choose **Simplify model**.
Enable **Preserve features** to reduce triangles within a surface tolerance.
Enable **Smooth surfaces** to reduce small surface irregularities before reduction.
The controls work on imported triangle meshes, including generated STL and OBJ
models; they do not depend on the service that created the model.

- **Protect sharp edges:** fixes vertices on edges whose adjacent face angle exceeds
  **Sharp edge angle**. A lower angle protects more detail and allows less smoothing.
  Open boundaries and endpoints of nonmanifold edges are always held fixed.
- **Surface tolerance:** bounds every output triangle inside a conservative CGAL
  polyhedral envelope of the original surface, in millimeters at the selected
  instance's scale. Smoothing also limits each vertex's accumulated motion to that
  distance from its original position. This is a one-sided surface bound, not a
  minimum wall thickness or a guarantee against self-intersections.
- **Smooth surfaces / Smoothing passes:** alternating positive and negative
  Laplacian passes reduce noise with less shrinkage. Protected vertices stay fixed;
  changes that flip a neighboring face or leave the envelope are rejected.
- **Decimate ratio:** the requested percentage of triangles to remove. Feature and
  tolerance constraints can stop the reduction early. Set it to zero for smoothing
  without triangle reduction.
- **Show original / Show wireframe:** compare the original and result without
  recomputing the preview, and inspect the triangle layout.
- **Use for display only:** caches the preview as transient viewport geometry.
  Slicing, exports and picking keep the original mesh. Detailed editing tools use
  the full mesh. Scene rebuilds may discard this cache; it is not stored in a project.
  Multi-color painted faces retain their full geometry for color rendering.
- **Restore full display detail:** removes that display cache for the selected part.
- **Apply:** replaces the printable mesh through the normal mesh-change path,
  including the existing painting preference, invalidation and undo/redo support.

For a dense helmet, an initial trial is a 45 degree sharp-edge angle, 0.1 mm
surface tolerance, three smoothing passes and a 50 percent reduction request.
Inspect the dome, visor, vents and fittings in the preview before applying. Raise
protection by lowering the angle if an intended crease is rounded. Increase the
angle only when unwanted mesh noise is being treated as a sharp feature.

The tool detects geometry, not the designer's intent. It cannot reconstruct
missing details, replace low-poly facets with new curvature, or repair an invalid
model. Exact duplicate vertices are welded without moving the surface; degenerate
triangles require repair before optimization. The envelope adds CPU and memory
cost, particularly on very large meshes. Cancellation is checked between passes
and collapses; envelope construction and sorting finish their current operation
before responding to cancellation.

Disabling **Preserve features** retains Orca's standard detail-level and ratio
simplification. Display-only optimization is a viewing aid; use Apply to reduce
the geometry processed during slicing.

## Before saving

Use Preview to check the sliced part, especially openings and thin walls.
Save a separate project if you need both versions. For the checks covering
display-only geometry and applied changes, see [validation](validation.md).
