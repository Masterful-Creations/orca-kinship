"""Verify native feature-preserving mesh controls in an isolated project."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import product
from datetime import datetime
import json
import math
import os
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET
import zipfile

from orca_build_paths import NATIVE_APP
from test_native_plates import write_config

ROOT = Path(__file__).resolve().parents[1]
CORE = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'


def fixture(path: Path) -> int:
    vertices = [(0., 0., 170.)]
    faces = []
    rings, segments = 24, 48
    for ring in range(1, rings):
        theta = math.pi * ring / rings
        for j in range(segments):
            phi = 2 * math.pi * j / segments
            noise = 0.04 * (-1 if (ring + j) % 2 else 1)
            vertices.append(((75 + noise) * math.sin(theta) * math.cos(phi),
                             (60 + noise) * math.sin(theta) * math.sin(phi),
                             85 + (85 + noise) * math.cos(theta)))
    south = len(vertices)
    vertices.append((0., 0., 0.))
    for j in range(segments):
        faces.append((0, 1 + j, 1 + (j + 1) % segments))
        a = 1 + (rings - 2) * segments + j
        b = 1 + (rings - 2) * segments + (j + 1) % segments
        faces.append((south, b, a))
    for ring in range(rings - 2):
        for j in range(segments):
            a = 1 + ring * segments + j
            b = 1 + ring * segments + (j + 1) % segments
            c, d = a + segments, b + segments
            faces.extend(((a, c, d), (a, d, b)))
    # A separate sharp component exercises preservation alongside curved surfaces.
    start = len(vertices)
    vertices.extend((x + 95., y, z) for x, y, z in
                    ((0, 0, 0), (20, 0, 0), (20, 20, 0), (0, 20, 0),
                     (0, 0, 30), (20, 0, 30), (20, 20, 30), (0, 20, 30)))
    faces.extend(tuple(start + i for i in f) for f in
                 ((0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4),
                  (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)))
    ET.register_namespace('', CORE)
    node = lambda parent, tag, attrs={}: ET.SubElement(parent, '{' + CORE + '}' + tag, attrs)
    model = ET.Element('{' + CORE + '}model', {'unit': 'millimeter'})
    resources = node(model, 'resources')
    obj = node(resources, 'object', {'id': '1', 'type': 'model', 'name': 'Curved surface and sharp edges'})
    mesh = node(obj, 'mesh')
    vs, fs = node(mesh, 'vertices'), node(mesh, 'triangles')
    for point in vertices:
        node(vs, 'vertex', dict(zip(('x', 'y', 'z'), (format(v, '.8g') for v in point))))
    for face in faces:
        node(fs, 'triangle', dict(zip(('v1', 'v2', 'v3'), map(str, face))))
    node(node(model, 'build'), 'item', {'objectid': '1'})
    with zipfile.ZipFile(ROOT / 'examples/two-plates.3mf') as template:
        with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as output:
            for name in ('[Content_Types].xml', '_rels/.rels'):
                output.writestr(name, template.read(name))
            output.writestr('3D/3dmodel.model', ET.tostring(model, encoding='utf-8', xml_declaration=True))
    return len(faces)


def triangles(path: Path) -> int:
    with zipfile.ZipFile(path) as archive:
        return sum(len(ET.fromstring(archive.read(name)).findall('.//{' + CORE + '}triangle'))
                   for name in archive.namelist() if name.endswith('.model'))


def mesh_geometry(path: Path) -> tuple[list[tuple[float, ...]], list[tuple[int, ...]]]:
    vertices, faces = [], []
    with zipfile.ZipFile(path) as archive:
        for name in archive.namelist():
            if not name.endswith('.model'):
                continue
            for mesh in ET.fromstring(archive.read(name)).iter('{' + CORE + '}mesh'):
                offset = len(vertices)
                vertices.extend(tuple(float(v.get(k)) for k in ('x', 'y', 'z'))
                                for v in mesh.find('{' + CORE + '}vertices'))
                faces.extend(tuple(offset + int(f.get(k)) for k in ('v1', 'v2', 'v3'))
                             for f in mesh.find('{' + CORE + '}triangles'))
    assert vertices, 'Expected fixture geometry in the saved project'
    # Import centers the mesh; compare shape independently of that translation.
    center = tuple(sum(v[k] for v in vertices) / len(vertices) for k in range(3))
    return [tuple(v[k] - center[k] for k in range(3)) for v in vertices], faces


def verify_original_geometry(source: Path, saved: Path) -> float:
    original, original_faces = mesh_geometry(source)
    exported, exported_faces = mesh_geometry(saved)
    assert len(original) == len(exported), 'Display-only export changed source vertices'
    tolerance = 0.0002  # Allow float serialization, far below optimization tolerance.
    buckets = defaultdict(list)
    for index, point in enumerate(original):
        buckets[tuple(math.floor(c / tolerance) for c in point)].append(index)
    used, mapping, maximum_error = set(), {}, 0.0
    for index, point in enumerate(exported):
        key = tuple(math.floor(c / tolerance) for c in point)
        candidates = []
        for delta in product((-1, 0, 1), repeat=3):
            for candidate in buckets[tuple(key[k] + delta[k] for k in range(3))]:
                if candidate in used:
                    continue
                distance = sum((point[k] - original[candidate][k]) ** 2 for k in range(3))
                if distance <= tolerance ** 2:
                    candidates.append((distance, candidate))
        assert candidates, 'Display-only export changed the original surface'
        distance, candidate = min(candidates)
        maximum_error = max(maximum_error, math.sqrt(distance))
        mapping[index] = candidate
        used.add(candidate)
    # Cyclic rotations preserve winding; reversing a triangle does not.
    face_key = lambda face: min(face, face[1:] + face[:1], face[2:] + face[:2])
    assert Counter(map(face_key, original_faces)) == Counter(
        face_key(tuple(mapping[i] for i in face)) for face in exported_faces
    ), 'Display-only export changed face connectivity or winding'
    return maximum_error


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe', type=Path, default=NATIVE_APP / 'src/Release/orca-pod-integration.exe')
    parser.add_argument('--timeout', type=int, default=300)
    args = parser.parse_args()
    output = ROOT / 'native/integration-runs' / datetime.now().strftime('%Y%m%d-%H%M%S-mesh')
    output.mkdir(parents=True)
    original = fixture(output / 'input.3mf')
    write_config(output / 'data/OrcaSlicer.conf', fleet=True)
    env = dict(os.environ, ORCA_POD_TEST_DIR=str(output), ORCA_POD_TEST_MODE='mesh-optimization')
    print(f'Mesh optimization artifacts: {output}', flush=True)
    with (output / 'process.log').open('wb') as log:
        result = subprocess.run([str(args.exe.resolve()), '--datadir', str(output / 'data')],
                                cwd=args.exe.resolve().parent, env=env,
                                stdout=log, stderr=subprocess.STDOUT, timeout=args.timeout)
    report_path = output / 'mesh-optimization-report.json'
    report = json.loads(report_path.read_text()) if report_path.exists() else {'status': 'failed', 'error': 'No native report'}
    if result.returncode == 0 and report.get('status') == 'passed':
        assert triangles(output / 'display-only.3mf') == original, 'Display-only export changed source triangles'
        assert triangles(output / 'optimized.3mf') == report['optimized_triangles'], 'Applied mesh did not persist'
        report['max_serialization_error_mm'] = verify_original_geometry(output / 'input.3mf', output / 'display-only.3mf')
        report['geometry_checks'] = 'passed'
        report['archive_checks'] = 'passed'
    else:
        report['status'] = 'failed'
    (output / 'summary.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    return 0 if report['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
