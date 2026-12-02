"""Reproduce city voting proxies from downloaded 2024 returns and city geography CSVs.

Usage: python scripts/build-voting-references.py election-results.csv us-cities.csv
The sources are research compilations, not official city returns. Alaska uses
an explicitly labeled statewide fallback because house districts are not counties.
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
          'new-jersey': ('New Jersey', 'NewJersey_Simulator')}
# Transparent spelling corrections and known county assignments; no fuzzy matching.
ALIASES = {'pennsylvania': {'Wilkes-Barre': 'Wilkes Barre', 'St. Marys': 'Saint Marys'},
           'colorado': {'Cañon City': 'Canon City'}, 'kansas': {'Atchinson': 'Atchison'},
           'south-carolina': {'St Helena Island': 'Saint Helena Island'}}
COUNTIES = {'florida': {'Ferry Pass': 'Escambia', 'Wright': 'Okaloosa', 'Miramar': 'Broward'},
            'colorado': {'Thornton': 'Adams', 'Cimarron Hills': 'El Paso'},
            'arizona': {'Havasupai': 'Coconino', 'Grand Canyon Village': 'Coconino'},
            'south-carolina': {'Gardens Corner': 'Beaufort', 'Bennetts Point': 'Colleton',
                               'Edisto Beach': 'Colleton', 'Seabrook Island': 'Charleston'}}


def normalized(value):
    return unicodedata.normalize('NFKD', value).encode('ascii', 'ignore').decode().casefold().strip()


def build(results_path, cities_path):
    results = list(csv.DictReader(open(results_path)))
    geography = list(csv.DictReader(open(cities_path)))
    counties = {}
    totals = collections.defaultdict(lambda: [0, 0])
    for row in results:
        d, r = int(row['votes_dem']), int(row['votes_gop'])
        totals[row['state_name']][0] += d
        totals[row['state_name']][1] += r
        county = row['county_name'].removesuffix(' County').removesuffix(' Parish')
        counties[(row['state_name'], normalized(county))] = (d, r, row['county_name'])
    places = collections.defaultdict(set)
    for row in geography:
        places[(row['STATE_NAME'], normalized(row['CITY']))].add(row['COUNTY'])
    references = {}
    for world_id, (state, module) in WORLDS.items():
        seed_cities = json.loads(gzip.decompress((ROOT/f'public/data/{world_id}/cities.json.gz').read_bytes()))
        references[world_id] = {}
        for city in seed_cities:
            match = ALIASES.get(world_id, {}).get(city, city)
            county = COUNTIES.get(world_id, {}).get(city)
            options = places.get((state, normalized(match)), set())
            if county is None and len(options) == 1:
                county = next(iter(options))
            result = counties.get((state, normalized(county or '')))
            if result and state != 'Alaska':
                d, r, area = result
                scope = 'county'
                note = '2024 county two-party presidential share used as a city proxy; not city returns, registration, or a future-election prediction.'
            else:
                d, r = totals[state]
                area, scope = state, 'statewide fallback'
                note = 'No unambiguous county match: 2024 statewide two-party presidential share is a coarse fallback, not local results.'
                if state == 'Alaska':
                    note = 'Alaska returns are by House district, not county; statewide results are a coarse fallback, not local results.'
            references[world_id][city] = {'scope': scope, 'geography': area, 'real_state': state,
                 'year': 2024, 'democratic_votes': d, 'republican_votes': r,
                 'republican_share': round(100*r/(d+r), 4), 'source_url': RESULTS_URL,
                 'geography_source_url': GEO_URL, 'match_name': match, 'note': note}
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
    build(sys.argv[1], sys.argv[2])