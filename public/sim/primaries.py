"""Optional 1–3 candidate plurality primaries, separate from original general rules."""
import copy
import math
import random


def create_pools(sim, rows):
    state = random.getstate()
    history = sim.history
    used = getattr(sim, 'CANDIDATES_USED_THIS_YEAR', set())
    sim.history = {**history, 'politicians': dict(history.get('politicians', {}))}
    sim.CANDIDATES_USED_THIS_YEAR = set(used)
    try:
        for row in rows:
            random.seed(row['poll_seed'] ^ 0x5052494D)
            row['primary_seed'] = random.SystemRandom().getrandbits(64)
            pools = {}
            for base in row['candidates']:
                candidates = [copy.deepcopy(base)]
                for _ in range(2):
                    city = random.choice(row['cities'] or list(sim.CITY_TO_STATE))
                    candidate = sim.generate_candidate(base['party'], row['office'], sim.CITY_TO_STATE[city], city)
                    candidate['fundraising'] = 0
                    candidates.append(candidate)
                    sim.history.setdefault('politicians', {})[candidate['name']] = copy.deepcopy(candidate)
                pools[base['party']] = candidates
            row['primary_pools'] = pools
            row['primary_done'] = False
    finally:
        sim.history = history
        sim.CANDIDATES_USED_THIS_YEAR = used
        random.setstate(state)


def roster(row, settings, party):
    supplied = settings.get(party, {}).get('primary_candidates')
    candidates = copy.deepcopy(supplied if supplied is not None else row['primary_pools'][party][:1])
    if not 1 <= len(candidates) <= 3:
        raise ValueError('Each party primary must have 1–3 candidates')
    from election_controls import validate_fundraising, validate_scandal
    for candidate in candidates:
        if not isinstance(candidate.get('name'), str) or not candidate['name'].strip():
            raise ValueError('Primary candidates need a name')
        candidate['party'] = party
        candidate['quality'] = float(candidate.get('quality', 50))
        if not math.isfinite(candidate['quality']) or not 0 <= candidate['quality'] <= 100:
            raise ValueError('Primary quality must be between 0 and 100')
        candidate['fundraising'] = validate_fundraising(candidate.get('fundraising', 0))
        candidate['scandal_severity'] = validate_scandal(candidate.get('scandal_severity', 0))
    if len({c['name'] for c in candidates}) != len(candidates):
        raise ValueError('Primary candidate identities must be distinct')
    return candidates


def electorate(sim, row, party):
    key = 'registered_democrats' if party == 'Democrat' else 'registered_republicans'
    return max(1, round(.55*sum(sim.CITY_DATA[sim.CITY_TO_STATE[city]][city].get(key, 0) for city in (row['cities'] or list(sim.CITY_TO_STATE)))))


def support(row, candidates):
    weights = []
    for c in candidates:
        incumbent = c['name'] == (row.get('incumbent') or {}).get('name')
        score = .65*c['quality']+(8 if incumbent else 0)+6*math.log1p(c['fundraising']/1000)/math.log1p(1_000_000)-.25*c['scandal_severity']
        weights.append(math.exp(score/20))
    return [w/sum(weights) for w in weights]


def survey(candidates, probabilities, n, seed):
    rng = random.Random(seed)
    counts = [0]*len(candidates)
    undecided = 0
    for _ in range(n):
        draw = rng.random()
        if draw < .15:
            undecided += 1
            continue
        cumulative = .15
        for index, probability in enumerate(probabilities):
            cumulative += .85*probability
            if draw < cumulative:
                counts[index] += 1
                break
    return {'candidates': [{'name': c['name'], 'percent': round(100*votes/n, 1)} for c, votes in zip(candidates, counts)],
            'undecided_percent': round(100*undecided/n, 1), 'sample_size': n,
            'margin_of_error': round(1.96*math.sqrt(.25/n)*100, 1), 'confidence_level': 95}


def preview(sim, row, settings):
    views = {}
    nominees = []
    for index, party in enumerate(('Democrat', 'Republican')):
        candidates = roster(row, settings, party)
        probabilities = support(row, candidates)
        sources = []
        for source, label in enumerate(('Civic Survey', 'Regional Pulse', 'Electorate Lab')):
            n = max(1, min((400, 600, 800)[source], electorate(sim, row, party)))
            sources.append({'source': label, 'simulated': True, **survey(candidates, probabilities, n, row['poll_seed'] ^ (index*100+source+0x50504F4C))})
        result = row.get('primary_results', {}).get(party)
        views[party] = {'candidates': candidates, 'pool': row['primary_pools'][party], 'poll_sources': sources,
                        'unopposed': len(candidates)==1, 'result': result}
        nominees.append(copy.deepcopy(row['candidates'][index] if row.get('primary_done') else candidates[max(range(len(candidates)), key=lambda i: probabilities[i])]))
    return views, nominees


def resolve(sim, rows, campaigns):
    for row in rows:
        if row.get('primary_done'):
            continue
        results = {}
        nominees = []
        for index, party in enumerate(('Democrat', 'Republican')):
            candidates = roster(row, campaigns.get(row['seatId'], {}), party)
            probabilities = support(row, candidates)
            n = electorate(sim, row, party) if len(candidates)>1 else 0
            rng = random.Random(row['primary_seed']+index)
            counts = [0]*len(candidates)
            for _ in range(n):
                draw = rng.random()
                cumulative = 0
                for i, probability in enumerate(probabilities):
                    cumulative += probability
                    if draw < cumulative:
                        counts[i] += 1
                        break
            winner = max(range(len(candidates)), key=lambda i: counts[i])
            nominees.append(copy.deepcopy(candidates[winner]))
            results[party] = {'party': party, 'winner': candidates[winner]['name'], 'unopposed': len(candidates)==1,
                              'total_votes': n, 'candidates': [{**c, 'votes': votes, 'percent': round(100*votes/n, 2) if n else None} for c, votes in zip(candidates, counts)]}
        row['primary_results'] = results
        row['candidates'] = nominees
        row['primary_done'] = True