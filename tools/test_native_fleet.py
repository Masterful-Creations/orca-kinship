"""Build and verify a four-plate native project; never upload or start a print."""
from __future__ import annotations

import argparse
import copy
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import uuid
import xml.etree.ElementTree as ET
import zipfile

from orca_build_paths import NATIVE_APP
from test_native_plates import ROOT, write_config

PROFILE = 'Centauri Carbon (Klipper) 0.4 nozzle'


def install_profiles(data: Path):
    destination = data / 'user/default/machine'
    destination.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / 'native/profiles' / (PROFILE + '.json'), destination / (PROFILE + '.json'))


def fixture(destination: Path):
    """Four independent model objects; no saved printer settings or connections."""
    core = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
    production = 'http://schemas.microsoft.com/3dmanufacturing/production/2015/06'
    ET.register_namespace('', core)
    ET.register_namespace('p', production)
    with zipfile.ZipFile(ROOT / 'examples/two-plates.3mf') as source:
        root = ET.fromstring(source.read('3D/3dmodel.model'))
        resources = root.find('{' + core + '}resources')
        build = root.find('{' + core + '}build')
        template = copy.deepcopy(next(iter(resources)))
        resources.clear()
        build.clear()
        for index, label in enumerate(['X400', 'U1', 'Centauri', 'Neptune']):
            obj = copy.deepcopy(template)
            obj.set('id', str(index + 2))
            obj.set('name', label + ' test cube')
            obj.set('{' + production + '}UUID', str(uuid.uuid5(uuid.NAMESPACE_URL, 'orca-pod/' + label)))
            resources.append(obj)
            ET.SubElement(build, '{' + core + '}item', {
                'objectid': str(index + 2), 'printable': '1',
                'transform': f'1 0 0 0 1 0 0 0 1 {60 + index * 30} 70 0',
                '{' + production + '}UUID': str(uuid.uuid5(uuid.NAMESPACE_URL, 'orca-pod/build/' + label)),
            })
        with zipfile.ZipFile(destination, 'w', zipfile.ZIP_DEFLATED) as output:
            for name in source.namelist():
                if name.startswith('Metadata/'):
                    continue
                output.writestr(name, ET.tostring(root, encoding='utf-8', xml_declaration=True)
                                if name == '3D/3dmodel.model' else source.read(name))


def inspect_project(path: Path):
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read('Metadata/model_settings.config'))
    contexts = []
    for plate in root.findall('plate'):
        metadata = next((x.get('value') for x in plate.findall('metadata')
                         if x.get('key') == 'orca_pod_printer_context'), None)
        if metadata:
            contexts.append(json.loads(metadata))
    fleet = json.loads((ROOT / 'examples/fleet.json').read_text())['printers']
    assert len(contexts) == 4
    for context, printer in zip(contexts, fleet):
        settings = context['settings']
        assert settings['printer_model'] == printer['model']
        assert abs(float(settings['layer_height']) - printer['layer_height']) < 1e-6
        assert len(settings['nozzle_diameter'].split(',')) == printer['tools']
        if printer['model'] == 'Snapmaker U1':
            for key, value in {'extruder_clearance_height_to_rod': 26,
                               'extruder_clearance_dist_to_rod': 41.2,
                               'extruder_clearance_radius': 72.5}.items():
                assert abs(float(settings[key]) - value) < 1e-6, key
        for key in ('printhost_apikey', 'printhost_password', 'print_host'):
            assert not settings.get(key, '').strip('"')
    assert not contexts[3].get('target', {}).get('device_id')
    return [{'printer': c['settings']['printer_model'], 'layer_height': c['settings']['layer_height'],
             'assigned': bool(c.get('target', {}).get('device_id'))} for c in contexts]


def instance_transforms(path: Path):
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read('3D/3dmodel.model'))
    return sorted(tuple(map(float, item.get('transform', '1 0 0 0 1 0 0 0 1 0 0 0').split()))
                  for item in root.iter() if item.tag.endswith('}item'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe', type=Path, default=NATIVE_APP / 'src/Release/orca-pod-integration.exe')
    parser.add_argument('--connections', type=Path, help='Optional connection file for a live test')
    parser.add_argument('--timeout', type=int, default=300)
    parser.add_argument('--demo-output', type=Path, default=ROOT / 'native/gui-test-output/four-printers-validated.3mf',
                        help='Where to copy the validated project after both runs pass.')
    parser.add_argument('--skip-live-dashboards', action='store_true',
                        help='Check project/routing/offline slicing without requiring live dashboard rendering.')
    parser.add_argument('--saved-project', type=Path,
                        help='Read and resave a copy of an existing four-printer test project, then reopen it again.')
    args = parser.parse_args()
    if args.connections is None:
        args.connections = ROOT / 'examples/loopback-connections.json'
        args.skip_live_dashboards = True
    output = ROOT / 'native/integration-runs' / datetime.now().strftime('%Y%m%d-%H%M%S-fleet')
    output.mkdir(parents=True)
    if args.skip_live_dashboards:
        (output / 'skip-live-dashboards').touch()
    if args.saved_project:
        shutil.copyfile(args.saved_project, output / 'four-printers.3mf')
    else:
        fixture(output / 'input.3mf')
    shutil.copyfile(ROOT / 'examples/fleet.json', output / 'fleet.json')
    shutil.copyfile(args.connections, output / 'connections.json')
    write_config(output / 'data/OrcaSlicer.conf', fleet=True)
    install_profiles(output / 'data')
    summary = {'status': 'running', 'directory': str(output), 'processes': {},
               'live_dashboard_checks': not args.skip_live_dashboards}
    if args.saved_project:
        summary['source_project_sha256'] = hashlib.sha256(args.saved_project.read_bytes()).hexdigest()
    print('Fleet artifacts: ' + str(output), flush=True)
    try:
        original_geometry = instance_transforms(output / 'four-printers.3mf') if args.saved_project else None
        modes = ('fleet-read', 'fleet-read') if args.saved_project else ('fleet-write', 'fleet-read')
        for index, mode in enumerate(modes):
            label = mode + ('-reopen' if args.saved_project and index else '')
            if args.saved_project and index:
                shutil.copyfile(output / 'four-printers-reopened.3mf', output / 'four-printers.3mf')
                (output / 'four-printers-reopened.3mf').unlink()
                (output / 'centauri-offline.gcode').unlink(missing_ok=True)
            env = dict(os.environ, ORCA_POD_TEST_DIR=str(output), ORCA_POD_TEST_MODE=mode)
            with (output / (label + '-process.log')).open('wb') as log:
                result = subprocess.run([str(args.exe), '--datadir', str(output / 'data')], env=env,
                                        stdout=log, stderr=subprocess.STDOUT, timeout=args.timeout)
            path = output / (mode + '-report.json')
            report = json.loads(path.read_text()) if path.exists() else {}
            summary['processes'][label] = {'exit_code': result.returncode, 'report': report}
            if args.saved_project and path.exists():
                shutil.copyfile(path, output / (label + '-saved-report.json'))
            if result.returncode or report.get('status') != 'passed':
                raise RuntimeError(mode + ': ' + report.get('error', 'no completed report'))
            print(f"{label}: {len(report['checks'])} checks passed", flush=True)
            if mode == 'fleet-write':
                original_geometry = instance_transforms(output / 'four-printers.3mf')
        summary['archive'] = inspect_project(output / 'four-printers.3mf')
        summary['reopened_archive'] = inspect_project(output / 'four-printers-reopened.3mf')
        reopened_geometry = instance_transforms(output / 'four-printers-reopened.3mf')
        assert len(original_geometry) == len(reopened_geometry)
        assert all(len(before) == len(after) and all(abs(a - b) <= 1e-5 for a, b in zip(before, after))
                   for before, after in zip(original_geometry, reopened_geometry)), 'Reopening moved or transformed a model instance'
        summary['instance_transforms_preserved'] = True
        if args.saved_project:
            assert hashlib.sha256(args.saved_project.read_bytes()).hexdigest() == summary['source_project_sha256']
        demo = args.demo_output
        demo.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(output / 'four-printers.3mf', demo)
        summary.update(status='passed', demo_project=str(demo))
    except Exception as error:
        summary.update(status='failed', error=str(error))
        print(str(error), flush=True)
    (output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    return 0 if summary['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
