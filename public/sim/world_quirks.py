"""Per-world rule quirks layered on the shared engine; NorCal never has any.

Rules live in world_quirks.json so the browser can describe the same rules.
Engines without an entry keep their original term limits and schedule.
"""
import json
import os

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'world_quirks.json'), encoding='utf-8') as handle:
    QUIRKS = json.load(handle)
QUIRKS.pop('norcal', None)


def governor_year(rules, year, history):
    schedule = rules.get('governor_schedule', 'midterm')
    if schedule == 'every_cycle':
        return True
    if schedule == 'presidential':
        # A new world still seats its first governors immediately.
        return year % 4 == 0 or not history.get('governors')
    return year % 4 != 0


def next_governor_year(rules, year):
    schedule = rules.get('governor_schedule', 'midterm')
    if schedule == 'every_cycle':
        return year + 2
    target = 0 if schedule == 'presidential' else 2
    return next(y for y in range(year + 2, year + 6, 2) if y % 4 == target)


def install(sim, world_id):
    rules = QUIRKS.get(world_id)
    if not rules or getattr(sim, '_quirks_installed', False):
        return
    sim._quirks_installed = True
    original_limit = sim.term_limit_reached
    original_save = sim.save_officeholder
    governor_limits = rules.get('governor_term_limits', {})
    congressional = rules.get('congressional_term_limits', {})

    def term_limit_reached(person, office):
        if person is None:
            return False
        if office == 'Governor' and governor_limits:
            state = person.get('home_state')
            if state in governor_limits or '*' in governor_limits:
                limit = governor_limits.get(state, governor_limits.get('*'))
                return limit is not None and person.get('terms', 0) >= limit
        if office in congressional:
            return person.get('terms', 0) >= congressional[office]
        return original_limit(person, office)

    def save_officeholder(store, key, winner, previous, office, next_election, winning_percent):
        if office == 'Governor' and 'governor_schedule' in rules:
            next_election = next_governor_year(rules, sim.current_year)
        return original_save(store, key, winner, previous, office, next_election, winning_percent)

    sim.term_limit_reached = term_limit_reached
    sim.save_officeholder = save_officeholder
    if 'governor_schedule' in rules:
        sim.governor_election_year = lambda year: governor_year(rules, year, sim.history)
