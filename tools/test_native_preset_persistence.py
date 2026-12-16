"""Verify real project close/reopen behavior using disposable profile and project copies."""
import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import zipfile
import xml.etree.ElementTree as ET

from orca_build_paths import NATIVE_APP, ORCA_BUILDS
from test_native_plates import write_config


def transforms(path):
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read('3D/3dmodel.model'))
    return sorted(tuple(map(float, item.get('transform', '1 0 0 0 1 0 0 0 1 0 0 0').split()))
                  for item in root.iter() if item.tag.endswith('}item'))


def contexts(path):
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read('Metadata/model_settings.config'))
    return [json.loads(item.get('value')) for plate in root.findall('plate')
            for item in plate.findall('metadata') if item.get('key') == 'orca_pod_printer_context']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe', type=Path, default=NATIVE_APP / 'src/Release/orca-pod-integration.exe')
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--profile-data', type=Path)
    parser.add_argument('--role', choices=['clean', 'write', 'read', 'unsaved', 'unsaved-switch'])
    parser.add_argument('--close-on-last', action='store_true', help='Close while viewing the last plate, including any saved override.')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    output = args.output or ORCA_BUILDS/'orca-kinship-persistence-runs'/datetime.now().strftime('%Y%m%d-%H%M%S')
    output.mkdir(parents=True, exist_ok=True)
    if not (output/'input.3mf').exists():
        shutil.copyfile(args.project, output/'input.3mf')
        write_config(output/'data/OrcaSlicer.conf', fleet=True)
        if args.profile_data:
            for folder in ('user', 'system'):
                if (args.profile_data/folder).exists():
                    shutil.copytree(args.profile_data/folder, output/'data'/folder)
    source_hash = hashlib.sha256(args.project.read_bytes()).hexdigest()
    print('Persistence artifacts: '+str(output), flush=True)
    summary = {'status': 'running', 'directory': str(output), 'roles': {}}
    startup = None
    if os.name == 'nt':
        startup = subprocess.STARTUPINFO()
        startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startup.wShowWindow = 1
    try:
        for role in ([args.role] if args.role else ['clean', 'write', 'read', 'unsaved', 'unsaved-switch']):
            (output/'scenario.json').write_text(json.dumps({'role': role, 'close_on_last': args.close_on_last}), encoding='utf-8')
            env = dict(os.environ, ORCA_POD_TEST_DIR=str(output), ORCA_POD_TEST_MODE='preset-persistence')
            with (output/(role+'-process.log')).open('wb') as log:
                result = subprocess.run([str(args.exe), '--datadir', str(output/'data')], env=env,
                                        startupinfo=startup, stdout=log, stderr=subprocess.STDOUT, timeout=180)
            report = json.loads((output/'preset-persistence-report.json').read_text(encoding='utf-8'))
            (output/(role+'-report.json')).write_text(json.dumps(report, indent=2), encoding='utf-8')
            summary['roles'][role] = report
            assert result.returncode == 0 and report['status'] == 'passed', report.get('error', role+' failed')
            print(role+': '+str(len(report['checks']))+' checks passed', flush=True)
        if (output/'saved.3mf').exists():
            before, after = transforms(args.project), transforms(output/'saved.3mf')
            assert len(before) == len(after)
            assert all(len(a) == len(b) and all(abs(x-y) <= 1e-5 for x,y in zip(a,b)) for a,b in zip(before,after)), 'Reopening moved model instances'
            old, saved = contexts(args.project), contexts(output/'saved.3mf')
            assert len(old) == len(saved)
            for original, current in zip(old, saved):
                for key in ('layer_height', 'sparse_infill_density', 'sparse_infill_pattern', 'support_style', 'support_speed', 'support_interface_speed'):
                    assert original['settings'][key] == current['settings'][key], 'Unexpected change to '+key
                # Use the input archive as the independent reference for explicit overrides.
                override = original.get('plate_overrides', {}).get('wall_loops')
                assert current.get('plate_overrides', {}).get('wall_loops') == override
                assert current['project_settings']['wall_loops'] == '4'
                assert current['settings']['wall_loops'] == (override if override is not None else '4')
            summary.update(instance_transforms_preserved=True, printer_specific_tuning_preserved=True)
        assert hashlib.sha256(args.project.read_bytes()).hexdigest() == source_hash
        summary.update(status='passed', original_project_unchanged=True)
    except Exception as error:
        summary.update(status='failed', error=str(error))
    (output/'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps({key:value for key,value in summary.items() if key != 'roles'}, indent=2))
    return 0 if summary['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
