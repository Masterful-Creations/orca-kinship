"""Check blank startup and explicit opens with slow/unavailable recent files."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

from test_native_plates import ROOT, write_config


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe', type=Path, required=True)
    args = parser.parse_args()
    output = ROOT / 'native/integration-runs' / datetime.now().strftime('%Y%m%d-%H%M%S-startup')
    output.mkdir(parents=True)
    results = []
    for mode in ['startup', 'startup-open']:
        work = output / mode
        config_path = work / 'data/OrcaSlicer.conf'
        write_config(config_path)
        source = config_path.read_text(encoding='utf-8')
        config = json.loads(source[:source.rfind('}') + 1])
        project = work / 'user selected project.3mf'
        shutil.copyfile(ROOT / 'examples/two-plates.3mf', project)
        config['recent_projects'] = {
            '001': str(project),
            '002': str(work / 'missing-project.3mf'),
            '003': r'N:\unavailable-kinship-test\recent-project.3mf',
            '004': r'\\kinship-unavailable.invalid\share\recent-project.3mf',
        }
        text = json.dumps(config, indent='\t')
        checksum = hashlib.md5(text.encode()).hexdigest().upper()
        config_path.write_text(text + '\n# MD5 checksum ' + checksum + '\n', encoding='utf-8')
        command = [str(args.exe), '--datadir', str(work / 'data')]
        if mode == 'startup-open':
            command.append(str(project))
        environment = dict(os.environ, ORCA_POD_TEST_DIR=str(work), ORCA_POD_TEST_MODE=mode)
        start = time.monotonic()
        with (work / 'process.log').open('wb') as log:
            run = subprocess.run(command, env=environment, stdout=log, stderr=subprocess.STDOUT, timeout=45)
        elapsed = time.monotonic() - start
        report = json.loads((work / (mode + '-report.json')).read_text(encoding='utf-8'))
        assert run.returncode == 0 and report['status'] == 'passed', report
        assert elapsed < 25, f'{mode} startup exceeded its 25-second bound: {elapsed:.1f}s'
        assert not (work / 'connections.json').exists()
        results.append(dict(mode=mode, seconds=round(elapsed, 2), checks=report['checks']))
        print(f'{mode}: passed in {elapsed:.2f}s', flush=True)
    summary = dict(status='passed', cases=results, physical_printer_connections=0)
    (output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print(output / 'summary.json')


if __name__ == '__main__':
    main()
