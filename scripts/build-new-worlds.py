"""Build Michigan, Georgia and Southern California from their WorldBox saves.

Usage: python scripts/build-new-worlds.py <world-id> <save.wbox>
"""
import json
import pathlib
import runpy
import sys
import zlib

WORLDS = {
    'maryland': ('Maryland', (.30,.30,.40,.78,.85,[{'note': 'Fictional affiliation assumptions, no election data.'}])),
    'mississippi': ('Mississippi', (.30,.30,.40,.78,.85,[{'note': 'Fictional affiliation assumptions, no election data.'}])),
    'oregon': ('Oregon', (.30,.30,.40,.78,.85,[{'note': 'Fictional affiliation assumptions, no election data.'}])),
    'new-hampshire': ('NewHampshire', (.30,.30,.40,.78,.85,[{'note': 'Fictional affiliation assumptions, no election data.'}])),
    'michigan': ('Michigan', (.30, .30, .40, .78, .85, [{'note': 'Michigan has no party registration; affiliation is a game estimate, not official rolls.'}])),
    'georgia': ('Georgia', (.32, .36, .32, .78, .85, [{'note': 'Georgia has no party registration; affiliation is a game estimate, not official rolls.'}])),
    'southern-california': ('SouthernCalifornia', (.46, .25, .29, .78, .85, [{'note': 'Assigned California game affiliation assumptions, not official city rolls. Local affiliation and voting preferences are separately estimated.'}])),
}

if __name__ == '__main__':
    world_id, upload = sys.argv[1], sys.argv[2]
    name, reference = WORLDS[world_id]
    world = json.loads(zlib.decompress(pathlib.Path(upload).read_bytes()))
    sys.argv = [sys.argv[0], upload]
    runpy.run_path(str(pathlib.Path(__file__).with_name('build-louisiana.py')), init_globals={
        'WORLD_NAME': name, 'WORLD_ID': world_id,
        'LEANS_OVERRIDE': {city['name']: 50 for city in world['cities']}, 'REFERENCE': reference})