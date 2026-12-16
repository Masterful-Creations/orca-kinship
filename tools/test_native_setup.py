"""Verify isolated Neptune connections across app restart; optional read-only live checks."""
from __future__ import annotations

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import subprocess

from orca_build_paths import NATIVE_APP
from test_native_plates import ROOT, write_config


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe', type=Path, default=NATIVE_APP / 'src/Release/orca-pod-integration.exe')
    parser.add_argument('--live-host', help='Explicit trusted Moonraker host for read-only connected-state UI checks')
    parser.add_argument('--camera-test', action='store_true', help='Require an automatically rendered webcam frame on the supplied live host')
    parser.add_argument('--timeout', type=int, default=150)
    args = parser.parse_args()
    if args.camera_test and not args.live_host:
        parser.error('--camera-test requires --live-host')
    output = ROOT / 'native/integration-runs' / datetime.now().strftime('%Y%m%d-%H%M%S-setup')
    output.mkdir(parents=True)
    write_config(output / 'data/OrcaSlicer.conf', fleet=True)
    mode = 'connection-live' if args.live_host else 'connection-setup'
    if args.live_host:
        (output / 'connection-host.txt').write_text(args.live_host + '\n')
    env = dict(os.environ, ORCA_POD_TEST_DIR=str(output), ORCA_POD_TEST_MODE=mode)
    env.pop('ORCA_POD_TEST_RESTART', None)
    env.pop('ORCA_POD_TEST_CAMERA', None)
    if args.camera_test:
        env['ORCA_POD_TEST_CAMERA'] = '1'
    print('Setup artifacts: ' + str(output), flush=True)
    summary = {'status': 'running', 'directory': str(output)}
    try:
        with (output / 'process.log').open('wb') as log:
            with subprocess.Popen([str(args.exe), '--datadir', str(output / 'data')], env=env,
                                  stdout=log, stderr=subprocess.STDOUT) as process:
                summary['setup_pid'] = process.pid
                try:
                    process.wait(timeout=args.timeout)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
                    raise
                returncode = process.returncode
        report_path = output / 'connection-setup-report.json'
        report = json.loads(report_path.read_text(encoding='utf-8')) if report_path.exists() else {}
        summary.update(exit_code=returncode, report=report)
        if returncode or report.get('status') != 'passed':
            raise RuntimeError(report.get('error', 'No completed native setup report'))
        if not args.live_host:
            # Simulate upgrading settings made by a build that saved Moonraker
            # connections while retaining a factory Marlin dialect.
            legacy_paths = []
            for path in (output / 'data/user').rglob('*.json'):
                data = json.loads(path.read_text(encoding='utf-8-sig'))
                if data.get('name') in {'Elegoo Neptune 3 Max 0.4 nozzle - Copy', 'Neptune shared connection'}:
                    data['gcode_flavor'] = 'marlin'
                    factory = ROOT / 'native/orca/resources/profiles/Elegoo/machine/EN3SERIES/Elegoo Neptune 3 Pro 0.4 nozzle.json'
                    data['machine_start_gcode'] = json.loads(factory.read_text())['machine_start_gcode']
                    path.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
                    legacy_paths.append(path)
            if len(legacy_paths) != 2:
                raise RuntimeError('Missing saved profiles for firmware migration test')
            summary['legacy_firmware_profiles'] = [path.name for path in legacy_paths]
            env['ORCA_POD_TEST_RESTART'] = '1'
            with (output / 'restart-process.log').open('wb') as log:
                with subprocess.Popen([str(args.exe), '--datadir', str(output / 'data')], env=env,
                                      stdout=log, stderr=subprocess.STDOUT) as process:
                    summary['restart_pid'] = process.pid
                    try:
                        process.wait(timeout=args.timeout)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait()
                        raise
                    summary['restart_exit_code'] = process.returncode
            restart_path = output / 'connection-restart-report.json'
            restart = json.loads(restart_path.read_text(encoding='utf-8')) if restart_path.exists() else {}
            summary['restart_report'] = restart
            if summary['restart_exit_code'] or restart.get('status') != 'passed':
                raise RuntimeError(restart.get('error', 'No completed app-restart report'))
            for path in legacy_paths:
                if json.loads(path.read_text(encoding='utf-8-sig')).get('gcode_flavor') != 'klipper':
                    raise RuntimeError('Firmware migration was not persisted: ' + path.name)
                if ' E30 F400' in json.loads(path.read_text(encoding='utf-8-sig')).get('machine_start_gcode', ''):
                    raise RuntimeError('Purge migration was not persisted: ' + path.name)
            summary['firmware_migration_persisted'] = True
            print(str(len(restart['checks'])) + ' app-restart checks passed', flush=True)
        summary['status'] = 'passed'
        print(str(len(report['checks'])) + ' native setup checks passed', flush=True)
    except Exception as error:
        summary.update(status='failed', error=str(error))
        print(str(error), flush=True)
    (output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    return 0 if summary['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
