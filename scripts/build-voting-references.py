"""Build multi-year city voting baselines from committed sourced observations.

Usage: python scripts/build-voting-references.py [observations.json.gz]
Compile observations first with scripts/voting-baselines.py when updating sources.
Equal weight per available year, not turnout; never fabricate missing years.
"""
import collections
import csv
import gzip
import importlib.util
import json
import pathlib
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[1]
RESULTS_URL = 'https://github.com/tonmcg/US_County_Level_Election_Results_08-24/blob/master/2024_US_County_Level_Presidential_Results.csv'
GEO_URL = 'https://github.com/kelvins/US-Cities-Database/blob/main/csv/us_cities.csv'
WORLDS = {'indiana': ('Indiana', 'Indiana_Simulator'), 'texas': ('Texas', 'Texas_Simulator_Full'),
          'pennsylvania': ('Pennsylvania', 'Pennsylvania_Simulator'), 'louisiana': ('Louisiana', 'Louisiana_Simulator'),
          'alaska': ('Alaska', 'Alaska_Simulator'), 'florida': ('Florida', 'Florida_Simulator'),
          'arizona': ('Arizona', 'Arizona_Simulator'), 'central-california': ('California', 'CentralCalifornia_Simulator'),
          'colorado': ('Colorado', 'Colorado_Simulator'), 'north-dakota': ('North Dakota', 'NorthDakota_Simulator'),
          'kansas': ('Kansas', 'Kansas_Simulator'), 'south-carolina': ('South Carolina', 'SouthCarolina_Simulator'),
          'tennessee': ('Tennessee', 'Tennessee_Simulator'), 'west-virginia': ('West Virginia', 'WestVirginia_Simulator'),
          'wyoming': ('Wyoming', 'Wyoming_Simulator'), 'maine': ('Maine', 'Maine_Simulator'),
          'new-jersey': ('New Jersey', 'NewJersey_Simulator'), 'vermont': ('Vermont', 'Vermont_Simulator'),
          'michigan': ('Michigan', 'Michigan_Simulator'), 'georgia': ('Georgia', 'Georgia_Simulator'),
          'southern-california': ('California', 'SouthernCalifornia_Simulator')}
# Transparent spelling corrections and known county assignments; no fuzzy matching.
ALIASES = {'pennsylvania': {'Wilkes-Barre': 'Wilkes Barre', 'St. Marys': 'Saint Marys'},
           'colorado': {'Cañon City': 'Canon City'}, 'kansas': {'Atchinson': 'Atchison'},
           'south-carolina': {'St Helena Island': 'Saint Helena Island'},
           'michigan': {'Sault Ste. Marie': 'Sault Sainte Marie'}, 'georgia': {'St. Marys': 'Saint Marys'}}
COUNTIES = {'florida': {'Ferry Pass': 'Escambia', 'Wright': 'Okaloosa', 'Miramar': 'Broward'},
            'colorado': {'Thornton': 'Adams', 'Cimarron Hills': 'El Paso'},
            'arizona': {'Havasupai': 'Coconino', 'Grand Canyon Village': 'Coconino'},
            'south-carolina': {'Gardens Corner': 'Beaufort', 'Bennetts Point': 'Colleton',
                               'Edisto Beach': 'Colleton', 'Seabrook Island': 'Charleston'}}


def normalized(value):
    return unicodedata.normalize('NFKD', value).encode('ascii', 'ignore').decode().casefold().strip()


def baseline(row):
    observations = row['observations']
    if not observations:
        raise ValueError('A baseline requires sourced observations')
    years = sorted({r['year'] for r in observations})
    if len(years) != len(observations):
        raise ValueError('Each election year must occur exactly once')
    scopes = {r['scope'] for r in observations}
    return {**row, 'version': 2, 'years': years, 'year': max(years),
            'scope': next(iter(scopes)) if len(scopes) == 1 else 'mixed local / fallback',
            'geography': ' / '.join(dict.fromkeys(r['geography'] for r in observations)),
            'republican_share': round(sum(r['republican_share'] for r in observations)/len(observations), 4),
            'missing_years': [y for y in (2022, 2024, 2026) if y not in years],
            'source_url': 'https://github.com/MEDSL',
            'note': 'Equal-weight average of available election years; contested Senate/governor races (or House where needed) averaged within midterm years, presidential results in 2024. Municipality totals preferred; named precinct proxies blend 75% local and 25% county/state because coverage is not a verified city boundary. Suppressed vote counts and conflicting precinct/races are excluded, so coverage can be incomplete. Missing 2026 returns are not estimated. Two-party preference, not registration or a future result.'}


def build(observations_path):
    observations = json.loads(gzip.decompress(pathlib.Path(observations_path).read_bytes()))
    references = {}
    for world_id, (state, module) in WORLDS.items():
        references[world_id] = {city: baseline(row) for city, row in observations[world_id].items()}
    (ROOT/'public/data/voting-references.json').write_text(json.dumps(references, separators=(',', ':')))
    adapter = '''"""Generated voting proxies; regenerate with scripts/build-voting-references.py."""
REFERENCES = ''' + repr(references) + '''

def install(sim, world_id):
    if world_id == 'norcal' or world_id not in REFERENCES:
        return
    references = REFERENCES[world_id]
    sim.CITY_PVI_REFERENCE = {**getattr(sim, 'CITY_PVI_REFERENCE', {}), **{city: row['republican_share'] for city, row in references.items()}}
    original = sim.ensure_ideology_data
    def ensure(history):
        original(history)
        history['city_voting_references'] = references
        history['city_pvi'] = sim.CITY_PVI_REFERENCE
    sim.ensure_ideology_data = ensure
'''
    (ROOT/'public/sim/voting_reference.py').write_text(adapter)
    sys.path.insert(0, str(ROOT/'public/sim'))
    import registration
    for world_id, (_, module) in WORLDS.items():
        spec = importlib.util.spec_from_file_location('reference_'+world_id.replace('-', '_'), ROOT/f'public/sim/{module}.py')
        sim = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sim)
        registration.install(sim, world_id)
        root = ROOT/f'public/data/{world_id}'
        for name in ['seed', 'cities', 'elections']:
            path = root/(name+'.json.gz')
            data = json.loads(gzip.decompress(path.read_bytes()))
            if name == 'cities':
                for state, cities in sim.CITY_DATA.items():
                    for city, values in cities.items():
                        data[city].update(values)
                        data[city]['pvi'] = 100-sim.CITY_PVI_REFERENCE[city]
                        data[city]['voting_reference'] = references[world_id][city]
            else:
                data['city_pvi'] = sim.CITY_PVI_REFERENCE
                data['city_voting_references'] = references[world_id]
                if name == 'seed':
                    data['city_registration'] = sim.CITY_DATA
                    data['registration_model'] = sim.REGISTRATION_MODEL
            path.write_bytes(gzip.compress(json.dumps(data,separators=(',', ':')).encode(),mtime=0))
        print(world_id, collections.Counter(row['scope'] for row in references[world_id].values()))


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else ROOT/'scripts/data/voting-observations.json.gz')