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
    rules = QUIRKS.get(world_id, {})
    if world_id == 'norcal' or getattr(sim, '_quirks_installed', False):
        return
    sim._quirks_installed = True
    original_limit = sim.term_limit_reached
    original_save = sim.save_officeholder
    governor_limits = rules.get('governor_term_limits', {})
    congressional = rules.get('congressional_term_limits', {})

    def term_limit_reached(person, office):
        if person is None:
            return False
        if office in ('Representative','Senator'):
            return False
        if office == 'Governor':
            state = person.get('home_state')
            limit = governor_limits.get(state, governor_limits.get('*', 2))
            if world_id == 'south-carolina' or limit is None:
                return False
            completed = person.get('completed_full_terms', 0)
            start = person.get('term_start', person.get('last_elected', person.get('first_elected', sim.current_year)))
            end = person.get('term_end', person.get('next_election', start))
            if end-start >= 4 and sim.current_year >= end:
                completed += 1
            if 'completed_full_terms' not in person:
                # Reconstruct completed full terms from actual election dates, never terms count.
                wins = sorted({r['year'] for seat,rows in sim.history.get('election_history',{}).items() if seat.startswith('Governor | ') for r in rows if r.get('winner')==person.get('name')})
                completed = sum(next_governor_year(rules,y)-y >= 4 and next_governor_year(rules,y)<=sim.current_year for y in wins)
            return completed >= 2
        return original_limit(person, office)

    def save_officeholder(store, key, winner, previous, office, next_election, winning_percent):
        if office == 'Governor' and 'governor_schedule' in rules:
            next_election = next_governor_year(rules, sim.current_year)
        completed = previous.get('completed_full_terms', 0) if previous and previous.get('name')==winner.get('name') else 0
        if previous and previous.get('name')==winner.get('name'):
            start = previous.get('term_start', previous.get('last_elected', sim.current_year))
            end = previous.get('term_end', previous.get('next_election', start))
            if end-start >= 4 and sim.current_year >= end:
                completed += 1
        result = original_save(store, key, winner, previous, office, next_election, winning_percent)
        if office == 'Governor':
            store[key].update(completed_full_terms=completed, term_start=sim.current_year, term_end=next_election)
            sim.history['politicians'][winner['name']].update(store[key])
        return result

    sim.term_limit_reached = term_limit_reached
    sim.save_officeholder = save_officeholder
    if 'governor_schedule' in rules:
        sim.governor_election_year = lambda year: governor_year(rules, year, sim.history)
