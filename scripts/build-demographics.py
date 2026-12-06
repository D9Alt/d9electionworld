"""Reproduce fictional-world demographic proportions from ACS 2020–2024.

City-level Census estimates (Census Reporter public mirror) take precedence;
unmatched cities use an explicit state fallback. User-selected groups are
renormalized, so these are simulation inputs, not claims about actual residents.
"""
import gzip
import importlib.util
import json
from pathlib import Path
import re
import sys
from concurrent.futures import ThreadPoolExecutor
import requests

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path('/tmp/demographics')
WHITE_WORLDS = {'norcal', 'kansas', 'wyoming', 'colorado', 'indiana', 'pennsylvania', 'west-virginia'}
CODES = {'texas': '48', 'central-california': '06', 'florida': '12', 'alaska': '02',
         'arizona': '04', 'louisiana': '22', 'south-carolina': '45', 'tennessee': '47', 'maine': '23', 'new-jersey': '34', 'vermont': '50', 'michigan': '26', 'georgia': '13', 'southern-california': '06'}
RACES = ['White', 'Black', 'Native American', 'Asian', 'Pacific Islander', 'Other race', 'Multiracial']
spec = importlib.util.spec_from_file_location('voting_builder', ROOT/'scripts/build-voting-references.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


def normalized(value):
    return builder.normalized(re.sub(r',\s*[A-Z]{2}$', '', value)).replace('st. ', 'saint ')


def fetch_state(code):
    path = CACHE/f'acs2024-{code}.json'
    if path.exists():
        return json.loads(path.read_text())
    url = 'https://api.censusreporter.org/1.0/data/show/acs2024_5yr'
    response = requests.get(url, params={'table_ids': 'B03002', 'geo_ids': f'160|04000US{code},04000US{code}'},
                            headers={'User-Agent': 'ElectionWorld/1.0 (demographic-model; https://d9electionworld.lovable.app)'}, timeout=180)
    response.raise_for_status()
    data = response.json()
    if data.get('release', {}).get('id') != 'acs2024_5yr':
        raise ValueError('Unexpected Census release')
    path.write_text(response.text)
    return data


def categories(world, estimates, culture):
    result = []
    for hispanic, start in [(False, 3), (True, 13)]:
        for index, race in enumerate(RACES):
            count = max(0, estimates.get(f'B03002{start+index:03}', 0) or 0)
            group = 'Hispanic' if hispanic else race
            if world in {'south-carolina', 'tennessee', 'louisiana'}:
                if race not in {'White', 'Black'}:
                    continue
                group = race
            if world in {'texas', 'central-california'} and group not in {'White', 'Hispanic'}:
                continue
            if world == 'florida' and group not in {'White', 'Black', 'Hispanic'}:
                continue
            if world == 'arizona':
                if group == 'Native American':
                    group = 'Navajo'
                if group not in {'White', 'Navajo', 'Hispanic'}:
                    continue
            if world == 'alaska':
                if race not in {'White', 'Native American'}:
                    continue
                group = 'White' if race == 'White' else 'Inuit' if culture == 'Iñupiat' else culture if culture in {'Yup’ik', 'Alutiiq', 'Tlingit', 'Dena Athabascan'} else 'Alaska Native'
            if count:
                result.append({'group': group, 'race': race, 'ethnicity': 'Hispanic or Latino' if hispanic else 'Not Hispanic or Latino', 'count': count})
    total = sum(r['count'] for r in result)
    if not total:
        return []
    return [{**r, 'share': r['count']/total} for r in result]


def build():
    CACHE.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        states = dict(zip(CODES.values(), pool.map(fetch_state, CODES.values())))
    sys.path.insert(0, str(ROOT/'public/sim'))
    import cultural_names
    references = {}
    worlds = {**builder.WORLDS, 'norcal': ('California', 'NorCal_Simulator_Full')}
    for world, (_, module) in worlds.items():
        root = ROOT/'public/data' if world == 'norcal' else ROOT/f'public/data/{world}'
        cities = json.loads(gzip.decompress((root/'cities.json.gz').read_bytes()))
        references[world] = {}
        sim_spec = importlib.util.spec_from_file_location('demographic_'+world.replace('-', '_'), ROOT/f'public/sim/{module}.py')
        sim = importlib.util.module_from_spec(sim_spec)
        sim_spec.loader.exec_module(sim)
        for city in cities:
            culture = cultural_names.infer_culture(sim, world, city)
            if world in WHITE_WORLDS or world == 'north-dakota':
                group = 'Native American' if world == 'north-dakota' and city in {'Rolla', 'Fort Yates'} else 'White'
                references[world][city] = {'scope': 'world rule', 'geography': city, 'culture': culture,
                                          'categories': [{'group': group, 'race': group, 'ethnicity': 'Not specified', 'share': 1}],
                                          'note': 'User-defined fictional-world demographic rule, not actual Census demographics.'}
                continue
            code = CODES[world]
            data = states[code]
            match = builder.ALIASES.get(world, {}).get(city, city)
            matches = [geo for geo, row in data['geography'].items() if geo.startswith('160') and normalized(row['name']) == normalized(match)]
            geo = matches[0] if len(matches) == 1 else f'04000US{code}'
            source = data['data'][geo]['B03002']['estimate']
            weights = categories(world, source, culture)
            if not weights and geo.startswith('160'):
                geo = f'04000US{code}'
                weights = categories(world, data['data'][geo]['B03002']['estimate'], culture)
            if not weights:
                raise ValueError(f'No demographic observations: {world}/{city}')
            references[world][city] = {'scope': 'city' if geo.startswith('160') else 'statewide fallback',
                'geography': data['geography'][geo]['name'], 'geoid': geo, 'culture': culture, 'year': 2024, 'period': '2020–2024',
                'categories': weights, 'source_url': f'https://censusreporter.org/profiles/{geo}/',
                'table': 'ACS B03002: Hispanic or Latino origin by race',
                'note': 'ACS 2020–2024 estimates, normalized to the fictional world’s selected groups. Individual assignments are simulated, not facts about real people. Native subgroup labels follow saved regional culture, not a measured tribal breakdown.'}
        print(world, len(cities), 'cities', sum(r['scope']=='city' for r in references[world].values()), 'local Census matches')
    (ROOT/'public/data/demographic-references.json').write_text(json.dumps(references, separators=(',', ':'), ensure_ascii=False))


if __name__ == '__main__':
    build()