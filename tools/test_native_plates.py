"""Run real native plate controllers in two isolated Orca processes, without UI input."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile

from orca_build_paths import NATIVE_APP

ROOT = Path(__file__).resolve().parents[1]


def write_config(path: Path, fleet: bool = False) -> None:
    config = {
        "header": "OrcaSlicer 2.5.2",
        "app": {"single_instance": False, "associate_3mf": False,
                "associate_stl": False, "associate_step": False,
                "auto_slice_after_change": False, "default_page": "1"},
        "firstguide": {"finish": True},
        "models": [
            {"model": "Thinker X400", "nozzle_diameter": "0.4", "vendor": "Eryone"},
            {"model": "Snapmaker U1", "nozzle_diameter": "0.4", "vendor": "Snapmaker"},
        ],
        "filaments": ["Generic PLA @System", "Snapmaker PLA @U1"],
    }
    if fleet:
        config['models'].extend([
            {'model': 'Elegoo Centauri Carbon', 'nozzle_diameter': '0.4', 'vendor': 'Elegoo'},
            {'model': 'Elegoo Neptune 3 Max', 'nozzle_diameter': '0.4', 'vendor': 'Elegoo'},
        ])
        config['app']['use_printer_agents'] = True
        config['presets'] = {'printer': 'Thinker X400 0.4 nozzle'}
    text = json.dumps(config, indent="\t")
    # Orca's Boost MD5 emits the four numeric digest words as hex.
    digest = hashlib.md5(text.encode()).digest()
    checksum = "".join(f"{word:08X}" for word in struct.unpack(">4I", digest))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text + "\n# MD5 checksum " + checksum + "\n", encoding="utf-8", newline="\n")


def inspect_archive(path: Path) -> list[dict]:
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read("Metadata/model_settings.config"))
    contexts = []
    for plate in root.findall("plate"):
        value = next((m.get("value") for m in plate.findall("metadata")
                      if m.get("key") == "orca_pod_printer_context"), None)
        if value is None:
            raise AssertionError("A saved plate has no printer context")
        contexts.append(json.loads(value))
    assert len(contexts) == 2, "Expected two saved printer contexts"
    for context, model, nozzles, layer in zip(contexts, ("Thinker X400", "Snapmaker U1"), (1, 4), ("0.28", "0.16")):
        settings = context["settings"]
        assert context["version"] in (1, 2, 3)
        if context["version"] == 3:
            assert "baseline" in context and "plate_overrides" in context and "project_settings" in context
            assert context["project_settings"]["wall_loops"] == "4"
            assert settings["wall_loops"] == ("4" if model == "Thinker X400" else "6")
        assert settings["printer_model"] == model
        assert len(settings["nozzle_diameter"].split(",")) == nozzles
        assert abs(float(settings["layer_height"]) - float(layer)) < 1e-6
    return [{"printer": c["settings"]["printer_model"],
             "layer_height": c["settings"]["layer_height"],
             "nozzle_diameter": c["settings"]["nozzle_diameter"],
             "printable_area": c["settings"]["printable_area"]} for c in contexts]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, default=NATIVE_APP / "src/Release/orca-pod-integration.exe")
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--connections", type=Path, help="Private local X400/U1 connection records")
    parser.add_argument("--dispatch-test", action="store_true", help="Test busy-printer guards and uploads against a loopback mock")
    parser.add_argument("--upload-u1", action="store_true", help="Upload the sliced U1 plate without starting it; X400 stays read-only")
    parser.add_argument("--camera-test", action="store_true", help="Test native U1 webcam discovery and viewing without print commands")
    parser.add_argument("--follow-test", action="store_true", help="Test Device, web and camera following X400/U1 plates without print commands")
    args = parser.parse_args()
    if not args.exe.is_file():
        parser.error("Build Orca with ORCA_POD_INTEGRATION_TESTS=ON first")
    output = ROOT / "native/integration-runs" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    output.mkdir(parents=True)
    shutil.copyfile(ROOT / "examples/two-plates.3mf", output / "input.3mf")
    write_config(output / "data/OrcaSlicer.conf")
    if args.camera_test or args.follow_test:
        config_path = output / 'data/OrcaSlicer.conf'
        config_text = config_path.read_text()
        config = json.loads(config_text[:config_text.rfind('}') + 1])
        config['app']['use_printer_agents'] = True
        text = json.dumps(config, indent='\t')
        checksum = hashlib.md5(text.encode()).hexdigest().upper()
        config_path.write_text(text + '\n# MD5 checksum ' + checksum + '\n', encoding='utf-8')
        shutil.copyfile(ROOT / 'native/gui-test-output/x400-u1-send-demo.3mf', output / 'x400-u1.3mf')
    summary = {"status": "running", "directory": str(output), "processes": {}}
    mock = None
    if args.dispatch_test:
        from native_dispatch_mock import DispatchMock
        mock = DispatchMock()
        mock.slow_release = output / 'release-queue-upload'
        connections = mock.connections()
        (output / 'mock-transport').touch()
    elif args.connections:
        connections = json.loads(args.connections.read_text())
    else:
        connections = None
    if args.upload_u1 and not connections:
        parser.error('--upload-u1 requires --connections')
    if args.camera_test and (not args.connections or args.dispatch_test or args.upload_u1):
        parser.error('--camera-test requires --connections and cannot be combined with dispatch or upload')
    if args.follow_test and (not args.connections or args.camera_test or args.dispatch_test or args.upload_u1):
        parser.error('--follow-test requires --connections and cannot be combined with camera, dispatch or upload')
    if connections:
        (output / 'connections.json').write_text(json.dumps(connections))
    print(f"Test artifacts: {output}", flush=True)
    try:
        modes = ('follow',) if args.follow_test else (('camera',) if args.camera_test else (('write', 'read', 'dispatch') if args.dispatch_test or args.upload_u1 else ('write', 'read')))
        for mode in modes:
            env = dict(os.environ, ORCA_POD_TEST_DIR=str(output), ORCA_POD_TEST_MODE=mode)
            with (output / f"{mode}-process.log").open("wb") as log:
                result = subprocess.run([str(args.exe), "--datadir", str(output / "data")],
                                        env=env, stdout=log, stderr=subprocess.STDOUT, timeout=args.timeout)
            report_path = output / f"{mode}-report.json"
            report = json.loads(report_path.read_text()) if report_path.exists() else {}
            summary["processes"][mode] = {"exit_code": result.returncode, "report": report}
            if result.returncode or report.get("status") != "passed":
                raise RuntimeError(f"{mode} failed: {report.get('error', 'no completed report')}")
            print(f"{mode}: {len(report['checks'])} checks passed", flush=True)
            if mode == "write":
                summary["archive"] = inspect_archive(output / "x400-u1.3mf")
        summary["status"] = "passed"
        if args.camera_test or args.follow_test:
            (output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
            return 0
        if mock:
            summary['transport'] = mock.verify()
            mock.close()
            mock = None
            (output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
            return 0
        demo = ROOT / ('native/gui-test-output/x400-u1-send-demo.3mf' if args.connections else 'native/gui-test-output/x400-u1-validated.3mf')
        demo.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(output / "x400-u1.3mf", demo)
        demo_config = ROOT / ('native/dispatch-demo-data/OrcaSlicer.conf' if args.connections else 'native/clean-demo-data/OrcaSlicer.conf')
        if not demo_config.exists():
            write_config(demo_config)
        summary["demo_project"] = str(demo)
    except (Exception, KeyboardInterrupt) as error:
        summary["status"] = "failed"
        summary["error"] = str(error)
        print(str(error), file=sys.stderr)
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    if mock:
        (output / 'transport-events.json').write_text(json.dumps(mock.events, indent=2))
        mock.close()
    return 0 if summary["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
