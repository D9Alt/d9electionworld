"""Optional browser controls around the original engines, never replacement election formulas."""
import math
import random
import copy
import hashlib
from polling import sample_poll
import campaigns
import political_controls


def validate_scandal(value):
    value = float(value)
    if not math.isfinite(value) or not 0 <= value <= 100:
        raise ValueError('Scandal severity must be between 0 and 100')
    return value


def validate_fundraising(value):
    value = float(value)
    if not math.isfinite(value) or not 0 <= value <= 1_000_000_000:
        raise ValueError('Fundraising must be between $0 and $1 billion')
    return value


def fundraising_advantage(democratic, republican):
    """Diminishing campaign reach, capped at three percentage points either way."""
    d = validate_fundraising(democratic)
    r = validate_fundraising(republican)
    return .03 * (math.log1p(d/1000)-math.log1p(r/1000))/math.log1p(1_000_000)


def ticket_split_rate(world_id, candidate, opponent, city_lean):
    if world_id != 'kansas':
        return 0.0
    # A better local candidate can draw voters across party lines, independently per office.
    quality_gap = max(0, candidate.get('quality', 50) - opponent.get('quality', 50)) / 100
    ideology = candidate.get('ideology', {}).get('overall', 50)
    local_fit = max(0, 1 - abs(ideology - city_lean) / 100)
    return min(.12, .02 * local_fit + .10 * quality_gap)


def controlled_election(sim, world_id, democrat, republican, environment, incumbent=None,
                        office='Representative', cities=None, scandals=None):
    scandals = campaigns.settings(sim, [democrat, republican], office, scandals, cities)
    if democrat is None or republican is None:
        candidate = democrat or republican
        # Same fields the original engines return, so their own reporting works.
        electorate = [sim.create_registered_voters(city) for city in (cities or list(sim.CITY_TO_STATE))]
        registered = {k: sum(row.get(k, 0) for row in electorate) for k in ('registered_democrats', 'registered_republicans', 'independents')}
        total = round(.60*sum(registered.values())) if candidate else 0
        d_votes = total if democrat else 0
        r_votes = total if republican else 0
        result = {'democrat': democrat, 'republican': republican, 'winner': candidate,
                'winner_party': candidate['party'] if candidate else None, 'democratic_votes': d_votes, 'republican_votes': r_votes,
                'democratic_percent': 100 if democrat else 0, 'republican_percent': 100 if republican else 0,
                'margin': 100 if candidate else 0, 'original_democratic': registered['registered_democrats'],
                'original_republican': registered['registered_republicans'], 'original_independent': registered['independents'],
                'scandals': copy.deepcopy(scandals or {}), 'scandal_crossovers': {}, 'ticket_split_crossovers': {},
                'fundraising': {p: validate_fundraising((scandals or {}).get(p, {}).get('fundraising', 0)) for p in ('Democrat', 'Republican')},
                'election_type': 'Uncontested' if candidate else 'No candidates'}
        return campaigns.independent_result(result, scandals.get('Independent',{}).get('candidate'), environment)
    original = sim.create_registered_voters
    scandals = scandals or {}
    severity = {party: validate_scandal(scandals.get(party, {}).get('severity', 0)) for party in ('Democrat', 'Republican')}
    funds = {party: validate_fundraising(scandals.get(party, {}).get('fundraising', 0)) for party in ('Democrat', 'Republican')}
    campaign_shift = fundraising_advantage(funds['Democrat'], funds['Republican']) + .004*(democrat.get('endorsement_strength',0)-republican.get('endorsement_strength',0))
    moved = {'Democrat': 0, 'Republican': 0}
    split = {'Democrat': 0, 'Republican': 0}
    def voters(city):
        row = copy.deepcopy(original(city))
        d, r = row['registered_democrats'], row['registered_republicans']
        # Count likely crossover among affiliated voters, bounded by the preference bucket.
        registration = sim.CITY_DATA[sim.CITY_TO_STATE[city]][city]
        d_pool = min(d, registration.get('registered_democrats', d))
        r_pool = min(r, registration.get('registered_republicans', r))
        d_scandal = round(d_pool * .25 * (severity['Democrat']/100)**1.5)
        r_scandal = round(r_pool * .25 * (severity['Republican']/100)**1.5)
        lean = getattr(sim, 'CITY_PVI_REFERENCE', {}).get(city, 50)
        d_split = round(max(0, d_pool-d_scandal) * ticket_split_rate(world_id, republican, democrat, lean))
        r_split = round(max(0, r_pool-r_scandal) * ticket_split_rate(world_id, democrat, republican, lean))
        # Ideology strongly changes unaffiliated choice, rarely changes partisan bases.
        d_view = democrat.get('ideology', {}).get('overall',25)
        r_view = republican.get('ideology', {}).get('overall',75)
        fit_shift = max(-.20,min(.20,(abs(r_view-50)-abs(d_view-50))/250))
        unaffiliated = round(row.get('independents',0)*abs(fit_shift)) if world_id!='norcal' else 0
        if fit_shift>0:
            row['independents']-=unaffiliated;d+=unaffiliated
        elif fit_shift<0:
            row['independents']-=unaffiliated;r+=unaffiliated
        # Extremism occasionally alienates a small fraction of one's base.
        if world_id!='norcal':
            d_loss=round(d*.015*max(0,25-d_view)/25)
            r_loss=round(r*.015*max(0,r_view-75)/25)
            d=d-d_loss+r_loss;r=r-r_loss+d_loss
        row['registered_democrats'] = d-d_scandal-d_split+r_scandal+r_split
        row['registered_republicans'] = r-r_scandal-r_split+d_scandal+d_split
        influence = round((d+r+row.get('independents', 0))*abs(campaign_shift))
        if campaign_shift > 0:
            influence = min(influence, row['registered_republicans'])
            row['registered_republicans'] -= influence
            row['registered_democrats'] += influence
        elif campaign_shift < 0:
            influence = min(influence, row['registered_democrats'])
            row['registered_democrats'] -= influence
            row['registered_republicans'] += influence
        moved['Democrat'] += d_scandal
        moved['Republican'] += r_scandal
        split['Democrat'] += d_split
        split['Republican'] += r_split
        return row
    sim.create_registered_voters = voters
    try:
        # The original engines have no Attorney General tables; a nationwide
        # race reuses their national-office formula unchanged.
        engine_office = 'President' if office == 'Attorney General' else 'Representative' if office == 'Lieutenant Governor' else office
        result = sim.simulate_election(democrat, republican, environment, incumbent=incumbent, office=engine_office, cities=cities)
        result['scandals'] = copy.deepcopy(scandals)
        result['scandal_crossovers'] = moved
        result['ticket_split_crossovers'] = split
        result['fundraising'] = funds
        result = campaigns.independent_result(result, scandals.get('Independent',{}).get('candidate'), environment)
        return result
    finally:
        sim.create_registered_voters = original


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


def run(sim, action, environment=None, name=None, world_id='norcal', prepared=None, scandals=None, capture=None):
    """Retain exact engine vote totals in its JSON record; scope overrides to this cycle."""
    if prepared is not None and any(row.get('primary_pools') for row in prepared):
        import primaries
        primaries.resolve(sim, prepared, scandals or {})
    original_random = sim.random
    original_record = sim.record_election
    original_save_history = sim.save_history
    def save_history(history, *args, **kwargs):
        # Natural departures follow the same succession rules as user actions.
        for office,seat,p in list(political_controls.officers(history)):
            registry=history.get('politicians',{}).get(p['name'],p)
            if not political_controls.living(registry,sim.current_year):
                political_controls.vacate(history,p['name'],registry.get('death_year',sim.current_year),'Death')
        return original_save_history(history,*args,**kwargs)
    sim.save_history=save_history
    original_election = sim.simulate_election
    original_print_candidate = getattr(sim, 'print_candidate', None)
    original_print_race = getattr(sim, 'print_race', None)
    if original_print_candidate:
        def print_candidate(candidate, *args, **kwargs):
            if candidate is None:
                print('No candidate fielded')
                return
            return original_print_candidate(candidate, *args, **kwargs)
        sim.print_candidate = print_candidate
    if original_print_race:
        def print_race(title, result, *args, **kwargs):
            if result.get('winner') is None:
                print(title, '— no candidates; office vacant')
                return
            return original_print_race(title, result, *args, **kwargs)
        sim.print_race = print_race
    index = 0
    latest = None
    last_environment = [0.0]
    def election(democrat, republican, env, incumbent=None, office='Representative', cities=None):
        nonlocal index, latest
        last_environment[0] = env
        row = prepared[index] if prepared is not None else None
        if row is not None:
            if row['office'] != office or row['cities'] != cities:
                raise ValueError('Upcoming matchups changed; prepare the election again')
            democrat = copy.deepcopy(row['candidates'][0])
            republican = copy.deepcopy(row['candidates'][1])
            if incumbent and incumbent.get('name') not in {c['name'] for c in (democrat, republican) if c}:
                incumbent = None
        pair = [copy.deepcopy(democrat), copy.deepcopy(republican)]
        state = original_random.getstate()
        sim.simulate_election = original_election
        try:
            result = controlled_election(sim, world_id, democrat, republican, env, incumbent, office, cities,
                                         (scandals or {}).get(row['seatId'], {}) if row else {})
        finally:
            sim.simulate_election = election
        latest = {'office': office, 'cities': cities, 'candidates': pair, 'incumbent': copy.deepcopy(incumbent),
                  'rng': state, 'poll_seed': random.SystemRandom().getrandbits(64), 'result': copy.deepcopy(result),
                  'primary_results': copy.deepcopy(row.get('primary_results', {})) if row else {}}
        index += 1
        return result
    sim.simulate_election = election
    if environment is not None:
        strength = validate_environment(environment)
        sim.random = EnvironmentRandom(original_random, sim.ENVIRONMENTS, strength, name or 'Custom environment')

    def attorney_general_race(key):
        """One nationwide Attorney General, elected with the President every four years."""
        history = sim.history
        previous = history.get('attorney_general')
        incumbent = None
        if previous and previous.get('name'):
            person = history.get('politicians', {}).get(previous['name'], {})
            dead = person.get('death_year') is not None and int(person['death_year']) <= sim.current_year
            limited = sim.term_limit_reached(previous, 'President') if hasattr(sim, 'term_limit_reached') else previous.get('terms', 0) >= 2
            elsewhere = sim.find_current_office(previous['name'])[0] is not None
            if not (dead or person.get('retired') or limited or elsewhere):
                incumbent = previous
            else:
                for tenure in history.get('seat_history', {}).get(sim.office_seat_id('Attorney General', key), []):
                    if tenure.get('end_year') is None:
                        tenure['end_year'] = sim.current_year
                previous = None
        cities = list(sim.CITY_TO_STATE)
        pair = []
        for party in ('Democrat', 'Republican'):
            if incumbent and incumbent.get('party') == party:
                pair.append(copy.deepcopy(incumbent))
            else:
                city = sim.random.choice(cities)
                pair.append(sim.generate_candidate(party, 'Attorney General', sim.CITY_TO_STATE[city], city))
        result = sim.simulate_election(pair[0], pair[1], last_environment[0], incumbent, 'Attorney General', cities)
        winner = result.get('winner')
        result['incumbent_status'] = 'Open seat' if incumbent is None else 'Incumbent re-elected' if winner and winner.get('name') == incumbent['name'] else 'Incumbent defeated'
        if winner:
            if not (previous and previous.get('name') == winner['name']):
                sim.move_winner_to_new_office(winner, 'Attorney General')
            percent = result['democratic_percent'] if winner['party'] == 'Democrat' else result['republican_percent']
            store = {}
            sim.save_officeholder(store, key, winner, previous, 'Attorney General', sim.current_year + 4, percent)
            history['attorney_general'] = store[key]
        sim.record_election('Attorney General', key, result)

    def lieutenant_race(state):
        store=sim.history.setdefault('lieutenant_governors',{})
        previous=store.get(state)
        incumbent=previous if previous and political_controls.living(sim.history.get('politicians',{}).get(previous['name'],previous),sim.current_year) else None
        cities=list(sim.CITY_DATA[state])
        pair=[]
        for party in ('Democrat','Republican'):
            if incumbent and incumbent.get('party')==party:pair.append(copy.deepcopy(incumbent))
            else:
                city=sim.random.choice(cities)
                pair.append(sim.generate_candidate(party,'Lieutenant Governor',state,city))
        result=sim.simulate_election(*pair,last_environment[0],incumbent,'Lieutenant Governor',cities)
        winner=result.get('winner')
        if winner:
            if not previous or previous['name']!=winner['name']:sim.move_winner_to_new_office(winner,'Lieutenant Governor')
            from world_quirks import QUIRKS,next_governor_year
            sim.save_officeholder(store,state,winner,previous,'Lieutenant Governor',next_governor_year(QUIRKS.get(world_id,{}),sim.current_year),result.get('democratic_percent',0) if winner['party']=='Democrat' else result.get('republican_percent',0))
        sim.record_election('Lieutenant Governor',state,result)

    def record(office, key, result):
        seat_key = sim.office_seat_id(office, key)
        earlier = [r for r in sim.history.get('election_history', {}).get(seat_key, []) if r.get('year', 0) < sim.current_year]
        previous_party = earlier[-1].get('winner_party') if earlier else None
        if prepared is not None and latest is not None:
            for candidate in latest['candidates']:
                if candidate:
                    sim.history.setdefault('politicians', {}).setdefault(candidate['name'], copy.deepcopy(candidate))
        original_record(office, key, result)
        # Preserve independent votes and primary-only politicians in authoritative records.
        if latest and latest.get('primary_results'):
            for side in latest['primary_results'].values():
                for candidate in side.get('candidates',[]):
                    sim.history.setdefault('politicians',{}).setdefault(candidate['name'],copy.deepcopy(candidate))
        seat_id = sim.office_seat_id(office, key)
        if result.get('election_type')=='No candidates':
            store_key = {'Representative': 'representatives', 'Governor': 'governors', 'Senator': 'senators', 'Lieutenant Governor':'lieutenant_governors'}.get(office)
            if store_key:
                sim.history.get(store_key, {}).pop(key, None)
            elif office=='President':
                sim.history['president'] = None
            elif office=='Attorney General':
                sim.history['attorney_general'] = None
            for tenure in sim.history.get('seat_history', {}).get(seat_id, []):
                if tenure.get('end_year') is None:
                    tenure['end_year'] = sim.current_year
        if latest and latest.get('primary_results'):
            archive = sim.history.setdefault('primary_elections', {}).setdefault(seat_id, [])
            if not any(r['year'] == sim.current_year for r in archive):
                archive.append({'year': sim.current_year, 'office': office, 'seat': str(key), 'parties': copy.deepcopy(latest['primary_results'])})
        if capture is not None and latest is not None:
            capture.append({**latest, 'seatId': seat_id, 'seat': str(key), 'previous_party': previous_party})
        for race in sim.history.get('election_history', {}).get(seat_id, []):
            if race.get('year') != sim.current_year:
                continue
            if result.get('independent'):
                race['candidates'].append({**copy.deepcopy(result['independent']), 'percent':result['independent_percent'], 'votes':result['independent_votes']})
                race['independent_votes']=result['independent_votes']
            for field in ('democratic_votes', 'republican_votes'):
                if field in result:
                    race[field] = result[field]
            for field in ('scandals', 'scandal_crossovers', 'ticket_split_crossovers', 'fundraising'):
                race[field] = result.get(field, {})
            if latest and latest.get('primary_results'):
                race['primary_results'] = copy.deepcopy(latest['primary_results'])
            if all(field in race for field in ('democratic_votes', 'republican_votes')):
                race['total_votes'] = race['democratic_votes'] + race['republican_votes'] + result.get('independent_votes',0)
            for candidate in race.get('candidates', []):
                if candidate is not None:
                    field = {'Democrat': 'democratic_votes', 'Republican': 'republican_votes'}.get(candidate.get('party'))
                    if field in result:
                        candidate['votes'] = result[field]
        if office == 'President':
            attorney_general_race(key)
        elif office == 'Governor':
            lieutenant_race(key)

    sim.record_election = record
    try:
        return action()
    finally:
        sim.random = original_random
        sim.record_election = original_record
        sim.save_history = original_save_history
        sim.simulate_election = original_election
        if original_print_candidate:
            sim.print_candidate = original_print_candidate
        if original_print_race:
            sim.print_race = original_print_race


def forecast(sim, world_id, rows, environment, scandals):
    """Poll independent model draws, not the captured future election result or RNG."""
    state = random.getstate()
    polls = []
    try:
        for row in rows:
            primary_views = {}
            nominees = row['candidates']
            if row.get('primary_pools'):
                import primaries
                primary_views, nominees = primaries.preview(sim, row, scandals.get(row['seatId'], {}))
            seed = row.get('poll_seed')
            if seed is None:
                seed = int.from_bytes(hashlib.sha256((row['seatId'] + str(row['candidates'])).encode()).digest()[:8], 'big')
            support = 0
            independent_support = 0
            electorate = 0
            for draw in range(12):
                random.seed(seed + draw)
                d, r = copy.deepcopy(nominees)
                result = controlled_election(sim, world_id, d, r, environment, copy.deepcopy(row['incumbent']), row['office'], row['cities'], scandals.get(row['seatId'], {}))
                support += result['democratic_percent'] / 100
                independent_support += result.get('independent_percent',0)/100
                electorate = result['democratic_votes'] + result['republican_votes']
            support /= 12
            independent_support /= 12
            campaign = scandals.get(row['seatId'], {})
            severity = sum(validate_scandal(campaign.get(p, {}).get('severity', 0)) for p in ('Democrat', 'Republican'))/200
            funds = sum(validate_fundraising(campaign.get(p, {}).get('fundraising', 0)) for p in ('Democrat', 'Republican'))
            familiarity = sum(c['name'] == (row.get('incumbent') or {}).get('name') for c in row['candidates'] if c)/2
            # Uncertainty belongs to the survey, never to recorded election votes.
            undecided = min(.30, max(.05, .08+.10*(1-abs(2*support-1))+.05*(1-familiarity)+.04*severity-.04*math.log1p(funds/1000)/math.log1p(2_000_000)))
            poll_sources = []
            for index, label in enumerate(('Civic Survey', 'Regional Pulse', 'Electorate Lab')):
                source_seed = seed ^ (0x504F4C4C+index*7919)
                house_effect = random.Random(source_seed ^ 17).uniform(-.008, .008)
                source_poll = sample_poll(min(1, max(0, support+house_effect)), max(1, min((400, 600, 800)[index], electorate)), source_seed, undecided)
                if nominees[0] is None and nominees[1] is None:
                    source_poll.update(democratic_percent=0, republican_percent=0, undecided_percent=100)
                elif nominees[0] is None:
                    source_poll.update(democratic_percent=0, republican_percent=round(100-source_poll['undecided_percent'], 1))
                elif nominees[1] is None:
                    source_poll.update(republican_percent=0, democratic_percent=round(100-source_poll['undecided_percent'], 1))
                poll_sources.append({'source': label, 'simulated': True, **source_poll})
            poll = {key: round(sum(p[key] for p in poll_sources)/3, 1) for key in ('democratic_percent', 'undecided_percent')}
            poll['independent_percent'] = round(100*independent_support*(1-poll['undecided_percent']/100),1)
            poll['republican_percent'] = max(0,round(100-poll['democratic_percent']-poll['undecided_percent']-poll['independent_percent'], 1))
            for source in poll_sources:
                source['independent_percent']=round(100*independent_support*(1-source['undecided_percent']/100),1)
                source['republican_percent']=max(0,round(100-source['democratic_percent']-source['undecided_percent']-source['independent_percent'],1))
            poll.update(margin_of_error=max(p['margin_of_error'] for p in poll_sources), sample_size=sum(p['sample_size'] for p in poll_sources), confidence_level=95)
            campaigns.settings(sim,nominees,row['office'],scandals.get(row['seatId'],{}),row['cities'])
            independent = scandals.get(row['seatId'],{}).get('Independent',{}).get('candidate')
            polls.append({'seatId': row['seatId'], 'seat': row['seat'], 'office': row['office'],
                          'candidates': [{**c, 'isIncumbent': c['name'] == (row.get('incumbent') or {}).get('name')} for c in nominees if c],
                          'independent': independent,
                          'endorsement_options': [p for p in sim.history.get('politicians',{}).values() if political_controls.living(p,sim.history.get('year',2026)) and political_controls.experience(sim.history,p['name'])>0],
                          'previous_party': row.get('previous_party') or (row.get('incumbent') or {}).get('party'),
                          'poll': poll, 'poll_sources': poll_sources, 'primaries': primary_views, 'primary_done': bool(row.get('primary_done'))})
        return polls
    finally:
        random.setstate(state)