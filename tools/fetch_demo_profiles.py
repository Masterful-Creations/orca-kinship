"""Fetch and flatten stock profiles from the installed Orca source revision."""
import json
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
REVISION = 'eef7710c'

def get(url):
    with urlopen(Request(url, headers={'User-Agent': 'Orca-Kinship'}), timeout=45) as response:
        return json.load(response)

def main():
    tree = get(f'https://api.github.com/repos/OrcaSlicer/OrcaSlicer/git/trees/{REVISION}?recursive=1')
    paths = [item['path'] for item in tree['tree'] if item['path'].startswith('resources/profiles/') and item['path'].endswith('.json')]
    cache = {}
    def resolve(path, chain=()):
        if path in chain:
            raise ValueError('Profile inheritance cycle: ' + path)
        if path in cache:
            return dict(cache[path])
        d = get(f'https://raw.githubusercontent.com/OrcaSlicer/OrcaSlicer/{REVISION}/' + quote(path))
        def locate(name):
            matches = [p for p in paths if p.endswith('/' + name + '.json')]
            same = [p for p in matches if p.split('/')[2] == path.split('/')[2]]
            library = [p for p in matches if '/OrcaFilamentLibrary/' in p]
            for group in [same, library, matches]:
                if len(group) == 1:
                    return group[0]
            raise ValueError(f'Ambiguous or missing parent {name}: {matches}')
        result = {}
        if d.get('inherits'):
            result.update(resolve(locate(d['inherits']), (*chain, path)))
        for name in d.get('include', d.get('includes', [])):
            result.update(resolve(locate(name), (*chain, path)))
        result.update(d)
        cache[path] = result
        return dict(result)
    dest = ROOT / 'examples/profiles'
    dest.mkdir(parents=True, exist_ok=True)
    names = ['Thinker X400 0.4 nozzle', '0.20mm Standard @Thinker X400', 'Snapmaker U1 (0.4 nozzle)', '0.20 Standard @Snapmaker U1 (0.4 nozzle)', 'Generic PLA @System', 'Snapmaker PLA @U1', 'Elegoo Centauri Carbon 0.4 nozzle', '0.20mm Standard @Elegoo CC 0.4 nozzle']
    provenance = []
    for name in names:
        matches = [p for p in paths if p.endswith('/' + name + '.json')]
        if len(matches) != 1:
            raise ValueError((name, matches))
        path = matches[0]
        d = resolve(path)
        for key in ['include', 'includes', 'setting_id', 'instantiation']:
            d.pop(key, None)
        d['inherits'] = ''
        d['from'] = 'User'
        (dest / (name + '.json')).write_text(json.dumps(d, indent=2), encoding='utf-8')
        provenance.append({'name': name, 'source': path, 'revision': REVISION})
        print('Resolved', name, len(d), 'fields', flush=True)
    (dest / 'provenance.json').write_text(json.dumps(provenance, indent=2), encoding='utf-8')

if __name__ == '__main__':
    main()
