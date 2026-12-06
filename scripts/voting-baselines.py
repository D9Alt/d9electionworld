"""Compile reproducible local observations from downloaded MEDSL state archives.

Usage: python scripts/voting-baselines.py /tmp/voting
Requires pandas/pyarrow only for the available 2026 parquet source.
Raw archives stay outside the app; the compact sourced observations are committed.
"""
import collections
import csv
import gzip
import importlib.util
import io
import json
from pathlib import Path
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('builder', ROOT/'scripts/build-voting-references.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)
CODES = dict(zip(builder.WORLDS, 'in tx pa la ak fl az ca co nd ks sc tn wv wy me nj vt mi ga ca'.split()))
WY_PARTY_SOURCE = 'https://sos.wyo.gov/Elections/Docs/2022/Results/General/2022_General_Statewide_Candidates_Summary.pdf'


def vote_count(value):
    numeric = float(value)
    if numeric < 0 or not numeric.is_integer():
        raise ValueError('Not a whole vote count')
    return int(numeric)


def place_name(value):
    value = builder.normalized(value)
    value = re.sub(r'^\d{2,3}-\d{3}\s+', '', value)
    value = re.sub(r'\s+(?:no\.?|ward|precinct|district)\s*[\d -]+$', '', value)
    value = re.sub(r'\s+(?:city|boro|borough|twp\.?|township|town)$', '', value)
    value = re.sub(r'\s+\d+(?:[ -]\d+)*$', '', value)
    return value.strip()


def deduplicate_modes(rows):
    """Prefer TOTAL for a candidate/precinct; otherwise sum disjoint modes."""
    groups = collections.defaultdict(dict)
    conflicting_precincts = set()
    for r in rows:
        key = tuple(r.get(k, '') for k in ('county_name', 'jurisdiction_name', 'precinct', 'office', 'district', 'candidate', 'party_simplified', 'party_detailed'))
        try:
            votes = vote_count(r['votes'])
        except (ValueError, TypeError):
            conflicting_precincts.add(key[:5])
            continue  # Suppressed counts are missing, never zero.
        if votes < 0:
            continue
        mode = r.get('mode', '').upper()
        if mode in groups[key] and groups[key][mode]['votes'] != votes:
            # MEDSL documents synthetic zero rows. Conflicting positive counts
            # exclude the whole precinct/race (both parties), never a guessed sum.
            previous = groups[key][mode]['votes']
            if previous and votes:
                conflicting_precincts.add(key[:5])
            votes = max(previous, votes)
        groups[key][mode] = {**r, 'votes': votes}
    if conflicting_precincts:
        print('Excluded conflicting precinct/races:', len(conflicting_precincts))
    return [{**next(iter(modes.values())), 'votes': modes['TOTAL']['votes'] if 'TOTAL' in modes else sum(r['votes'] for r in modes.values())} for key, modes in groups.items() if key[:5] not in conflicting_precincts]


def read_rows(directory, code, year):
    archive = directory/f'{code}{year}.zip'
    parquet = directory/f'{code}{year}.parquet'
    if archive.exists():
        with zipfile.ZipFile(archive) as z:
            name = next(n for n in z.namelist() if n.endswith('.csv'))
            rows = list(csv.DictReader(io.TextIOWrapper(z.open(name))))
    elif parquet.exists():
        import pandas as pd
        rows = pd.read_parquet(parquet).fillna('').to_dict('records')
    else:
        return []
    for r in rows:
        # Democratic-NPL is North Dakota's Democratic affiliate.
        if r.get('party_detailed') == 'DEMOCRATIC-NPL':
            r['party_simplified'] = 'DEMOCRAT'
        # The compilation mislabeled these Democrats as Libertarian. Correct
        # labels only, verified against Wyoming's official candidate summary.
        if code == 'wy' and year == 2022 and r['candidate'] in ('LYNNETTE GREYBULL', 'THERESA A LIVINGSTON'):
            r['party_simplified'] = 'DEMOCRAT'
            r['party_detailed'] = 'DEMOCRAT'
    offices = {'US PRESIDENT'} if year == 2024 else {'US SENATE', 'GOVERNOR'}
    parties = collections.defaultdict(set)
    for r in rows:
        try:
            positive = vote_count(r.get('votes', '')) > 0
        except (ValueError, TypeError):
            positive = False
        if positive:
            parties[r['office']].add(r.get('party_simplified'))
    offices = {o for o in offices if {'DEMOCRAT', 'REPUBLICAN'}.issubset(parties[o])}
    if not offices:
        offices = {'US HOUSE'}
    rows = [r for r in rows if r['office'] in offices and r.get('special', 'FALSE') == 'FALSE' and r.get('stage') == 'GEN' and r.get('party_simplified') in ('DEMOCRAT', 'REPUBLICAN')]
    if year == 2024:
        # Some source party labels include fusion lines or other candidates.
        rows = [r for r in rows if ('HARRIS' in r['candidate'] or 'TRUMP' in r['candidate'])]
    rows = deduplicate_modes(rows)
    # NJ mixes whole-municipality totals with constituent precincts: keep one,
    # never both. Whole-town totals include centrally reported ballots.
    if code == 'nj':
        roots = {(r['county_name'], r['office'], r['candidate'], place_name(r['precinct'])) for r in rows if place_name(r['precinct']) == builder.normalized(r['precinct'])}
        rows = [r for r in rows if not re.search(r'\btotal', r['precinct'], re.I) and ((r['county_name'], r['office'], r['candidate'], place_name(r['precinct'])) not in roots or place_name(r['precinct']) == builder.normalized(r['precinct']))]
    else:
        rows = [r for r in rows if not re.search(r'^(?:county|state|grand) total|^total$', r['precinct'], re.I)]
    # House proxies only include contested districts, not artificial 0/100 lean.
    by_race = collections.defaultdict(set)
    for r in rows:
        if r['votes']:
            by_race[(r['office'], r['district'])].add(r['party_simplified'])
    return [r for r in rows if len(by_race[(r['office'], r['district'])]) == 2]


def shares(rows):
    offices = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        offices[r['office']][r['party_simplified'] == 'REPUBLICAN'] += r['votes']
    return [{'office': office, 'democratic_votes': d, 'republican_votes': r,
             'republican_share': 100*r/(d+r)} for office, (d, r) in sorted(offices.items()) if d > 0 and r > 0]


def compile_observations(directory, selected=None):
    geography = list(csv.DictReader(open('/tmp/us-cities.csv')))
    places = collections.defaultdict(set)
    for r in geography:
        places[(r['STATE_NAME'], builder.normalized(r['CITY']))].add(builder.normalized(r['COUNTY']))
    dest = ROOT/'scripts/data/voting-observations.json.gz'
    observations = json.loads(gzip.decompress(dest.read_bytes())) if selected and dest.exists() else {}
    for world, (state, _) in builder.WORLDS.items():
        if selected and world != selected:
            continue
        code = CODES[world]
        years = {y: read_rows(directory, code, y) for y in (2022, 2024, 2026)}
        # Alaska's 2024 numeric precinct IDs reuse 2022 district/precinct IDs.
        # These labels are a location proxy, not verified municipal boundaries.
        ak_names = {}
        if code == 'ak':
            for r in years[2022]:
                m = re.match(r'^(\d+)-(\d+)\s+(.+)', r['precinct'])
                if m:
                    ak_names[(int(m[1]), int(m[2]))] = m[3]
        cities = json.loads(gzip.decompress((ROOT/f'public/data/{world}/cities.json.gz').read_bytes()))
        observations[world] = {}
        for city in cities:
            match = builder.ALIASES.get(world, {}).get(city, city)
            options = places[(state, builder.normalized(match))]
            county = builder.COUNTIES.get(world, {}).get(city)
            county = builder.normalized(county) if county else next(iter(options)) if len(options) == 1 else None
            series = []
            for year, rows in years.items():
                if not rows:
                    continue
                county_rows = [r for r in rows if county and builder.normalized(r['county_name'].removesuffix(' COUNTY').removesuffix(' PARISH')) == county]
                fallback = shares(county_rows) or shares(rows)
                if not fallback:
                    continue
                local_rows = []
                for r in rows:
                    if county and code != 'ak' and builder.normalized(r['county_name'].removesuffix(' COUNTY').removesuffix(' PARISH')) != county:
                        continue
                    label = r['jurisdiction_name'] if code in ('me', 'vt') else r['precinct']
                    if code == 'ak' and year == 2024:
                        m = re.fullmatch(r'(\d+)-(\d+)', label)
                        label = ak_names.get((int(m[1]), int(m[2])), '') if m else ''
                    if place_name(label) == place_name(match):
                        local_rows.append(r)
                local = shares(local_rows)
                fallback_share = sum(r['republican_share'] for r in fallback)/len(fallback)
                local_share = sum(r['republican_share'] for r in local)/len(local) if local else None
                scope = 'municipality' if local and code in ('me', 'nj', 'vt') else 'named precinct proxy' if local else 'county' if shares(county_rows) else 'statewide fallback'
                weight = 1 if scope == 'municipality' else .75 if local else 0
                effective = weight*local_share+(1-weight)*fallback_share if local_share is not None else fallback_share
                source_path = f'individual_states/{year}-{code}-local-precinct-general.zip' if year == 2022 else f'individual_states/{code}24.zip' if year == 2024 else f'individual_states/{code}26.parquet'
                series.append({'year': year, 'scope': scope, 'geography': match if local else county.title() if county_rows else state,
                               'republican_share': round(effective, 4), 'local_weight': weight, 'local_results': local,
                               'fallback_results': fallback, 'source_url': f'https://github.com/MEDSL/{year}-elections-official/blob/main/{source_path}',
                               'source_corrections': [{'note': 'Democratic candidate labels corrected against official Wyoming summary; vote counts unchanged.', 'source_url': WY_PARTY_SOURCE}] if code == 'wy' and year == 2022 else []})
            observations[world][city] = {'match_name': match, 'real_state': state, 'observations': series}
        print(world, collections.Counter(r['scope'] for c in observations[world].values() for r in c['observations']))
    dest = ROOT/'scripts/data/voting-observations.json.gz'
    dest.parent.mkdir(exist_ok=True)
    dest.write_bytes(gzip.compress(json.dumps(observations, separators=(',', ':')).encode(), mtime=0))


if __name__ == '__main__':
    compile_observations(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else None)