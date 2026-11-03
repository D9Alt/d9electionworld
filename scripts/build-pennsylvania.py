"""Build Pennsylvania assets from a WorldBox save and the shared Python engine."""
import ast
import collections
import gzip
import importlib.util
import json
import pathlib
import sys
import zlib
import importlib
shared = importlib.import_module('worldbox-assets')

ROOT = pathlib.Path(__file__).resolve().parents[1]
world = json.loads(zlib.decompress(pathlib.Path(sys.argv[1]).read_bytes()))
kingdoms = {k['id']: k for k in world['kingdoms']}
# WorldBox omits zero-valued serialized coordinates and health defaults.
population = collections.Counter(a.get('cityID') for a in world['actors_data']
    if a.get('asset_id') == 'human' and a.get('health', 1) > 0)
AMISH = 'Amish Autonomous Region'
# Explicit game estimates, not measured Pennsylvania registration statistics.
REPUBLICAN_LEAN = {
    'Lancaster': 65, 'Philadelphia': 20, 'Reading': 35, 'Allentown': 40,
    'Hershey': 45, 'Bethlehem': 40, 'Scranton': 40, 'Wilkes-Barre': 45,
    'Williamsport': 55, 'Harrisburg': 25, 'Lock Haven': 55, 'Lewistown': 65,
    'State College': 30, 'York': 40, 'Shinglehouse': 70, 'Chambersburg': 60,
    'Clearfield': 65, 'Altoona': 60, 'St. Marys': 65, 'Bedford': 70,
    'Warren': 60, 'Du Bois': 65, 'Indiana': 50, 'Somerset': 70,
    'Johnstown': 50, 'Clarion': 60, 'Connellsville': 60, 'Waynesburg': 65,
    'Uniontown': 55, 'Corry': 65, 'Pittsburgh': 25, 'New Castle': 55,
    'Erie': 40, 'Butler': 60, 'Bethel Park': 50,
}

def boundary(cells):
    edges = set()
    for x, y in cells:
        corners = [(x,y),(x+1,y),(x+1,y+1),(x,y+1)]
        for a,b in zip(corners,corners[1:]+corners[:1]):
            if (b,a) in edges: edges.remove((b,a))
            else: edges.add((a,b))
    rings=[]
    while edges:
        a,b=min(edges); edges.remove((a,b)); ring=[a,b]
        while b != a:
            options=sorted(e for e in edges if e[0]==b)
            if not options: raise ValueError('Open city boundary')
            edge=options[0];edges.remove(edge);b=edge[1];ring.append(b)
        rings.append(ring)
    return ' '.join('M '+' L '.join(f'{x},{y}' for x,y in ring[:-1])+' Z' for ring in rings)

paths={};data={};rows=[];cities={};all_cells=set()
HEIGHT=48
for c in world['cities']:
    city=c['name'];state=kingdoms[c['kingdomID']]['name'];pop=population[c['id']]
    cells={(z.get('x',0), HEIGHT-1-z.get('y',0)) for z in c['zones']}
    if all_cells & cells: raise ValueError('Overlapping city zones')
    all_cells |= cells
    center=(sum(x+.5 for x,y in cells)/len(cells),sum(y+.5 for x,y in cells)/len(cells))
    # Keep labels inside a city's occupied zones rather than inside concavities.
    x,y=min(cells,key=lambda p:(p[0]+.5-center[0])**2+(p[1]+.5-center[1])**2)
    paths[city]={'d':boundary(cells),'cx':x+.5,'cy':y+.5}
    independent=round(pop*.24)
    rep=round((pop-independent)*REPUBLICAN_LEAN[city]/100)
    data.setdefault(state,{})[city]={'population':pop,'registered_republicans':rep,
        'registered_democrats':pop-independent-rep,'independents':independent}
    # Religion is a game estimate, not inferred from actors' opaque religion IDs.
    weights=[.10,.25,.10,.15,.10,.30]
    counts=[round(pop*w) for w in weights[:-1]];counts.append(pop-sum(counts))
    rows.append((city,state,pop,counts,35))

states={s:list(cs) for s,cs in data.items()}
full_states=[s for s in states if s!=AMISH]
schedule={i:[] for i in range(3)}
for i,state in enumerate(full_states):
    schedule[i%3].append((state,1));schedule[(i+1)%3].append((state,2))

source=(ROOT/'public/sim/Texas_Simulator_Full.py').read_text()
tree=ast.parse(source); replacements=[]
assignments={'RELIGION_ROWS':rows,'CITY_PVI_REFERENCE':REPUBLICAN_LEAN,'CITY_DATA':data,
    'SENATE_SCHEDULE':schedule,'CITY_SVG_PATHS':{c:p['d'] for c,p in paths.items()},
    'SVG_VIEW_W':88,'SVG_VIEW_H':48,'TEXAS_HISPANIC_SHARE':{},'TEXAS_STATEWIDE_HISPANIC_SHARE':0}
name_function='''def generate_unique_name(home_city=None):
    is_dutch = CITY_TO_STATE.get(home_city) == AMISH_AUTONOMOUS_REGION
    for attempt in range(10000):
        gender = random.choice(["Male", "Female"])
        if is_dutch:
            first = random.choice(DUTCH_MALE_NAMES if gender == "Male" else DUTCH_FEMALE_NAMES)
            last = random.choice(DUTCH_LAST_NAMES)
        else:
            first = random.choice(MALE_NAMES if gender == "Male" else FEMALE_NAMES)
            last = random.choice(LAST_NAMES)
        name = first + " " + last
        if name not in history["politicians"]:
            return name, gender
    return first + " " + last + " " + str(random.randint(100000,999999)), gender
'''
for node in tree.body:
    if isinstance(node,ast.Assign):
        for t in node.targets:
            if isinstance(t,ast.Name) and t.id in assignments:
                replacements.append((node.lineno,node.end_lineno,t.id+' = '+repr(assignments[t.id])))
    if isinstance(node,ast.FunctionDef) and node.name=='generate_unique_name':
        replacements.append((node.lineno,node.end_lineno,name_function))
lines=source.splitlines()
for start,end,text in sorted(replacements,reverse=True):lines[start-1:end]=text.splitlines()
source='\n'.join(lines)+'\n'
source=source.replace('Republic of Texas','Republic of Pennsylvania').replace('REPUBLIC OF TEXAS','REPUBLIC OF PENNSYLVANIA').replace('Texas.json','Pennsylvania.json')
source=source.replace('def generate_unique_name(home_city=None):', '''AMISH_AUTONOMOUS_REGION = "Amish Autonomous Region"
DUTCH_MALE_NAMES = ["Amos","Eli","Samuel","Jacob","Isaac","Levi","Jonas","Moses","Daniel","Abraham","Benjamin","Ezra"]
DUTCH_FEMALE_NAMES = ["Anna","Mary","Sarah","Rebecca","Esther","Ruth","Hannah","Lydia","Susanna","Barbara","Fannie","Naomi"]
DUTCH_LAST_NAMES = ["Stoltzfus","Beiler","Yoder","Lapp","Esh","Glick","Fisher","King","Miller","Zook","Kauffman","Hostetler","Stauffer","Mast"]
def generate_unique_name(home_city=None):''')
source=source.replace(' name, gender = generate_unique_name(home_city)', ' if home_city is None:\n     home_city, home_state = random_city_state()\n name, gender = generate_unique_name(home_city)')
source=source.replace(' key = senate_key(\n     state,\n     seat\n )',' if state == AMISH_AUTONOMOUS_REGION:\n     raise ValueError("Amish Autonomous Region has no Senate seats")\n key = senate_key(\n     state,\n     seat\n )')
source=shared.install_registration(source, shared.registration_source(data, REPUBLICAN_LEAN,
    .436, .405, .159, .78, .80,
    [{'date':'2024-11-05','url':'https://www.pa.gov/content/dam/copapwp-pagov/en/dos/resources/voting-and-elections/voting-and-election-statistics/voter-registration-statistics/2024%20Election%20Nov..pdf'}]))
source=source.replace('Republic of Texas election simulator - generated from the NorCal simulator system for the Texas WorldBox world.', 'Pennsylvania election simulator adapted from the shared Python engine; geography extracted from WorldBox.')
source=source.replace('texas_election_map_', 'pennsylvania_election_map_')
source=source.replace('Texas', 'Pennsylvania')
source=source.replace(' history = load_history()', ''' history = load_history()
 # An autonomous region cannot create regular or special Senate elections.
 for key, special in list(history["special_senate_elections"].items()):
     if special.get("state") == AMISH_AUTONOMOUS_REGION:
         del history["special_senate_elections"][key]''')
source=source.replace('"Republican / (Republican + Democratic) share of the 2024 county presidential vote, city-adjusted; "\n            "registration is modeled because Texas has no party registration"','"Assigned Pennsylvania game registration estimates, not official city registration statistics."')
path=ROOT/'public/sim/Pennsylvania_Simulator.py';path.write_text(source)
spec=importlib.util.spec_from_file_location('pa_build',path);sim=importlib.util.module_from_spec(spec);spec.loader.exec_module(sim)
history=sim.default_history();sim.ensure_ideology_data(history)
history['geography_source']={'format':'WorldBox','cities':35,'population':sum(population.values()),
    'population_method':'Saved human actors assigned to cities, excluding explicit nonpositive health; default fields honored.',
    'registration_source':'Statewide-reference-calibrated estimates; local affiliation and eligibility are modeled, not official city registration data.'}
out=ROOT/'public/data/pennsylvania';out.mkdir(parents=True,exist_ok=True)
def save(name,obj): (out/(name+'.json.gz')).write_bytes(gzip.compress(json.dumps(obj,separators=(',',':')).encode(),mtime=0))
save('seed',history);save('elections',{k:history[k] for k in ['year','election_history','past_elections','city_pvi']})
save('people',{});save('political',{k:history[k] for k in ['seat_history','all_officeholders','representatives','governors','senators','president','vice_president']})
save('properties',{'info':{'available':False},'cities':{}})
for state,cs in sim.CITY_DATA.items():
    for city,d in cs.items(): cities[city]={**d,'city':city,'state':state,'pvi':100-REPUBLICAN_LEAN[city]}
save('cities',cities)
(ROOT/'src/lib/pennsylvania-geo.ts').write_text('// Extracted from WorldBox occupied city zones, flipped to SVG coordinates.\nexport const CITY_PATHS = '+json.dumps(paths)+';\nexport const STATES = '+json.dumps(states)+';\n')
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 88 48">']
import html
for state,cs in states.items():
    svg.append('<g data-state="'+html.escape(state)+'">')
    for city in cs: svg.append('<path id="'+html.escape(city)+'" d="'+paths[city]['d']+'" fill="none" stroke="currentColor" stroke-width="0.1"><title>'+html.escape(city+' · '+state)+'</title></path>')
    svg.append('</g>')
svg.append('</svg>');(ROOT/'public/sim/Pennsylvania_Cities.svg').write_text('\n'.join(svg))
print('Pennsylvania:',len(cities),'cities;',sum(population.values()),'residents;',len(full_states),'full states; Amish governor/House, no Senate.')