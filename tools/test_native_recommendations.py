"""Compare real project suggestions through Kinship's native slicer, without dispatch."""
import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

from orca_build_paths import ORCA_BUILDS
from test_native_plates import write_config


def gcode_statistics(path, setting_keys=()):
    keys = {
        'estimated printing time (normal mode)': 'estimated_print_time',
        'total filament used [g]': 'filament_g',
        'layer_height': 'layer_height',
        'printer_model': 'printer_model',
    }
    keys.update({key: key for key in setting_keys})
    result = {}
    with Path(path).open(encoding='utf-8', errors='replace') as stream:
        for line in stream:
            if line.startswith('; total layer number:'):
                result['layers'] = int(line.split(':', 1)[1])
            if not line.startswith('; ') or ' = ' not in line:
                continue
            key, _, value = line[2:].partition(' = ')
            if key in keys:
                result[keys[key]] = value.strip()
    result['filament_g'] = float(result['filament_g'])
    result['layer_height'] = float(result['layer_height'])
    units = {'d': 86400, 'h': 3600, 'm': 60, 's': 1}
    result['estimated_print_seconds'] = sum(int(n) * units[u] for n, u in
                                          re.findall(r'(\d+)\s*([dhms])', result['estimated_print_time']))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe', type=Path, required=True)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--goal', choices=['freestanding', 'wearable', 'miniature', 'functional', 'prototype'])
    parser.add_argument('--priority', choices=['balance', 'finish', 'strength', 'material', 'speed'], default='balance')
    parser.add_argument("--catalog-only", action="store_true", help="Validate all five project catalogs without slicing")
    args = parser.parse_args()
    if args.catalog_only and not args.goal:
        parser.error("--catalog-only requires --goal")
    output = ORCA_BUILDS / 'orca-kinship-recommendation-runs' / datetime.now().strftime('%Y%m%d-%H%M%S')
    output.mkdir(parents=True)
    original_hash = hashlib.sha256(args.project.read_bytes()).hexdigest()
    shutil.copyfile(args.project, output / 'input.3mf')
    write_config(output / 'data/OrcaSlicer.conf', fleet=True)
    if args.goal:
        (output / 'goal.json').write_text(json.dumps({'type': args.goal, 'priority': args.priority, 'preserve_wall_and_infill': True, 'catalog_only': args.catalog_only}))
    print(str(output), flush=True)
    environment = dict(os.environ, ORCA_POD_TEST_DIR=str(output), ORCA_POD_TEST_MODE='fleet-recommendations')
    with (output / 'process.log').open('wb') as log:
        process = subprocess.run([str(args.exe), '--datadir', str(output / 'data')], env=environment,
                                 stdout=log, stderr=subprocess.STDOUT, timeout=1200)
    report_path = output / 'fleet-recommendations-report.json'
    report = json.loads(report_path.read_text()) if report_path.exists() else {}
    if process.returncode or report.get('status') != 'passed':
        raise RuntimeError(report.get('error', f'Native test exited {process.returncode}; see {output}'))
    if not args.catalog_only and args.goal == 'freestanding' and args.priority == 'balance':
        assert {case['id'] for case in report['cases']} == {'current'}
    for case in report.get('cases', []):
        case['statistics'] = gcode_statistics(case['gcode'], case.get('changes', {}))
        assert abs(case['statistics']['layer_height'] - case['layer_height']) < 1e-6
        assert case['statistics']['printer_model'] == report['printer']
        for key, value in case.get('changes', {}).items():
            assert str(case['statistics'][key]) == value, (key, case['statistics'][key], value)
    assert hashlib.sha256(args.project.read_bytes()).hexdigest() == original_hash
    report.update(source_sha256=original_hash, source_unchanged=True, printer_dispatches=0,
                  goal={'type': args.goal, 'priority': args.priority, 'preserve_wall_and_infill': True})
    (output / 'comparison.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'printer': report['printer'], 'plate_count': report['plate_count'],
                      'checks_passed': len(report['checks']), 'catalog_types': list(report.get('catalog', {})),
                      'cases': [{k: case.get(k) for k in ('id', 'changes', 'statistics')}
                                for case in report.get('cases', [])]}, indent=2), flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
