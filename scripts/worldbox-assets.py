"""Shared, deterministic WorldBox geometry and registration estimates."""
import math


def boundary(cells):
    edges = set()
    for x, y in cells:
        corners = [(x, y), (x+1, y), (x+1, y+1), (x, y+1)]
        for a, b in zip(corners, corners[1:] + corners[:1]):
            if (b, a) in edges:
                edges.remove((b, a))
            else:
                edges.add((a, b))
    rings = []
    while edges:
        a, b = min(edges)
        edges.remove((a, b))
        ring = [a, b]
        while b != a:
            options = sorted(e for e in edges if e[0] == b)
            if not options:
                raise ValueError('Open city boundary')
            edge = options[0]
            edges.remove(edge)
            b = edge[1]
            ring.append(b)
        rings.append(ring)
    return ' '.join('M ' + ' L '.join(f'{x},{y}' for x,y in r[:-1]) + ' Z' for r in rings)


def registration_source(data, leans, dem_share, rep_share, other_share, adult_share, adult_enrollment, sources):
    """Fit local estimated affiliation to a dated statewide roll, not voting share.

    Saved WorldBox residents have no measured voter eligibility or affiliation.
    Eligibility/enrollment are transparent assumptions; local registration is
    a smoothed estimate calibrated to statewide proportions, not city records.
    Election preference retains its separate original neutral-independent model.
    """
    cities = [(city, d['population']) for cs in data.values() for city, d in cs.items()]
    rate = adult_share * adult_enrollment
    target = rep_share / (dem_share + rep_share)
    def local(city, offset):
        p = max(.01, min(.99, leans[city]/100))
        return 1 / (1 + math.exp(-(0.65 * math.log(p/(1-p)) + offset)))
    low, high = -12., 12.
    total = sum(round(pop * rate) for city, pop in cities)
    for _ in range(80):
        offset = (low+high)/2
        average = sum(round(pop*rate)*local(city, offset) for city,pop in cities)/total
        if average < target:
            low = offset
        else:
            high = offset
    offset = (low+high)/2
    model = {
        'version': 2, 'official_party_registration': False,
        'state_has_party_registration': True, 'modeled_enrollment_rate': rate,
        'assumed_adult_share': adult_share, 'assumed_adult_enrollment': adult_enrollment,
        'reference_party_shares': {'Democrat': dem_share, 'Republican': rep_share, 'Other': other_share},
        'sources': sources,
        'method': 'Dated statewide registration shares calibrated to the saved world population; local affiliation is a smoothed game estimate, not official city records. Adult share and adult enrollment are assumptions. Voting preference is modeled separately.',
        'other_definition': 'Unaffiliated and minor-party registrations combined; not all are Independent Party members.',
        'election_method': 'Separate city voting-preference buckets preserve local partisan lean with neutral independents; affiliation is not treated as a guaranteed vote.',
    }
    return f'''MODELED_ENROLLMENT_RATE = {rate!r}
REGISTRATION_MODEL = {model!r}
REGISTRATION_REPUBLICAN_SHARES = { {c: local(c, offset) for c,p in cities}!r}
REGISTRATION_OTHER_SHARE = {other_share!r}
def modeled_city_registration(data, republican_share, affiliation_share=None):
    population = data["population"]
    registered = round(population * MODELED_ENROLLMENT_RATE)
    other = round(registered * REGISTRATION_OTHER_SHARE)
    republican = round((registered-other) * (affiliation_share if affiliation_share is not None else {target!r}))
    # These separate buckets feed the existing Python election engine.
    lean = max(0., min(1., republican_share/100))
    independent = round(registered * min(.24, 2*min(lean,1-lean)))
    voting_republicans = max(0, min(registered-independent, round(registered*lean-independent/2)))
    return {{"population": population, "registered_voters": registered,
        "not_in_modeled_electorate": population-registered,
        "registered_democrats": registered-other-republican,
        "registered_republicans": republican, "independents": other,
        "registration_is_modeled": True,
        "election_democrats": registered-independent-voting_republicans,
        "election_republicans": voting_republicans, "election_independents": independent}}
'''


def install_registration(source, registration):
    import ast
    tree = ast.parse(source)
    func = next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='modeled_city_registration')
    lines = source.splitlines()
    # Remove the old rate assignment and replace the complete function together.
    start = next(n.lineno for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MODELED_ENROLLMENT_RATE' for t in n.targets))
    lines[start-1:func.end_lineno] = registration.splitlines()
    source = '\n'.join(lines)+'\n'
    source = source.replace('modeled_city_registration(_data, CITY_PVI_REFERENCE[_city])', 'modeled_city_registration(_data, CITY_PVI_REFERENCE[_city], REGISTRATION_REPUBLICAN_SHARES[_city])')
    tree = ast.parse(source)
    ensure = next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='ensure_ideology_data')
    meta = next(n for n in ensure.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Subscript) and isinstance(n.targets[0].slice,ast.Constant) and n.targets[0].slice.value=='registration_model')
    lines = source.splitlines()
    lines[meta.lineno-1:meta.end_lineno] = ['    history_data["registration_model"] = REGISTRATION_MODEL']
    source = '\n'.join(lines)+'\n'
    # Only election adapter and baseline labels use the voting-preference buckets.
    tree = ast.parse(source)
    voter = next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='create_registered_voters')
    lines = source.splitlines()
    text = '\n'.join(lines[voter.lineno-1:voter.end_lineno])
    for key in ['democrats','republicans']:
        text = text.replace('data[\n         "registered_'+key+'"', 'data[\n         "election_'+key+'"')
    text = text.replace('data[\n         "independents"', 'data[\n         "election_independents"')
    lines[voter.lineno-1:voter.end_lineno] = text.splitlines()
    source = '\n'.join(lines)+'\n'
    source = source.replace('data["registered_democrats"]', 'data["election_democrats"]').replace('data["registered_republicans"]', 'data["election_republicans"]')
    source = source.replace('"Republican / (Republican + Democratic) share of the 2024 county presidential vote, city-adjusted; "\n            "registration is modeled because Texas has no party registration"', 'REGISTRATION_MODEL["method"]')
    return source