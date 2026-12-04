"""Build Vermont from its uploaded WorldBox city zones and living residents."""
import json
import pathlib
import runpy
import sys
import zlib

if __name__ == '__main__':
    world = json.loads(zlib.decompress(pathlib.Path(sys.argv[1]).read_bytes()))
    runpy.run_path(str(pathlib.Path(__file__).with_name('build-louisiana.py')), init_globals={
        'WORLD_NAME': 'Vermont', 'WORLD_ID': 'vermont',
        'LEANS_OVERRIDE': {city['name']: 50 for city in world['cities']},
        'REFERENCE': (.28, .32, .40, .78, .85, [{'note': 'Vermont has no party registration; affiliation is a game estimate, not official rolls.'}]),
    })