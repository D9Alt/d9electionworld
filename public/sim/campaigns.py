"""Bounded campaign effects. Independent deterministic automatic funds, no election RNG."""
import copy, hashlib, math
from political_controls import experience, living

def automatic_funds(candidate, office, population=1000):
    seed=int.from_bytes(hashlib.sha256((candidate['name']+office).encode()).digest()[:4],'big')/(2**32-1)
    return round((1000+population*8)*(0.5+candidate.get('quality',50)/100)*(0.7+seed)* (1+min(20,candidate.get('experience_years',0))/50))

def endorsement_strength(history, candidate, endorsements):
    score=0
    for e in endorsements or []:
        if isinstance(e,str):e={'name':e}
        if e.get('custom'):
            score+=max(-5,min(5,float(e.get('strength',1))))
            continue
        name=e.get('name'); person=history.get('politicians',{}).get(name,{})
        if not person or name==candidate['name'] or not living(person,history.get('year',2026)) or experience(history,name)<=0:continue
        if candidate.get('home_state')!=person.get('home_state'):weight=.25
        else:weight=1
        fit=1-abs(person.get('ideology',{}).get('overall',50)-candidate.get('ideology',{}).get('overall',50))/100
        score+=weight*fit*(1 if person.get('party')==candidate.get('party') else .5)
    return min(5,max(-5,score))

def settings(sim, candidates, office, supplied, cities):
    out=copy.deepcopy(supplied or {})
    population=sum(sim.CITY_DATA[sim.CITY_TO_STATE[c]][c]['population'] for c in (cities or list(sim.CITY_TO_STATE)))
    for candidate in candidates:
        if not candidate:continue
        candidate['experience_years']=experience(sim.history,candidate['name'])
        side=out.setdefault(candidate['party'],{})
        if side.get('fundraising') is None:side['fundraising']=candidate.get('fundraising',automatic_funds(candidate,office,population))
        candidate['fundraising']=side['fundraising']
        candidate['endorsement_strength']=endorsement_strength(sim.history,candidate,side.get('endorsements',candidate.get('endorsements',[])))
    return out

def independent_result(result, candidate, environment):
    if not candidate:return result
    candidate=copy.deepcopy(candidate); candidate['party']='Independent'
    total=result['democratic_votes']+result['republican_votes']
    quality=max(0,min(100,float(candidate.get('quality',50))))
    funds=max(0,min(1e9,float(candidate.get('fundraising',0))))
    share=min(.18,max(.01,.025+.0005*quality+.015*math.log1p(funds/1000)/math.log1p(1e6)))
    if not result.get('democrat') and not result.get('republican'):total=max(1,round(candidate.get('electorate',1000)*.60));share=1
    votes=round(total*share)
    ideology=candidate.get('ideology',{}).get('overall',50)
    from_d=min(result['democratic_votes'],round(votes*(1-ideology/100)))
    from_r=min(result['republican_votes'],votes-from_d)
    remainder=votes-from_d-from_r
    take=min(remainder,result['democratic_votes']-from_d);from_d+=take;from_r+=min(remainder-take,result['republican_votes']-from_r)
    result.update(democratic_votes=result['democratic_votes']-from_d,republican_votes=result['republican_votes']-from_r,independent_votes=votes,independent=candidate)
    if share!=1:votes=from_d+from_r;result['independent_votes']=votes
    counts=[result['democratic_votes'],result['republican_votes'],votes];total=sum(counts)
    percentages=[100*n/total if total else 0 for n in counts]
    pair=[result.get('democrat'),result.get('republican'),candidate]
    win=max(range(3),key=lambda i:counts[i]);ordered=sorted(percentages,reverse=True)
    result.update(democratic_percent=percentages[0],republican_percent=percentages[1],independent_percent=percentages[2],winner=pair[win],winner_party=pair[win]['party'] if pair[win] else None,margin=ordered[0]-ordered[1],election_type='Regular' if sum(c is not None for c in pair)>1 else 'Uncontested')
    return result
