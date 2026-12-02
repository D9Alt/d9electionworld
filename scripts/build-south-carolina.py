"""Generate South Carolina with unlimited presidential and gubernatorial service."""
import json
import pathlib
import runpy
import sys
import zlib

if __name__ == '__main__':
    world = json.loads(zlib.decompress(pathlib.Path(sys.argv[1]).read_bytes()))
    urban = {'Columbia': 30, 'Charleston': 38, 'North Charleston': 30, 'St Helena Island': 25, 'Bennetts Point': 40, 'Sumter': 40, 'Florence': 45, 'Rock Hill': 48, 'Clemson': 45, 'Beaufort': 48}
    runpy.run_path(str(pathlib.Path(__file__).with_name('build-louisiana.py')), init_globals={
        'WORLD_NAME': 'SouthCarolina', 'WORLD_ID': 'south-carolina', 'UNLIMITED_EXECUTIVES': True,
        'LEANS_OVERRIDE': {c['name']: urban.get(c['name'], 62) for c in world['cities']},
        'REFERENCE': (.30, .43, .27, .78, .85, [{'note': 'Assigned game affiliation estimates, not official South Carolina registration; affiliation is separate from voting preference.'}]),
    })