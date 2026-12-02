"""Generate Kansas from its WorldBox save; preferences are game estimates."""
import json
import pathlib
import runpy
import sys
import zlib

if __name__ == '__main__':
    world = json.loads(zlib.decompress(pathlib.Path(sys.argv[1]).read_bytes()))
    urban = {'Lawrence': 25, 'Kansas City': 32, 'Overland Park': 42, 'Topeka': 45, 'Wichita': 52, 'Manhattan': 42, 'Garden City': 55, 'Liberal': 58}
    runpy.run_path(str(pathlib.Path(__file__).with_name('build-louisiana.py')), init_globals={
        'WORLD_NAME': 'Kansas', 'WORLD_ID': 'kansas',
        'LEANS_OVERRIDE': {c['name']: urban.get(c['name'], 68) for c in world['cities']},
        'REFERENCE': (.26, .45, .29, .78, .85, [{'note': 'Assigned Kansas game affiliation estimates, not official registration; affiliation is separate from voting preference.'}]),
    })