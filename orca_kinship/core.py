"""Offline plate routing and isolated OrcaSlicer CLI jobs. No printer commands."""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import uuid
import xml.etree.ElementTree as ET
import zipfile

CORE_NS = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'

def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def write_json(path, data):
    Path(path).write_text(json.dumps(data, indent=2), encoding='utf-8')

def sha256(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def inspect_project(path):
    """Read Orca plate metadata without extracting or modifying the project."""
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read('Metadata/model_settings.config'))
        objects = {o.get('id'): {m.get('key'): m.get('value') for m in o.findall('metadata')} for o in root.findall('object')}
        plates = []
        for index, plate in enumerate(root.findall('plate'), 1):
            meta = {m.get('key'): m.get('value') for m in plate.findall('metadata')}
            instances = [{m.get('key'): m.get('value') for m in i.findall('metadata')} for i in plate.findall('model_instance')]
            plates.append({'plate': index, 'name': meta.get('plater_name') or f'Plate {index}', 'instances': instances, 'objects': [objects.get(i.get('object_id'), {}).get('name', 'Unnamed') for i in instances]})
        if not plates:
            raise ValueError('Project has no Orca plate metadata. Save it as an OrcaSlicer project first.')
        return plates

def validate_manifest(path):
    path = Path(path).resolve()
    base = path.parent
    manifest = read_json(path)
    if manifest.get('schema_version') != 1:
        raise ValueError('Expected schema_version 1')
    def resolve(value):
        p = Path(value)
        return p.resolve() if p.is_absolute() else (base / p).resolve()
    project = resolve(manifest['project'])
    executable = resolve(manifest['orca_executable'])
    if not project.is_file() or not executable.is_file():
        raise ValueError('Project and OrcaSlicer executable must exist')
    plates = {p['plate']: p for p in inspect_project(project)}
    jobs = []
    assigned = set()
    for assignment in manifest['assignments']:
        plate = assignment['plate']
        if type(plate) is not int or plate not in plates or plate in assigned:
            raise ValueError(f'Invalid, missing, or duplicate plate assignment: {plate}')
        if not plates[plate]['instances']:
            raise ValueError(f'Plate {plate} is empty')
        assigned.add(plate)
        printer_id = assignment['printer']
        printer = manifest['printers'][printer_id]
        profiles = {}
        for kind in ['machine', 'process', 'filament']:
            f = resolve(printer[kind])
            d = read_json(f)
            if d.get('type') != kind or d.get('inherits') or d.get('include') or d.get('includes'):
                raise ValueError(f'{f.name}: expected flattened {kind} profile')
            if d.get('post_process') or d.get('plugins') or d.get('post_process_plugin'):
                raise ValueError(f'{f.name}: external post-processing/plugins require separate integration')
            profiles[kind] = f
        jobs.append({'plate': plate, 'printer': printer_id, 'label': printer.get('label', printer_id), 'profiles': profiles})
    if not jobs:
        raise ValueError('Assign at least one plate')
    return {'project': project, 'executable': executable, 'output': resolve(manifest.get('output_dir', '../outputs')), 'jobs': jobs}

def run_manifest(path, on_progress=lambda message: None):
    plan = validate_manifest(path)
    run_dir = plan['output'] / (time.strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:8])
    run_dir.mkdir(parents=True)
    # Freeze the source once: every job sees the same project even if the user saves again.
    project = run_dir / 'source.3mf'
    project.write_bytes(plan['project'].read_bytes())
    report = {'status': 'running', 'source': str(plan['project']), 'source_sha256': sha256(project), 'jobs': [], 'dispatch': 'offline-only'}
    write_json(run_dir / 'report.json', report)
    try:
        for job in plan['jobs']:
            on_progress(f"Slicing plate {job['plate']} for {job['label']}…")
            dest = run_dir / f"plate-{job['plate']}"
            dest.mkdir()
            data = dest / 'orca-data'
            data.mkdir()
            write_json(data / 'OrcaSlicer.conf', {'version': '2.5.1', 'app': {'single_instance': '0'}})
            local = {}
            for kind, src in job['profiles'].items():
                local[kind] = dest / f'{kind}.json'
                profile = read_json(src)
                if kind == 'process':
                    # Explicitly clear inherited project post-processing in this offline POC.
                    profile.update(post_process=[], plugins=[], post_process_plugin='')
                write_json(local[kind], profile)
            args = [str(plan['executable']), '--datadir', str(data), '--debug', '3', '--load-settings', str(local['machine']) + ';' + str(local['process']), '--load-filaments', str(local['filament']), '--slice', str(job['plate']), '--outputdir', str(dest), '--export-settings', str(dest / 'effective.json'), '--export-statistics', '--export-3mf', 'sliced.3mf', str(project)]
            result = {'plate': job['plate'], 'printer': job['printer'], 'label': job['label'], 'status': 'running', 'command': args, 'profile_sha256': {k: sha256(v) for k, v in local.items()}}
            report['jobs'].append(result)
            write_json(run_dir / 'report.json', report)
            with (dest / 'cli.log').open('wb') as log:
                proc = subprocess.run(args, stdout=log, stderr=subprocess.STDOUT, timeout=300, creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
            result['exit_code'] = proc.returncode
            if proc.returncode != 0:
                raise RuntimeError(f"Plate {job['plate']} failed (Orca exit {proc.returncode}); see {dest}")
            effective_path = dest / 'effective.json'
            gcodes = sorted(dest.glob('*.gcode'))
            if not effective_path.is_file() or len(gcodes) != 1 or gcodes[0].stat().st_size < 100:
                raise RuntimeError(f'Expected effective settings and one nonempty G-code file in {dest}')
            effective = read_json(effective_path)
            machine = read_json(local['machine'])
            if effective.get('printer_model') != machine.get('printer_model'):
                raise RuntimeError('Effective printer model does not match assignment')
            for key in ['nozzle_diameter', 'printable_area', 'printable_height']:
                if key in machine and effective.get(key) != machine[key]:
                    raise RuntimeError(f'Effective machine setting mismatch: {key}')
            expected_process = read_json(local['process'])
            if 'layer_height' in expected_process and str(effective.get('layer_height')) != str(expected_process['layer_height']):
                raise RuntimeError('Effective layer height does not match process profile')
            with zipfile.ZipFile(dest / 'sliced.3mf') as archive:
                emitted = [n for n in archive.namelist() if n.endswith('.gcode')]
                if len(emitted) != 1:
                    raise RuntimeError('Sliced project must contain exactly one plate of G-code')
            result.update(status='sliced', gcode=str(gcodes[0]), gcode_sha256=sha256(gcodes[0]), printer_model=effective['printer_model'], layer_height=effective.get('layer_height'))
            write_json(run_dir / 'report.json', report)
        report['status'] = 'sliced'
        on_progress('Assigned jobs are ready for review. No files were sent to printers.')
    except Exception as exc:
        report['status'] = 'failed'
        report['error'] = str(exc)
        if report['jobs']:
            report['jobs'][-1]['status'] = 'failed'
        raise
    finally:
        write_json(run_dir / 'report.json', report)
    return run_dir
