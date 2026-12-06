"""Transparent local affiliation estimates; never measured WorldBox demographics."""
import copy
import hashlib
import math

NO_PARTY_ROLLS = {'indiana', 'texas', 'north-dakota', 'south-carolina', 'tennessee', 'vermont', 'michigan', 'georgia'}
WYOMING_REFERENCE = {
    'date': '2026-11-03', 'Democrat': 31672, 'Republican': 218999, 'Other': 30548, 'total': 281219,
    'url': 'https://sos.wyo.gov/Elections/Docs/VRStats/2026/26Nov3_GeneralElection_VR_Stats.pdf',
}


def city_estimates(sim, world_id):
    if world_id == 'norcal':
        return copy.deepcopy(sim.CITY_DATA), None
    data = copy.deepcopy(sim.CITY_DATA)
    model = copy.deepcopy(getattr(sim, 'REGISTRATION_MODEL', {}))
    shares = model.get('reference_party_shares', {'Democrat': .28, 'Republican': .42, 'Other': .30})
    if world_id == 'wyoming':
        shares = {party: WYOMING_REFERENCE[party]/WYOMING_REFERENCE['total'] for party in ('Democrat', 'Republican', 'Other')}
        model['sources'] = [copy.deepcopy(WYOMING_REFERENCE)]
    cities = [(city, row) for cs in data.values() for city, row in cs.items()]
    mean_pop = sum(row['population'] for _, row in cities) / len(cities)
    rate = model.get('modeled_enrollment_rate', .66)
    local = {}
    for city, row in cities:
        population = row['population']
        urban = math.tanh(math.log(max(1, population) / max(1, mean_pop)))
        jitter = (int.from_bytes(hashlib.sha256(city.encode()).digest()[:4], 'big') / (2**32-1) - .5)
        lean = getattr(sim, 'CITY_PVI_REFERENCE', {}).get(city)
        if lean is None:
            baseline = sim.CITY_BASELINES.get(city, {})
            lean = baseline.get('Republican', 50) if isinstance(baseline, dict) else 50
        lean = min(.99, max(.01, lean / 100))
        row['registered_voters'] = min(population, max(0, round(population * min(.82, max(.45, rate + .025 * urban + .02 * jitter)))))
        other_share = min(.85, max(.08, shares['Other'] + .035 * urban + .04 * jitter))
        local[city] = (lean, other_share)
    # Fit non-affiliated shares and two-party affiliation independently to the reference.
    total = sum(row['registered_voters'] for _, row in cities)
    def fit(target, fn):
        low, high = -15., 15.
        for _ in range(70):
            offset = (low + high) / 2
            average = sum(row['registered_voters'] * fn(city, offset) for city, row in cities) / max(1, total)
            if average < target:
                low = offset
            else:
                high = offset
        return (low + high) / 2
    def logistic(p, offset):
        return 1 / (1 + math.exp(-(math.log(p/(1-p)) + offset)))
    def affiliation(p, offset):
        return 1 / (1 + math.exp(-(.65*math.log(p/(1-p)) + offset)))
    other_offset = fit(shares['Other'], lambda c, o: logistic(local[c][1], o))
    others = {c: round(row['registered_voters'] * logistic(local[c][1], other_offset)) for c, row in cities}
    partisan_total = sum(row['registered_voters'] - others[c] for c, row in cities)
    target = shares['Republican'] / (shares['Democrat'] + shares['Republican'])
    low, high = -15., 15.
    for _ in range(70):
        offset = (low + high) / 2
        average = sum((row['registered_voters']-others[c]) * affiliation(local[c][0], offset) for c,row in cities) / max(1, partisan_total)
        if average < target:
            low = offset
        else:
            high = offset
    for city, row in cities:
        registered = row['registered_voters']
        other = others[city]
        rep = round((registered-other) * affiliation(local[city][0], (low+high)/2))
        lean = local[city][0]
        swing = round(registered * min(.40, 2*min(lean, 1-lean), .16 + .22*other/max(1, registered)))
        voting_rep = min(registered-swing, max(0, round(registered*lean-swing/2)))
        row.update(registered_democrats=registered-other-rep, registered_republicans=rep,
                   independents=other, not_in_modeled_electorate=row['population']-registered,
                   registration_is_modeled=True, election_democrats=registered-swing-voting_rep,
                   election_republicans=voting_rep, election_independents=swing)
    model.update(version=4, official_party_registration=False,
                 state_has_party_registration=world_id not in NO_PARTY_ROLLS,
                 state_has_voter_registration=world_id != 'north-dakota',
                 reference_party_shares=shares,
                 method='Modeled local affiliation, not official city rolls. Population-scaled enrollment and local unaffiliated shares vary by city; vote proxies are smoothed before calibration to the dated statewide reference or explicit game assumption. No forced 50/50 races. Voting preference and eligibility assumptions remain separate.',
                 election_method='Separate voting-preference buckets; unaffiliated voters may lean toward a party. Candidate scandals and Kansas ticket splitting affect votes, never registration.',
                 other_definition='Estimated unaffiliated and minor-party affiliation, not guaranteed neutral voters.')
    if world_id in NO_PARTY_ROLLS:
        model['sources'] = [{'note': 'Game affiliation assumption, not official party registration. North Dakota has no voter registration.' if world_id == 'north-dakota' else 'Game affiliation assumption: this state does not register voters by party.'}]
    return data, model


def install(sim, world_id):
    if world_id == 'norcal':
        return
    import voting_reference
    voting_reference.install(sim, world_id)
    sim.CITY_DATA, sim.REGISTRATION_MODEL = city_estimates(sim, world_id)
    original = sim.ensure_ideology_data
    def ensure(history):
        original(history)
        history['city_registration'] = sim.CITY_DATA
        history['registration_model'] = sim.REGISTRATION_MODEL
    sim.ensure_ideology_data = ensure
    def voters(city):
        row = sim.CITY_DATA[sim.CITY_TO_STATE[city]][city]
        return {'population': row['population'], 'registered_democrats': row['election_democrats'],
                'registered_republicans': row['election_republicans'], 'independents': row['election_independents']}
    sim.create_registered_voters = voters