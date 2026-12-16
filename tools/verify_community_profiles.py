"""Check pinned original profile bytes and every displayed setting; never import them."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import urllib.request
import zipfile


ROOT = Path(__file__).resolve().parents[1]


def verify_record(record, artifact_bytes):
    """Verify an original-file reference without supplying missing settings."""
    parsed = {}
    for artifact in record['artifacts']:
        data = artifact_bytes[artifact['sha256']]
        if hashlib.sha256(data).hexdigest() != artifact['sha256']:
            raise ValueError('Original artifact hash mismatch: ' + artifact['path'])
        if len(data) != artifact['bytes']:
            raise ValueError('Original artifact size mismatch: ' + artifact['path'])
        if artifact.get('format') == 'zip_json':
            archive = zipfile.ZipFile(io.BytesIO(data))
            for member in artifact.get('archive_members', []):
                archive = zipfile.ZipFile(io.BytesIO(archive.read(member)))
            parsed[artifact['role']] = {
                member: json.loads(archive.read(member).decode('utf-8-sig'))
                for member in artifact['json_members']}
            continue
        text = data.decode('utf-8-sig')
        if artifact['path'].endswith('.json'):
            parsed[artifact['role']] = json.loads(text)
        elif artifact['path'].endswith('.ini'):
            values = {}
            for line in text.splitlines():
                if ' = ' in line and not line.lstrip().startswith('#'):
                    key, value = line.split(' = ', 1)
                    values[key] = value
            parsed[artifact['role']] = values
    for key, setting in record['source_settings'].items():
        original = parsed[setting['artifact_role']]
        if setting['format'] == 'json':
            for part in setting['pointer'].lstrip('/').split('/'):
                token = part.replace('~1', '/').replace('~0', '~')
                original = original[int(token)] if isinstance(original, list) else original[token]
        else:
            original = original[setting['key']]
        if original != setting['value']:
            raise ValueError('Displayed setting differs from original file: ' + record['id'] + ' / ' + key)
    return len(record['source_settings'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path, required=True,
                        help='Private cache directory; original files are not redistributed')
    parser.add_argument('--download', action='store_true', help='Fetch missing originals from pinned HTTPS URLs')
    args = parser.parse_args()
    catalog = json.loads((ROOT / 'orca_kinship/data/community_recommendations.json').read_text(encoding='utf-8'))
    args.cache.mkdir(parents=True, exist_ok=True)
    data = {}
    count = 0
    for record in catalog['recommendations']:
        for artifact in record['artifacts']:
            digest = artifact['sha256']
            if digest in data:
                continue
            path = args.cache / digest
            if not path.exists() and args.download:
                if not artifact['url'].startswith(('https://raw.githubusercontent.com/', 'https://drive.google.com/uc?')):
                    raise ValueError('Only recorded source-file download URLs may be fetched')
                request = urllib.request.Request(artifact['url'], headers={'User-Agent': 'Kinship-profile-evidence-review'})
                with urllib.request.urlopen(request, timeout=30) as response:
                    content = response.read()
                if hashlib.sha256(content).hexdigest() != digest:
                    raise ValueError('Downloaded original differs from recorded hash')
                path.write_bytes(content)
            data[digest] = path.read_bytes()
        settings = verify_record(record, data)
        count += settings
        print(record['id'] + ': verified ' + str(settings) + ' original settings')
    print(str(len(data)) + ' original files; ' + str(count) + ' displayed values verified; no settings imported')


if __name__ == '__main__':
    main()
