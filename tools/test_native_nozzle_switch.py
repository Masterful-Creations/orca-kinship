"""Exercise X400 nozzle switching, file reopening and initial saved destinations."""
import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

from orca_build_paths import NATIVE_APP
from test_native_plates import write_config

ROOT = Path(__file__).resolve().parents[1]


def fixture(output, connections=0, explicit_host=False, startup_nozzle=False, custom_process=False, invalid_limits=False):
    output.mkdir(parents=True)
    shutil.copyfile(ROOT / "examples/two-plates.3mf", output / "input.3mf")
    config_path = output / "data/OrcaSlicer.conf"
    write_config(config_path)
    text = config_path.read_text(encoding="utf-8")
    config = json.loads(text[:text.rfind("}") + 1])
    config["presets"] = {"machine": "Test X400 0.4 nozzle"}
    if startup_nozzle:
        config["presets"]["machine"] = "Thinker X400 1.0 nozzle"
        process_name = "Compatible custom X400" if custom_process else "0.20mm Standard @Thinker X400"
        config["orca_presets"] = [{"machine": "Thinker X400 1.0 nozzle", "process": process_name}]
    config["app"].update(use_printer_agents=True, remember_print_action=True,
                         last_print_action="export_gcode")
    config["local_machines"] = {
        f"127.0.0.1:{19000 + i}": {
            "dev_name": f"Test X400 {i}", "dev_ip": f"http://127.0.0.1:{19000 + i}",
            "printer_type": "Thinker-X400", "printer_agent_id": "moonraker",
        } for i in range(connections)
    }
    if explicit_host:
        config["local_machines"]["saved-x400"] = config["local_machines"].pop("127.0.0.1:19000")
    text = json.dumps(config, indent="\t")
    config_path.write_text(text + "\n# MD5 checksum " + hashlib.md5(text.encode()).hexdigest().upper() + "\n", encoding="utf-8")
    machine = output / "data/user/default/machine/Thinker X400 1.0 nozzle.json"
    machine.parent.mkdir(parents=True)
    (machine.parent / "Test X400 0.4 nozzle.json").write_text(json.dumps({
        "from": "User", "inherits": "Thinker X400 0.4 nozzle",
        "name": "Test X400 0.4 nozzle", "printer_settings_id": "Test X400 0.4 nozzle",
        "print_host": "http://127.0.0.1:19000" if explicit_host else "",
        "printer_agent": "moonraker", "version": "2.5.3.0",
    }, indent=2), encoding="utf-8")
    machine.write_text(json.dumps({
        "from": "User", "inherits": "Thinker X400 0.4 nozzle",
        "name": "Thinker X400 1.0 nozzle", "printer_settings_id": "Thinker X400 1.0 nozzle",
        "nozzle_diameter": ["1"], "min_layer_height": ["0.8" if invalid_limits else "0.25"],
        "max_layer_height": ["0.75"], "version": "2.5.3.0",
        "print_host": "", "printer_agent": "moonraker",
    }, indent=2), encoding="utf-8")
    if custom_process:
        process = output / "data/user/default/process/Compatible custom X400.json"
        process.parent.mkdir(parents=True)
        process.write_text(json.dumps({
            "from": "User", "inherits": "0.20mm Standard @Thinker X400",
            "name": "Compatible custom X400", "print_settings_id": "Compatible custom X400",
            "layer_height": "0.28", "initial_layer_print_height": "0.3", "line_width": "0.95",
            "compatible_printers": ["Thinker X400 1.0 nozzle"], "compatible_printers_condition": "",
            "version": "2.5.3.0",
        }, indent=2), encoding="utf-8")


def run(exe, output, mode, expect_target=False):
    env = dict(os.environ, ORCA_POD_TEST_DIR=str(output), ORCA_POD_TEST_MODE=mode)
    with (output / (mode + ".log")).open("wb") as log:
        result = subprocess.run([str(exe), "--datadir", str(output / "data")],
                                env=env, stdout=log, stderr=subprocess.STDOUT, timeout=240)
    report = json.loads((output / (mode + "-report.json")).read_text())
    assert result.returncode == 0 and report["status"] == "passed", report.get("error", mode)
    if expect_target:
        assert any(check["check"] == "new project restores the saved printer without opening connection settings"
                   and check["passed"] for check in report["checks"]), "Startup did not restore the configured destination"
    print(f"{mode}: {len(report['checks'])} checks passed", flush=True)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, default=NATIVE_APP / "src/Release/orca-pod-integration.exe")
    parser.add_argument("--checks", choices=("all", "nozzles", "startup", "startup-nozzle", "save-process"), default="all")
    args = parser.parse_args()
    output = ROOT / "native/integration-runs" / ("nozzle-" + datetime.now().strftime("%Y%m%d-%H%M%S"))
    print(f"Regression artifacts: {output}", flush=True)
    summary = {"status": "running", "roles": {}}
    try:
        if args.checks in ("all", "save-process"):
            case = output / "save-process"
            fixture(case, startup_nozzle=True)
            scenario = {"role": "write"}
            (case / "scenario.json").write_text(json.dumps(scenario), encoding="utf-8")
            saved = run(args.exe, case, "save-nozzle-process")
            summary["roles"]["save-process-write"] = saved
            scenario.update(role="read", saved_profile=saved["saved_profile"])
            (case / "scenario.json").write_text(json.dumps(scenario), encoding="utf-8")
            summary["roles"]["save-process-read"] = run(args.exe, case, "save-nozzle-process")
        if args.checks in ("all", "startup-nozzle"):
            for count, custom in ((0, False), (1, False), (0, True)):
                case = output / f"startup-1mm-{count}-custom-{custom}"
                fixture(case, count, startup_nozzle=True, custom_process=custom)
                (case / "scenario.json").write_text(json.dumps({
                    "layer_height": 0.28 if custom else 0.5, "first_layer_height": 0.3,
                    "line_width": "0.95" if custom else "110%", "base_layer_height": 0.28 if custom else 0.2,
                    "connected": count == 1,
                }), encoding="utf-8")
                summary["roles"][case.name] = run(args.exe, case, "startup-nozzle")
            case = output / "startup-impossible-limits"
            fixture(case, startup_nozzle=True, invalid_limits=True)
            (case / "scenario.json").write_text(json.dumps({"invalid_limits": True}), encoding="utf-8")
            summary["roles"][case.name] = run(args.exe, case, "startup-nozzle")
        if args.checks in ("all", "nozzles"):
            fixture(output / "switching")
            for mode in ("nozzle-write", "nozzle-read"):
                summary["roles"][mode] = run(args.exe, output / "switching", mode)
        if args.checks in ("all", "startup"):
            for count in (0, 1, 2):
                case = output / f"connections-{count}"
                fixture(case, count)
                summary["roles"][f"startup-{count}"] = run(args.exe, case, "startup-target", expect_target=count == 1)
            case = output / "explicit-host"
            fixture(case, 1, explicit_host=True)
            summary["roles"]["startup-explicit-host"] = run(args.exe, case, "startup-target", expect_target=True)
        summary["status"] = "passed"
    except Exception as error:
        summary.update(status="failed", error=str(error))
    (output / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "roles"}, indent=2))
    return 0 if summary["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
