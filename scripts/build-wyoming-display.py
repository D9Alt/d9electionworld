"""Rectangular display cartogram; original WorldBox zones and saves are unchanged."""
from collections import deque, defaultdict
import importlib.util
import json
from pathlib import Path
import sys
import zlib

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/'scripts/data/wyoming-zones.json'
spec = importlib.util.spec_from_file_location('worldbox_geometry', ROOT/'scripts/worldbox-assets.py')
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)


def rectangularize(source):
    width, height = source['width'], source['height']
    owners = {}
    for city, cells in sorted(source['cities'].items()):
        for x, y in sorted(cells):
            if (x, y) in owners:
                raise ValueError('Overlapping original zones')
            owners[x, y] = city
    queue = deque(sorted(owners, key=lambda cell: (owners[cell], cell)))
    while queue:
        x, y = queue.popleft()
        for nx, ny in [(x-1, y), (x, y-1), (x, y+1), (x+1, y)]:
            if 0 <= nx < width and 0 <= ny < height and (nx, ny) not in owners:
                owners[nx, ny] = owners[x, y]
                queue.append((nx, ny))
    if len(owners) != width*height:
        raise ValueError('Rectangular display has gaps')
    return owners


def build(upload=None):
    if upload:
        world = json.loads(zlib.decompress(Path(upload).read_bytes()))
        zones = [z for c in world['cities'] for z in c['zones']]
        width = max(z.get('x', 0) for z in zones)+1
        height = max(z.get('y', 0) for z in zones)+1
        source = {'width': width, 'height': height,
                  'cities': {c['name']: [[z.get('x', 0), height-1-z.get('y', 0)] for z in c['zones']] for c in world['cities']}}
        SOURCE.write_text(json.dumps(source, separators=(',', ':')))
    source = json.loads(SOURCE.read_text())
    owners = rectangularize(source)
    cells = defaultdict(set)
    for cell, city in owners.items():
        cells[city].add(cell)
    paths = {}
    for city, area in sorted(cells.items()):
        cx = sum(x+.5 for x, y in area)/len(area)
        cy = sum(y+.5 for x, y in area)/len(area)
        x, y = min(area, key=lambda cell: ((cell[0]+.5-cx)**2+(cell[1]+.5-cy)**2, cell))
        paths[city] = {'d': shared.boundary(area), 'cx': x+.5, 'cy': y+.5}
    metadata = {'width': source['width'], 'height': source['height'], 'cells': len(owners)}
    (ROOT/'src/lib/wyoming-display-geo.ts').write_text('// Generated rectangular display cartogram; original saved geography unchanged.\nexport const CITY_PATHS = '+json.dumps(paths)+';\nexport const COVERAGE = '+json.dumps(metadata)+';\n')
    print('Wyoming rectangular display:', metadata, len(paths), 'unchanged city identities')


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else None)