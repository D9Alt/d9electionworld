"""Isolated, repeatable previews using each world's original Python election engine."""
import copy
import hashlib
import json
import random
from cultural_names import generate_name, infer_culture

def _seed(value):
    return int.from_bytes(hashlib.sha256(str(value).encode()).digest()[:8], 'big')

def _environment(value):
    value = float(value)
    if not -20 <= value <= 20:
        raise ValueError('Environment must be between -20 and +20')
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
        for key in ['politicians', 'representatives', 'governors', 'senators', 'president', 'vice_president', 'election_history', 'seat_history']:
            if key in source:
                sim.history[key] = copy.deepcopy(source[key])
        sim.current_year = source.get('year', sim.STARTING_YEAR)
        sim.CANDIDATES_USED_THIS_YEAR = set()
        return action()
    finally:
        for key, value in saved.items():
            setattr(sim, key, value)
        random.setstate(rng)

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
        roster = []
        for office, seat, state, cities in seats:
            candidates = []
            for party in ['Democrat', 'Republican']:
                city = random.choice(cities)
                person = sim.generate_candidate(party, office, state or sim.CITY_TO_STATE[city], city)
                person['culture'] = infer_culture(sim, world_id, city)
                candidates.append(person)
            seat_id = office + ' | ' + seat
            prior = source.get('election_history', {}).get(seat_id, [])
            previous = max(prior, key=lambda r:r['year']).get('winner_party') if prior else None
            roster.append({'seatId': seat_id, 'office': office, 'seat': seat, 'cities': cities,
                           'candidates': candidates, 'previousParty': previous})
        return roster
    return _isolated(sim, source, build)

def evaluate(sim, source, roster, environment, seed=1):
    environment = _environment(environment)
    def run():
        races = []
        for row in roster:
            random.seed(_seed(str(seed) + row['seatId']))
            d, r = copy.deepcopy(row['candidates'])
            d['quality'] = _quality(d['quality'])
            r['quality'] = _quality(r['quality'])
            result = sim.simulate_election(d, r, environment, incumbent=None, office=row['office'], cities=row['cities'])
            candidates = [{**person, 'city':person.get('home_city'), 'state':person.get('home_state'), 'percent':pct}
                          for person, pct in [(d,result['democratic_percent']), (r,result['republican_percent'])]]
            races.append({'year':sim.current_year, 'office':row['office'], 'seat':row['seat'], 'seatId':row['seatId'],
                          'winner':result['winner']['name'], 'winner_party':result['winner_party'], 'margin':result['margin'],
                          'candidates':candidates, 'previousParty':row['previousParty'],
                          'flipped':bool(row['previousParty'] and row['previousParty'] != result['winner_party']),
                          'incumbent_status':'Sandbox open seat', 'election_type':'Sandbox'})
        return races
    return _isolated(sim, source, run)

def rename(sim, source, culture, city, seed):
    def run():
        random.seed(_seed(seed))
        return generate_name(sim, culture, city)[0]
    return _isolated(sim, source, run)