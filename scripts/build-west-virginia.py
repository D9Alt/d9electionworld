"""Build West Virginia geography and population from its WorldBox source."""
import json
import pathlib
import runpy
import sys
import zlib

if __name__ == '__main__':
    world = json.loads(zlib.decompress(pathlib.Path(sys.argv[1]).read_bytes()))
    runpy.run_path(str(pathlib.Path(__file__).with_name('build-louisiana.py')), init_globals={
        'WORLD_NAME': 'WestVirginia', 'WORLD_ID': 'west-virginia',
        'LEANS_OVERRIDE': {city['name']: 50 for city in world['cities']},
        'REFERENCE': (.28, .42, .30, .78, .85, [{'note': 'Game affiliation assumptions, not official registration; run build-voting-references.py to install sourced voting proxies.'}]),
    })