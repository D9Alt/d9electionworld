"""Optional browser controls around the original engines, never replacement election formulas."""
import math
import random


def validate_environment(value):
    value = float(value)
    if not math.isfinite(value) or not -30 <= value <= 30:
        raise ValueError('Environment must be between -30 and +30')
    return value


def preview_environment(sim):
    rng = random.Random()
    rng.setstate(sim.random.getstate())
    name, base = rng.choice(sim.ENVIRONMENTS)
    return {'name': name, 'strength': base + rng.uniform(-2.0, 2.0)}


class EnvironmentRandom:
    def __init__(self, original, environments, strength, name):
        self.original = original
        self.environments = environments
        self.strength = strength
        self.name = name
        self.pending = False

    def __getattr__(self, key):
        return getattr(self.original, key)

    def choice(self, options):
        result = self.original.choice(options)
        if options is self.environments:
            self.pending = True
            return self.name, self.strength
        return result

    def uniform(self, low, high):
        result = self.original.uniform(low, high)
        if self.pending and (low, high) == (-2.0, 2.0):
            self.pending = False
            return 0.0
        return result


def run(sim, action, environment=None, name=None):
    """Retain exact engine vote totals in its JSON record; scope overrides to this cycle."""
    original_random = sim.random
    original_record = sim.record_election
    if environment is not None:
        strength = validate_environment(environment)
        sim.random = EnvironmentRandom(original_random, sim.ENVIRONMENTS, strength, name or 'Custom environment')

    def record(office, key, result):
        original_record(office, key, result)
        seat_id = sim.office_seat_id(office, key)
        for race in sim.history.get('election_history', {}).get(seat_id, []):
            if race.get('year') != sim.current_year:
                continue
            for field in ('democratic_votes', 'republican_votes'):
                if field in result:
                    race[field] = result[field]
            if all(field in race for field in ('democratic_votes', 'republican_votes')):
                race['total_votes'] = race['democratic_votes'] + race['republican_votes']
            for candidate in race.get('candidates', []):
                if candidate is not None:
                    field = {'Democrat': 'democratic_votes', 'Republican': 'republican_votes'}.get(candidate.get('party'))
                    if field in result:
                        candidate['votes'] = result[field]

    sim.record_election = record
    try:
        return action()
    finally:
        sim.random = original_random
        sim.record_election = original_record