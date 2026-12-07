"""Generate Louisiana Python simulator and browsing assets from WorldBox."""
import ast
import collections
import gzip
import html
import importlib
import importlib.util
import json
import pathlib
import re
import sys
import zlib

shared = importlib.import_module('worldbox-assets')
ROOT = pathlib.Path(__file__).resolve().parents[1]
world = json.loads(zlib.decompress(pathlib.Path(sys.argv[1]).read_bytes()))
kingdoms = {k['id']:k['name'] for k in world['kingdoms']}
population = collections.Counter(a.get('cityID') for a in world['actors_data'] if a.get('asset_id')=='human' and a.get('health',1)>0)
# Assigned city voting-preference estimates, NOT measured registration or results.
LEANS = {'Baton Rouge':35,'Lafayette':60,'Opelousas':40,'Shreveport':40,
    'Slidell':65,'Vivian':65,'New Iberia':55,'Mansfield':50,'Venice':80,
    'Lake Charles':55,'New Orleans':18,'Many':75,'Ville Platte':45,'Jena':80,
    'Sulphur':75,'Marksville':55,'Bastrop':40,'Alexandria':45,'Grand Isle':80,
    'Ferriday':35,'Winnsboro':65,'Tallulah':35,'Natchitoches':45,'Jonesboro':60,
    'Martin':75,'Spearsville':80,'Springhill':70,'Minden':60,'Ruston':60,
    'Monroe':40,'Pleasant Hill':75,'Saint Joseph':50}
LEANS = globals().get('LEANS_OVERRIDE', LEANS)
WORLD_NAME = globals().get('WORLD_NAME', 'Louisiana')
WORLD_ID = globals().get('WORLD_ID', WORLD_NAME.lower())
REFERENCE = globals().get('REFERENCE', (.384,.340,.276,.78,.85,
    [{'date':'2024-02-01','url':'https://electionstatistics.sos.la.gov/Data/Registration_Statistics/statewide/2024_0201_sta_comb.pdf'}]))
zones = [z for c in world['cities'] for z in c['zones']]
WIDTH = max(z.get('x',0) for z in zones)+1
HEIGHT = max(z.get('y',0) for z in zones)+1
paths = {}; data = {}; rows = []; occupied = set()
for c in world['cities']:
    city=c['name']; state=kingdoms[c['kingdomID']]; pop=population[c['id']]
    cells={(z.get('x',0),HEIGHT-1-z.get('y',0)) for z in c['zones']}
    if occupied & cells: raise ValueError('Overlapping city zones')
    occupied |= cells
    center=(sum(x+.5 for x,y in cells)/len(cells),sum(y+.5 for x,y in cells)/len(cells))
    x,y=min(cells,key=lambda p:(p[0]+.5-center[0])**2+(p[1]+.5-center[1])**2)
    paths[city]={'d':shared.boundary(cells),'cx':x+.5,'cy':y+.5}
    data.setdefault(state,{})[city]={'population':pop,'independents':round(pop*.24)}
    # Religion estimates remain explicitly fictional; WorldBox IDs aren't census data.
    counts=[round(pop*w) for w in [.1,.25,.1,.15,.1]];counts.append(pop-sum(counts))
    rows.append((city,state,pop,counts,35))
states={s:list(cs) for s,cs in data.items()}
schedule={i:[] for i in range(3)}
for i,state in enumerate(states):
    schedule[i%3].append((state,1));schedule[(i+1)%3].append((state,2))
source=(ROOT/'public/sim/Texas_Simulator_Full.py').read_text()
assignments={'RELIGION_ROWS':rows,'CITY_PVI_REFERENCE':LEANS,'CITY_DATA':data,
    'SENATE_SCHEDULE':schedule,'CITY_SVG_PATHS':{c:p['d'] for c,p in paths.items()},
    'SVG_VIEW_W':WIDTH,'SVG_VIEW_H':HEIGHT,'TEXAS_HISPANIC_SHARE':{},'TEXAS_STATEWIDE_HISPANIC_SHARE':0}
assignments['CITY_CULTURE_WEIGHTS'] = globals().get('CITY_CULTURE_WEIGHTS', {})
assignments['CULTURAL_NAME_POOLS'] = globals().get('CULTURAL_NAME_POOLS', {})
replacements=[]
name_function='''def generate_unique_name(home_city=None):
    for _ in range(10000):
        gender = random.choice(["Male", "Female"])
        first = random.choice(MALE_NAMES if gender == "Male" else FEMALE_NAMES)
        name = first + " " + random.choice(LAST_NAMES)
        if name not in history["politicians"]:
            return name, gender
    return "Politician " + str(random.randint(100000,999999)), gender
'''
for node in ast.parse(source).body:
    if isinstance(node,ast.Assign):
        for t in node.targets:
            if isinstance(t,ast.Name) and t.id in assignments:
                replacements.append((node.lineno,node.end_lineno,t.id+' = '+repr(assignments[t.id])))
    if isinstance(node,ast.FunctionDef) and node.name=='generate_unique_name':
        replacements.append((node.lineno,node.end_lineno,name_function))
lines=source.splitlines()
for start,end,text in sorted(replacements,reverse=True): lines[start-1:end]=text.splitlines()
source='\n'.join(lines)+'\n'
source += '\nCITY_CULTURE_WEIGHTS = '+repr(assignments['CITY_CULTURE_WEIGHTS'])+'\nCULTURAL_NAME_POOLS = '+repr(assignments['CULTURAL_NAME_POOLS'])+'\n'
source=shared.install_registration(source, shared.registration_source(data,LEANS,*REFERENCE))
if globals().get('UNLIMITED_EXECUTIVES', False):
    nodes = [node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef) and node.name == 'term_limit_reached']
    for node in reversed(nodes):
        lines = source.splitlines()
        lines[node.lineno-1:node.end_lineno] = ['def term_limit_reached(person, office):', '    """South Carolina has no presidential or gubernatorial term limits."""', '    return False']
        source = '\n'.join(lines) + '\n'
source=source.replace('Texas',WORLD_NAME).replace('TEXAS',WORLD_NAME.upper()).replace('texas_election_map_', WORLD_ID+'_election_map_')
# world_quirks.py may supply a governor schedule; the default is the original one.
source, patched = re.subn(r'governor_year = \(\n\s*current_year % 4 != 0\n\s*\)', 'governor_year = globals().get("governor_election_year", lambda year: year % 4 != 0)(current_year)', source)
assert patched == 1
path=ROOT/f'public/sim/{WORLD_NAME}_Simulator.py';path.write_text(source)
spec=importlib.util.spec_from_file_location('la_build',path);sim=importlib.util.module_from_spec(spec);spec.loader.exec_module(sim)
history=sim.default_history();sim.ensure_ideology_data(history)
history['geography_source']={'format':'WorldBox','cities':len(paths),'population':sum(population[c['id']] for c in world['cities']),
    'population_method':'Living saved human actors assigned to cities; omitted health uses the default positive value.',
    'voting_preference_source':'Assigned city game estimates, not official results.',
    'registration_source':'Dated statewide registration reference; local affiliation and eligibility are estimated.'}
out=ROOT/f'public/data/{WORLD_ID}';out.mkdir(parents=True,exist_ok=True)
def save(name,obj): (out/(name+'.json.gz')).write_bytes(gzip.compress(json.dumps(obj,separators=(',',':')).encode(),mtime=0))
save('seed',history);save('elections',{k:history[k] for k in ['year','election_history','past_elections','city_pvi']})
save('people',{});save('political',{k:history[k] for k in ['seat_history','all_officeholders','representatives','governors','senators','president','vice_president']})
save('properties',{'info':{'available':False},'cities':{}})
save('cities',{c:{**d,'city':c,'state':s,'pvi':100-LEANS[c]} for s,cs in sim.CITY_DATA.items() for c,d in cs.items()})
(ROOT/f'src/lib/{WORLD_ID}-geo.ts').write_text('// Generated from WorldBox occupied city zones.\nexport const CITY_PATHS = '+json.dumps(paths)+';\nexport const STATES = '+json.dumps(states)+';\n')
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}">']
for state,cs in states.items():
    svg.append('<g data-state="'+html.escape(state)+'">')
    for city in cs: svg.append('<path id="'+html.escape(city)+'" d="'+paths[city]['d']+'" fill="none" stroke="currentColor" stroke-width="0.1"><title>'+html.escape(city+' · '+state)+'</title></path>')
    svg.append('</g>')
svg.append('</svg>');(ROOT/f'public/sim/{WORLD_NAME}_Cities.svg').write_text('\n'.join(svg))
print(WORLD_NAME+':',len(paths),'cities;',history['geography_source']['population'],'residents;',len(states),'states;',WIDTH,HEIGHT)