"""Politician lifecycle and appointments around unchanged original engines."""
import copy, math
STORES = {'Representative':'representatives','Governor':'governors','Senator':'senators','Lieutenant Governor':'lieutenant_governors'}
SINGLES = {'President':'president','Vice President':'vice_president','Attorney General':'attorney_general'}

def living(person, year):
    return not (person.get('dead') or person.get('alive') is False or (person.get('death_year') is not None and person['death_year'] <= year))

def experience(history, name):
    return sum(max(0, (t.get('end_year') if t.get('end_year') is not None else history.get('year',2026))-t['start_year']) for rows in history.get('seat_history',{}).values() for t in rows if t.get('name')==name)

def officers(history):
    rows=[]
    for office,key in STORES.items():
        rows += [(office, seat, p) for seat,p in history.get(key,{}).items() if p]
    rows += [(office, p.get('home_state','Nation'), p) for office,key in SINGLES.items() if (p:=history.get(key))]
    return rows

def close(history, office, seat, name, year):
    for seat_id, entries in history.get('seat_history',{}).items():
        if seat_id.startswith(office+' | ') and (seat_id==office+' | '+seat or office in SINGLES):
            for entry in entries:
                if entry.get('name')==name and entry.get('end_year') is None: entry['end_year']=year

def place(history, office, seat, person, year, next_election, method):
    p=copy.deepcopy(person)
    p.update(office=office, first_elected=year, last_elected=year, next_election=next_election, terms=0, term_start=year, term_end=next_election, accession=method, completed_full_terms=0)
    if office in STORES: history.setdefault(STORES[office],{})[seat]=p
    else: history[SINGLES[office]]=p
    history.setdefault('politicians',{}).setdefault(p['name'],{}).update(p)
    history.setdefault('seat_history',{}).setdefault(office+' | '+seat,[]).append({**p,'start_year':year,'end_year':None})
    history.setdefault('government_events',[]).append({'year':year,'office':office,'seat':seat,'name':p['name'],'event':method})

def appoint_senator(history, state, seat, vacant, year, chosen=None):
    governor=history.get('governors',{}).get(state)
    if not governor or not living(history.get('politicians',{}).get(governor['name'],governor),year): return None
    occupied={p['name'] for _,_,p in officers(history)}
    candidates=[p for p in history.get('politicians',{}).values() if living(p,year) and not p.get('retired') and p.get('career_status') not in ('inactive','resigned') and p.get('home_state')==state and p['name'] not in occupied]
    if chosen:
        candidates=[p for p in candidates if p['name']==chosen]
        if not candidates: raise ValueError('Appointee must be living, active, unoccupied and resident in the state')
    if not candidates: return None
    def score(p):
        return (30 if p.get('party')==governor.get('party') else 0)+min(20,experience(history,p['name']))+.2*p.get('quality',50)-.15*abs(p.get('ideology',{}).get('overall',50)-governor.get('ideology',{}).get('overall',50))
    person=max(candidates,key=score)
    place(history,'Senator',seat,person,year,vacant.get('next_election',year+2),'Governor appointment')
    # Original special-election mechanism elects a replacement at the next cycle.
    history.setdefault('special_senate_elections',{})[seat]={'state':state,'seat':int(seat.rsplit('Seat ',1)[-1]),'term_end':vacant.get('next_election',year+2)}
    return person

def vacate(history, name, year, event, appoint=True):
    current=[row for row in officers(history) if row[2]['name']==name]
    for office,seat,p in current:
        close(history,office,seat,name,year)
        if office in STORES: history.get(STORES[office],{}).pop(seat,None)
        else: history[SINGLES[office]]=None
        history.setdefault('government_events',[]).append({'year':year,'office':office,'seat':seat,'name':name,'event':event})
        if office=='Governor':
            lg=history.get('lieutenant_governors',{}).pop(seat,None)
            if lg and living(history.get('politicians',{}).get(lg['name'],lg),year):
                close(history,'Lieutenant Governor',seat,lg['name'],year)
                place(history,'Governor',seat,lg,year,p.get('next_election',year+2),'Lieutenant governor succession')
        elif office=='President':
            vp=history.get('vice_president')
            if vp and living(history.get('politicians',{}).get(vp['name'],vp),year):
                close(history,'Vice President',vp.get('home_state','Nation'),vp['name'],year)
                history['vice_president']=None
                place(history,'President',seat,vp,year,p.get('next_election',year+2),'Vice presidential succession')
        elif office=='Senator' and appoint:
            appoint_senator(history,seat.split(' | Seat ')[0],seat,p,year)
    return current

def mutate(sim, history, options):
    history=copy.deepcopy(history)
    year=history['year']; action=options['action']; name=options.get('name')
    people=history.setdefault('politicians',{})
    for _,_,p in officers(history): people.setdefault(p['name'],copy.deepcopy(p))
    if action in ('create','edit'):
        patch=copy.deepcopy(options.get('person',{})); new_name=patch.get('name',name)
        if not isinstance(new_name,str) or not new_name.strip(): raise ValueError('A politician needs a name')
        if action=='create' and new_name in people: raise ValueError('That name already belongs to a politician')
        if action=='edit' and name not in people: raise ValueError('Politician not found')
        if action=='edit' and new_name!=name and new_name in people: raise ValueError('That name is already in use')
        city=patch.get('home_city',people.get(name,{}).get('home_city'))
        if city not in sim.CITY_TO_STATE: raise ValueError('Choose a city in this world')
        party=patch.get('party',people.get(name,{}).get('party','Independent'))
        if party not in ('Democrat','Republican','Independent'): raise ValueError('Choose Democrat, Republican or Independent')
        quality=float(patch.get('quality',50))
        if not math.isfinite(quality) or not 0<=quality<=100: raise ValueError('Quality must be 0–100')
        ideology=patch.get('ideology',{})
        for v in ideology.values():
            if isinstance(v,(int,float)) and (not math.isfinite(v) or not 0<=v<=100): raise ValueError('Views must be 0–100')
        birth=int(patch.get('birth_year',year-40))
        if not year-110<=birth<=year-18: raise ValueError('Politicians must be 18–110 years old')
        if action=='create':
            p=sim.generate_candidate(party,'Representative',sim.CITY_TO_STATE[city],city)
        else: p=copy.deepcopy(people[name])
        p.update(patch,name=new_name,home_city=city,home_state=sim.CITY_TO_STATE[city],party=party,quality=quality,birth_year=birth,age=year-birth)
        if name and name!=new_name: people.pop(name,None)
        people[new_name]=p
        for office,seat,holder in officers(history):
            if holder['name']==name:
                # Office geography is immutable while serving, even when the home city is edited.
                holder.update(p)
        if name and name!=new_name:
            for key in ('seat_history','election_history','primary_elections'):
                for rows in history.get(key,{}).values():
                    for row in rows:
                        if row.get('name')==name: row['name']=new_name
                        if row.get('winner')==name: row['winner']=new_name
                        for c in row.get('candidates',[]):
                            if c and c.get('name')==name:c['name']=new_name
                        for r in row.get('parties',{}).values():
                            if r.get('winner')==name:r['winner']=new_name
                            for c in r.get('candidates',[]):
                                if c.get('name')==name:c['name']=new_name
    elif action in ('death','resign'):
        if name not in people: raise ValueError('Politician not found')
        p=people[name]
        if action=='death':p.update(death_year=year,alive=False,career_status='deceased')
        else:p.update(retired=True,career_status='resigned')
        vacate(history,name,year,'Death' if action=='death' else 'Resignation')
    elif action=='appoint':
        seat=options['seat'];state=seat.split(' | Seat ')[0]
        if history.get('senators',{}).get(seat): raise ValueError('The Senate seat is occupied')
        pending=history.get('special_senate_elections',{}).get(seat,{})
        appoint_senator(history,state,seat,{'next_election':pending.get('term_end',year+2)},year,name)
    else: raise ValueError('Unknown action')
    return history

def install(sim):
    original_all=sim.all_officeholders
    def all_officeholders():
        rows=list(original_all())
        rows += [('lieutenant_governors',s,p) for s,p in sim.history.get('lieutenant_governors',{}).items() if p]
        if sim.history.get('attorney_general'):rows.append(('attorney_general','Nation',sim.history['attorney_general']))
        return rows
    sim.all_officeholders=all_officeholders
    original_remove=sim.remove_person_from_all_offices
    def remove(name):
        vacant=[r for r in officers(sim.history) if r[2]['name']==name]
        original_remove(name)
        for office,seat,p in vacant:
            if office=='Governor':
                lg=sim.history.get('lieutenant_governors',{}).pop(seat,None)
                if lg:
                    close(sim.history,'Lieutenant Governor',seat,lg['name'],sim.current_year)
                    place(sim.history,'Governor',seat,lg,sim.current_year,p['next_election'],'Lieutenant governor succession')
            elif office=='Lieutenant Governor':
                sim.history.get('lieutenant_governors',{}).pop(seat,None);close(sim.history,office,seat,name,sim.current_year)
            elif office=='Attorney General':
                sim.history['attorney_general']=None;close(sim.history,office,seat,name,sim.current_year)
    sim.remove_person_from_all_offices=remove
    original_resign=sim.senator_resigns_for_new_office
    def senator_resigns(person):
        seat=next((s for o,s,p in officers(sim.history) if o=='Senator' and p['name']==person['name']),None)
        old=copy.deepcopy(sim.history.get('senators',{}).get(seat,{}))
        original_resign(person)
        if seat:appoint_senator(sim.history,seat.split(' | Seat ')[0],seat,old,sim.current_year)
    sim.senator_resigns_for_new_office=senator_resigns
