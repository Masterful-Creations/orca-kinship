"""Slice the native cantilever fixture and verify exported/reopened wave Preview."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

from orca_build_paths import NATIVE_APP

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe', type=Path, default=NATIVE_APP / 'tests/libslic3r/Release/libslic3r_tests.exe')
    parser.add_argument('--output', type=Path, default=ROOT / 'outputs/wave-overhangs',
                        help='Artifact root; each run gets a separate subdirectory')
    args = parser.parse_args()
    if not args.exe.is_file():
        parser.error('Build the native libslic3r_tests target first')
    output_root = args.output.resolve()
    output = output_root / datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    output.mkdir(parents=True, exist_ok=True)
    command = [str(args.exe.resolve()), '[WaveOverhangs]', '--reporter', 'console']
    result = subprocess.run(command, cwd=args.exe.resolve().parent,
                            env=dict(os.environ, ORCA_WAVE_TEST_OUTPUT=str(output)),
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=240)
    (output / 'test.log').write_bytes(result.stdout)
    print(result.stdout.decode('utf-8', errors='replace'))
    report = {'status': 'failed' if result.returncode else 'passed', 'fixtures': []}
    for path in sorted(output.glob('cantilever-*.gcode')):
        data = path.read_bytes()
        role = ''
        wave_commands = 0
        for line in data.decode('utf-8').splitlines():
            if line.startswith(';TYPE:'):
                role = line[6:].strip()
            if role == 'Wave overhang' and re.match(r'^G[123]\s', line):
                extrusion = re.search(r'\bE([-+\d.eE]+)', line.split(';')[0])
                if extrusion and float(extrusion[1]) > 0:
                    wave_commands += 1
        report['fixtures'].append({'file': path.name, 'bytes': len(data),
                                   'sha256': hashlib.sha256(data).hexdigest(),
                                   'wave_extrusion_commands': wave_commands})
    (output / 'summary.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    latest = dict(report, run_directory=output.name)
    latest['fixtures'] = [dict(item, file=f"{output.name}/{item['file']}")
                          for item in report['fixtures']]
    (output_root / 'summary.json').write_text(json.dumps(latest, indent=2) + '\n', encoding='utf-8')
    print(f'Artifacts: {output}')
    return result.returncode


if __name__ == '__main__':
    raise SystemExit(main())
