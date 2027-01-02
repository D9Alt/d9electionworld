"""Fictional input adapter, never installed in NorCal. No measured election data."""
import copy, json, math, os
with open(os.path.join(os.path.dirname(__file__), 'fictional_patterns.json')) as f:
    PATTERNS = json.load(f)

def city_estimates(sim, world_id):
    config = PATTERNS.get(world_id, {})
    values = config.get('values', getattr(sim, 'CITY_PVI_REFERENCE', {}))
    sim.CITY_PVI_REFERENCE = copy.deepcopy(values)
    data = copy.deepcopy(sim.CITY_DATA)
    for state, cities in data.items():
        for city, row in cities.items():
            population = row['population']
            n = round(population*.66)
            r = min(.95, max(.05, values.get(city, 50)/100))
            other = round(n*.30)
            rep = round((n-other)*(.5+.65*(r-.5)))
            swing = round(n*min(.30,2*min(r,1-r)))
            voting_rep = min(n-swing, max(0, round(n*r-swing/2)))
            row.update(registered_voters=n, registered_democrats=n-other-rep, registered_republicans=rep,
                       independents=other, election_democrats=n-swing-voting_rep, election_republicans=voting_rep,
                       election_independents=swing, registration_is_modeled=True, not_in_modeled_electorate=population-n)
    return data, {'version':5, 'official_party_registration':False, 'method':config.get('method','Fictional place-type patterns'),
                  'sources':[], 'reference_party_shares':{'Democrat':.35,'Republican':.35,'Other':.30},
                  'election_method':'Game patterns, not real election returns. Registration is separate from voting preferences.'}
