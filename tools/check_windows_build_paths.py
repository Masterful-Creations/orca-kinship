"""Check a staged Windows payload for personal build paths without printing them."""
from __future__ import annotations

import argparse
from pathlib import Path
import re


def contains_build_path(data: bytes, allowed: set[str], forbidden: list[str]) -> bool:
    # Compiler diagnostics can contain narrow paths, wide paths or escaped
    # Windows strings. Only allow a complete profile component, never a prefix.
    folded = data.lower()
    for encoding in ('utf-8', 'utf-16-le'):
        marker = ':/users/'.encode(encoding)
        slash = '/'.encode(encoding)
        raw = folded.replace('\\'.encode(encoding), slash).replace(slash + slash, slash)
        if any(path.lower().replace('\\', '/').encode(encoding) in raw for path in forbidden):
            return True
        start = 0
        while (index := raw.find(marker, start)) >= 0:
            start = index + len(marker)
            if not any(raw.startswith((name.lower() + '/').encode(encoding), start) for name in allowed):
                return True
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('payload', type=Path, help='Staging folder containing orca-kinship.exe')
    parser.add_argument('--allow-profile', action='append', default=[], help='Approved neutral build account name')
    parser.add_argument('--forbid', action='append', default=[], help='Additional literal workspace path to reject')
    args = parser.parse_args()
    if any(not re.fullmatch(r'[a-zA-Z0-9_.-]+', name) for name in args.allow_profile):
        parser.error('Use a profile folder name without a path')
    if not (args.payload / 'orca-kinship.exe').is_file() or not (args.payload / 'OrcaKinship.dll').is_file():
        parser.error('Expected the installed Kinship EXE and DLL in the payload folder')
    checked = flagged = 0
    for path in sorted(args.payload.rglob('*')):
        if path.is_symlink() or path.is_junction():
            raise ValueError('Unexpected link inside the payload')
        if path.is_file():
            checked += 1
            if contains_build_path(path.read_bytes(), set(args.allow_profile), args.forbid):
                print('Review', path.relative_to(args.payload))
                flagged += 1
    print(f'Checked {checked} files. Flagged {flagged} for path review.')
    return int(flagged != 0)


if __name__ == '__main__':
    raise SystemExit(main())
