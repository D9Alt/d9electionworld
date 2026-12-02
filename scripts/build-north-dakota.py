"""Generate North Dakota from its WorldBox save; preferences are game estimates."""
import json
import pathlib
import runpy
import sys
import zlib

if __name__ == '__main__':
    world = json.loads(zlib.decompress(pathlib.Path(sys.argv[1]).read_bytes()))
    urban = {'Fargo': 42, 'Grand Forks': 48, 'West Fargo': 55, 'Bismarck': 62, 'Fort Yates': 25, 'Trenton': 70}
    runpy.run_path(str(pathlib.Path(__file__).with_name('build-louisiana.py')), init_globals={
        'WORLD_NAME': 'NorthDakota', 'WORLD_ID': 'north-dakota',
        'LEANS_OVERRIDE': {c['name']: urban.get(c['name'], 70) for c in world['cities']},
        'REFERENCE': (.22, .48, .30, .78, .85, [{'note': 'Assigned game affiliation estimates, not official North Dakota registration; affiliation is separate from voting preference.'}]),
    })