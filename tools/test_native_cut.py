"""Exercise native Cut suggestions on disposable copies; never connect to a printer."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import time
import xml.etree.ElementTree as ET
import zipfile

from orca_build_paths import NATIVE_APP
from test_native_plates import ROOT, write_config

CORE = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
ET.register_namespace('', CORE)
ET.register_namespace('p', 'http://schemas.microsoft.com/3dmanufacturing/production/2015/06')


def fixture(destination: Path, model: Path | None):
    """Keep one model's geometry; omit saved settings, connections and sliced files."""
    source = model or ROOT / 'examples/two-plates.3mf'
    with zipfile.ZipFile(io.BytesIO(source.read_bytes())) as archive:
        for name in archive.namelist():
            if not name.endswith('.model'):
                continue
            document = ET.fromstring(archive.read(name))
            resources = document.find('{' + CORE + '}resources')
            mesh_object = next((obj for obj in resources if obj.find('{' + CORE + '}mesh') is not None), None)
            if mesh_object is not None:
                break
        else:
            raise ValueError('The input archive does not contain a mesh object.')
    for obj in list(resources):
        if obj is not mesh_object:
            resources.remove(obj)
    build = document.find('{' + CORE + '}build')
    if build is None:
        build = ET.SubElement(document, '{' + CORE + '}build')
    build.clear()
    ET.SubElement(build, '{' + CORE + '}item', {'objectid': mesh_object.get('id'), 'printable': '1'})
    # Independent tiny archive, without the autosave's external geometry references.
    with zipfile.ZipFile(ROOT / 'examples/two-plates.3mf') as template:
        with zipfile.ZipFile(destination, 'w', zipfile.ZIP_DEFLATED) as output:
            for name in ('[Content_Types].xml', '_rels/.rels'):
                output.writestr(name, template.read(name))
            output.writestr('3D/3dmodel.model', ET.tostring(document, encoding='utf-8', xml_declaration=True))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe', type=Path, default=NATIVE_APP / 'src/Release/orca-pod-integration.exe')
    parser.add_argument('--type', choices=('plug','dowel','snap','thread'), default='plug', help='Connector Type to exercise')
    parser.add_argument('--preview-region', nargs=4, type=float, help='Normalized cut-face image region for visible selected-marker checking')
    parser.add_argument('--min-visible-markers', type=int, default=1)
    parser.add_argument('--ui-clicks', action='store_true', help='Click the real Type and Suggest controls through in-process ImGui input')
    parser.add_argument('--interactions', action='store_true', help='Exercise selected layout regeneration across every Type')
    parser.add_argument('--plate15', action='store_true', help='Reproduce the 29-plate scene with the test model on plate 15')
    parser.add_argument('--threads', action='store_true', help='Check a threaded joint including Undo/Redo and save/reopen')
    parser.add_argument('--model', type=Path, help='Optional single-mesh 3MF or Orca autosave .model for preview-only checking')
    parser.add_argument('--timeout', type=int, default=300)
    parser.add_argument('--demo', action='store_true', help='Leave a verified connector preview open on a disposable copy')
    parser.add_argument('--show-cut', action='store_true', help='Cut a disposable copy and leave both halves open for inspection')
    args = parser.parse_args()
    args.threads = args.threads or args.type == 'thread'
    if args.show_cut:
        args.demo = True
    output = ROOT / 'native/integration-runs' / datetime.now().strftime('%Y%m%d-%H%M%S-cut')
    output.mkdir(parents=True)
    fixture(output / 'input.3mf', args.model)
    write_config(output / 'data/OrcaSlicer.conf', fleet=True)
    source_hash = hashlib.sha256(args.model.read_bytes()).hexdigest() if args.model else None
    summary = {'status': 'running', 'directory': str(output), 'processes': {}}
    print('Cut artifacts: ' + str(output), flush=True)
    try:
        modes = ('cut-show',) if args.show_cut else ('cut-demo',) if args.demo else (('cut-preview',) if args.model or args.interactions or args.ui_clicks else ('cut-write', 'cut-read'))
        for mode in modes:
            env = dict(os.environ, ORCA_POD_TEST_DIR=str(output), ORCA_POD_TEST_MODE=mode)
            env.pop('ORCA_POD_TEST_THREADS', None)
            env['ORCA_POD_TEST_CONNECTOR_TYPE'] = args.type
            if args.ui_clicks:
                env['ORCA_POD_TEST_CONNECTOR_UI_CLICKS'] = '1'
            if args.interactions:
                env['ORCA_POD_TEST_CONNECTOR_INTERACTIONS'] = '1'
            if args.plate15:
                env['ORCA_POD_TEST_PLATE15'] = '1'
            if args.threads:
                env['ORCA_POD_TEST_THREADS'] = '1'
            report_path = output / (mode + '-report.json')
            with (output / (mode + '-process.log')).open('wb') as log:
                command = [str(args.exe), '--datadir', str(output / 'data')]
                if args.demo:
                    process = subprocess.Popen(command, env=env, stdout=log, stderr=subprocess.STDOUT)
                    deadline = time.monotonic() + args.timeout
                    while time.monotonic() < deadline:
                        try:
                            status = json.loads(report_path.read_text(encoding='utf-8')).get('status')
                        except (FileNotFoundError, json.JSONDecodeError):
                            status = None
                        if status in ('passed', 'failed') or process.poll() is not None:
                            break
                        time.sleep(0.5)
                    else:
                        process.terminate()
                        process.wait(timeout=15)
                        raise RuntimeError('Preview did not become ready before the timeout.')
                    return_code = process.poll() or 0
                    summary['preview_process_id'] = process.pid
                else:
                    result = subprocess.run(command, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=args.timeout)
                    return_code = result.returncode
            report = json.loads(report_path.read_text(encoding='utf-8')) if report_path.exists() else {}
            summary['processes'][mode] = {'exit_code': return_code, 'report': report}
            if return_code or report.get('status') != 'passed':
                raise RuntimeError(mode + ': ' + report.get('error', 'no completed report'))
            if mode == 'cut-write':
                # Check before reopening. The next process may replace invalid
                # preferences with defaults and still pass its geometry tests.
                saved = (output / 'data/OrcaSlicer.conf').read_text(encoding='utf-8')
                config, _ = json.JSONDecoder().raw_decode(saved.lstrip())
                for preset in config.get('orca_presets', []):
                    name = preset.get('machine')
                    if not isinstance(name, str) or not name.strip():
                        raise RuntimeError('Cut saved printer settings without a machine name')
            if mode == 'cut-read':
                for log in (output / 'data/log').glob('*.log*'):
                    if b'parse app config "' in log.read_bytes():
                        raise RuntimeError('Configuration parse error during cut restart')
            print(f"{mode}: {len(report['checks'])} checks passed", flush=True)
        if args.preview_region:
            from check_native_connector_preview import inspect_preview
            visibility = inspect_preview(output / 'tapered-pegs.png', args.preview_region, args.min_visible_markers)
            (output / 'visibility-check.json').write_text(json.dumps(visibility, indent=2))
            summary['visibility'] = visibility
            if not visibility['passed']:
                raise RuntimeError('The rendered cut face does not show the expected selected connector markers.')
        if args.model:
            assert hashlib.sha256(args.model.read_bytes()).hexdigest() == source_hash
            summary['source_unchanged'] = True
        summary['status'] = 'passed'
    except Exception as error:
        summary.update(status='failed', error=str(error))
        print(str(error), flush=True)
    (output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    return 0 if summary['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
