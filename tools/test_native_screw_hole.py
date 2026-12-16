"""Build and run the screw-hole geometry checks independently of the GUI."""
from __future__ import annotations

import argparse
from pathlib import Path
import subprocess

from orca_build_paths import ORCA_BUILDS

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cmake', default='cmake')
    args = parser.parse_args()
    work = ORCA_BUILDS / 'opbuild/screw-hole-geometry'
    work.mkdir(parents=True, exist_ok=True)
    (work / 'CMakeLists.txt').write_text(
        'cmake_minimum_required(VERSION 3.20)\n'
        'project(ScrewHoleChecks LANGUAGES CXX)\n'
        'set(CMAKE_CXX_STANDARD 17)\n'
        f'add_executable(screw_hole_checks "{ROOT.as_posix()}/native/context-tests/screw_hole_geometry.cpp")\n'
        f'target_include_directories(screw_hole_checks PRIVATE "{ROOT.as_posix()}/native/orca/src" "{ROOT.as_posix()}/native/orca/deps_src")\n', encoding='utf-8')
    subprocess.run([args.cmake, '-S', str(work), '-B', str(work / 'build')], check=True)
    subprocess.run([args.cmake, '--build', str(work / 'build'), '--config', 'Release'], check=True)
    executable = work / 'build/Release/screw_hole_checks.exe'
    if not executable.exists():
        executable = work / 'build/screw_hole_checks'
    subprocess.run([str(executable)], check=True)


if __name__ == '__main__':
    main()
