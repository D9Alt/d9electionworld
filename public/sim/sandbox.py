"""Isolated, repeatable previews using each world's original Python election engine."""
import copy
import hashlib
import random
from cultural_names import generate_name, infer_culture
from election_controls import controlled_election


def _seed(value):
    return int.from_bytes(hashlib.sha256(str(value).encode()).digest()[:8], 'big')


def _environment(value):
    value = float(value)
    if not -30 <= value <= 30:
        raise ValueError('Environment must be between -30 and +30')
    return value


def _quality(value):
    value = float(value)
    if not 0 <= value <= 100:
        raise ValueError('Quality must be between 0 and 100')
    return value


def _isolated(sim, source, action):
    saved = {key: getattr(sim, key, None) for key in ['history', 'current_year', 'CANDIDATES_USED_THIS_YEAR']}
    rng = random.getstate()
    try:
        sim.history = sim.default_history()
        for key in ['politicians', 'representatives', 'governors', 'senators', 'president', 'vice_president', 'attorney_general', 'election_history', 'seat_history']:
            if key in source:
                sim.history[key] = copy.deepcopy(source[key])
        sim.current_year = source.get('year', sim.STARTING_YEAR)
        sim.CANDIDATES_USED_THIS_YEAR = set()
        return action()
    finally:
        for key, value in saved.items():
            setattr(sim, key, value)
        random.setstate(rng)


def _current_incumbent(source, office, seat):
    if office == 'President':
        incumbent = source.get('president')
    elif office == 'Attorney General':
        incumbent = source.get('attorney_general')
    else:
        key = {'Representative': 'representatives', 'Governor': 'governors', 'Senator': 'senators'}[office]
        incumbent = source.get(key, {}).get(seat)
    if not isinstance(incumbent, dict) or not incumbent.get('name'):
        return None
    person = copy.deepcopy(incumbent)
    person.setdefault('quality', 50)
    person.setdefault('terms', 1)
    return person


def create_roster(sim, world_id, source, seed=1):
    def build():
        random.seed(_seed(str(seed) + world_id))
        seats = []
        for state, cities in sim.CITY_DATA.items():
            for city in cities:
                seats.append(('Representative', city, state, [city]))
            seats.append(('Governor', state, state, list(cities)))
        senate_seats = sorted({(state, seat) for entries in sim.SENATE_SCHEDULE.values() for state, seat in entries})
        for state, seat in senate_seats:
            seats.append(('Senator', state + ' | Seat ' + str(seat), state, list(sim.CITY_DATA[state])))
        seats.append(('President', 'Nationwide', None, list(sim.CITY_TO_STATE)))
        seats.append(('Attorney General', 'Nationwide', None, list(sim.CITY_TO_STATE)))
        roster = []
        for office, seat, state, cities in seats:
            incumbent = _current_incumbent(source, office, seat)
            candidates = []
            incumbent_index = None
            for index, party in enumerate(['Democrat', 'Republican']):
                if incumbent and incumbent.get('party') == party:
                    person = copy.deepcopy(incumbent)
                    incumbent_index = index
                else:
                    city = random.choice(cities)
                    person = sim.generate_candidate(party, office, state or sim.CITY_TO_STATE[city], city)
                city = person.get('home_city') or random.choice(cities)
                person['home_city'] = city
                person['home_state'] = person.get('home_state') or state or sim.CITY_TO_STATE[city]
                person.setdefault('culture', infer_culture(sim, world_id, city))
                person['isIncumbent'] = bool(incumbent and incumbent.get('party') == party)
                candidates.append(person)
            seat_id = office + ' | ' + seat
            prior = source.get('election_history', {}).get(seat_id, [])
            previous = max(prior, key=lambda r: r['year']).get('winner_party') if prior else None
            roster.append({'seatId': seat_id, 'office': office, 'seat': seat, 'cities': cities,
                           'candidates': candidates, 'previousParty': previous,
                           'incumbentIndex': incumbent_index})
        return roster
    return _isolated(sim, source, build)


def evaluate(sim, source, roster, environment, seed=1, world_id='norcal'):
    environment = _environment(environment)
    def run():
        races = []
        for row in roster:
            random.seed(_seed(str(seed) + row['seatId']))
            d, r = copy.deepcopy(row['candidates'])
            d['quality'] = _quality(d['quality'])
            r['quality'] = _quality(r['quality'])
            incumbent_index = row.get('incumbentIndex')
            incumbent = [d, r][incumbent_index] if incumbent_index in (0, 1) else None
            campaign = {person['party']: {'fundraising': person.get('fundraising', 0)} for person in (d, r)}
            result = controlled_election(sim, world_id, d, r, environment, incumbent=incumbent, office=row['office'], cities=row['cities'], scandals=campaign)
            candidates = [{**person, 'city': person.get('home_city'), 'state': person.get('home_state'), 'percent': pct}
                          for person, pct in [(d, result['democratic_percent']), (r, result['republican_percent'])]]
            if incumbent is None:
                status = 'Sandbox open seat'
            elif result['winner']['name'] == incumbent['name']:
                status = 'Incumbent re-elected'
            else:
                status = 'Incumbent defeated'
            races.append({'year': sim.current_year, 'office': row['office'], 'seat': row['seat'], 'seatId': row['seatId'],
                          'democratic_votes': result['democratic_votes'], 'republican_votes': result['republican_votes'],
                          'total_votes': result['democratic_votes'] + result['republican_votes'],
                          'fundraising': result['fundraising'],
                          'winner': result['winner']['name'], 'winner_party': result['winner_party'], 'margin': result['margin'],
                          'candidates': candidates, 'previousParty': row['previousParty'],
                          'flipped': bool(row['previousParty'] and row['previousParty'] != result['winner_party']),
                          'incumbent_status': status, 'election_type': 'Sandbox'})
        return races
    return _isolated(sim, source, run)


def rename(sim, source, culture, city, seed):
    def run():
        random.seed(_seed(seed))
        return generate_name(sim, culture, city)[0]
    return _isolated(sim, source, run)
