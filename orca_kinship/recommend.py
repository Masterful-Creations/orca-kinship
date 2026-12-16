"""Explainable layer-height experiments on copies of native Kinship projects.

This proposes experiments, not a prediction of physical print quality.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile


def plan_project(path, plate_number=1):
    path = Path(path)
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read('Metadata/model_settings.config'))
    plates = root.findall('plate')
    if not 1 <= plate_number <= len(plates):
        raise ValueError('Plate number is outside the project')
    plate = plates[plate_number - 1]
    node = next((m for m in plate.findall('metadata')
                 if m.get('key') == 'orca_pod_printer_context'), None)
    if node is None:
        raise ValueError('This experiment requires a saved native Kinship plate context')
    context = json.loads(node.get('value'))
    if context.get('version') not in (1, 2, 3):
        raise ValueError('Unsupported plate context version')
    settings = context['settings']
    nozzle = [float(x) for x in settings['nozzle_diameter'].split(',')]
    if len(set(nozzle)) != 1:
        raise ValueError('Mixed nozzle sizes need a tool-aware recommendation')
    current = float(settings['layer_height'])
    minimum = max(float(x) for x in settings['min_layer_height'].split(','))
    maximum = min(float(x) for x in settings['max_layer_height'].split(','))
    if maximum <= 0:
        maximum = nozzle[0] * .75
    if not all(math.isfinite(x) for x in [*nozzle, current, minimum, maximum]) or nozzle[0] <= 0:
        raise ValueError('Invalid nozzle or layer-height limits')
    candidates = []
    for label, ratio, reason in [
        ('finer', .4, 'Smaller layers may improve sloped surfaces; expect more layers.'),
        ('faster', .6, 'Larger layers may reduce estimated print time; expect more visible stepping.'),
    ]:
        height = round(nozzle[0] * ratio, 3)
        if (label == 'finer' and height >= current) or (label == 'faster' and height <= current):
            continue
        if minimum <= height <= maximum and abs(height - current) > .001:
            candidates.append({'id': label, 'changes': {'layer_height': f'{height:g}'},
                               'reason': reason, 'status': 'unmeasured'})
    object_ids = {m.get('value') for instance in plate.findall('model_instance')
                  for m in instance.findall('metadata') if m.get('key') == 'object_id'}
    overrides = []
    for obj in root.findall('object'):
        if obj.get('id') in object_ids:
            for metadata in obj.iter('metadata'):
                if metadata.get('key') in ('layer_height', 'layer_height_profile'):
                    overrides.append(metadata.get('key'))
    with zipfile.ZipFile(path) as archive:
        if any('layer_height' in n.lower() for n in archive.namelist()):
            overrides.append('saved layer-height data')
        if any(n.lower().endswith('.gcode') for n in archive.namelist()):
            overrides.append('cached G-code: save an unsliced project copy first')
    if overrides:
        candidates = []
    return {'source': str(path.resolve()),
            'source_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
            'goal': 'balance', 'plate': plate_number, 'plate_count': len(plates),
            'printer': settings.get('printer_model'), 'nozzles': nozzle,
            'baseline': {k: settings.get(k) for k in
                         ('layer_height', 'wall_loops', 'sparse_infill_density', 'enable_support')},
            'candidates': candidates, 'blocking_overrides': overrides,
            'limits': ['No geometry, orientation, support-need, or physical quality scoring yet.',
                       'Balanced keeps the existing baseline until comparisons are reviewed.',
                       'Temperature, flow, pressure advance, speeds and first layer are preserved.']}


def write_experiments(path, output, plate_number=1):
    """Create new files exclusively; change only the selected context's layer height."""
    path, output = Path(path), Path(output)
    plan = plan_project(path, plate_number)
    output.mkdir(parents=True, exist_ok=True)
    destinations = [output / f"plate-{plate_number}-{c['id']}.3mf"
                    for c in plan['candidates']] + [output / 'recommendations.json']
    if any(p.exists() for p in destinations):
        raise FileExistsError('Experiment output already exists; choose a new directory')
    with zipfile.ZipFile(path) as archive:
        original = archive.read('Metadata/model_settings.config')
        for candidate in plan['candidates']:
            root = ET.fromstring(original)
            plate = root.findall('plate')[plate_number - 1]
            node = next(m for m in plate.findall('metadata')
                        if m.get('key') == 'orca_pod_printer_context')
            context = json.loads(node.get('value'))
            context['settings'].update(candidate['changes'])
            if context['version'] == 3:
                context['plate_overrides'].update(candidate['changes'])
            node.set('value', json.dumps(context, ensure_ascii=True, separators=(',', ':')))
            destination = output / f"plate-{plate_number}-{candidate['id']}.3mf"
            with zipfile.ZipFile(destination, 'x', zipfile.ZIP_DEFLATED) as result:
                for entry in archive.infolist():
                    result.writestr(copy.copy(entry), ET.tostring(root, encoding='utf-8', xml_declaration=True)
                                    if entry.filename == 'Metadata/model_settings.config'
                                    else archive.read(entry.filename))
            candidate['project'] = str(destination.resolve())
    if hashlib.sha256(path.read_bytes()).hexdigest() != plan['source_sha256']:
        raise RuntimeError('Source changed during experiment generation')
    with (output / 'recommendations.json').open('x', encoding='utf-8') as stream:
        json.dump(plan, stream, indent=2)
    return plan
