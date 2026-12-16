"""Windows build locations shared by packaging and native test launchers."""
from pathlib import Path

ORCA_BUILDS = Path.home() / 'Documents' / 'OrcaBuilds'
NATIVE_APP = ORCA_BUILDS / 'opbuild' / 'app'
