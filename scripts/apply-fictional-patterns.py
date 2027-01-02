"""Restore pre-reference inputs; generate fictional patterns for newer worlds.
Historical election results, original NorCal files and personal saves are never rewritten.
"""
import ast, gzip, hashlib, json, pathlib, subprocess
ROOT = pathlib.Path(__file__).resolve().parents[1]
HISTORICAL = '4274a57'
URBAN = {'Detroit','Ann Arbor','Lansing','Flint','Atlanta','Savannah','Athens','Los Angeles','Long Beach','Santa Monica','Burlington','Montpelier','Newark','Jersey City','Trenton','Portland','Eugene','Corvallis','Salem','Baltimore','Columbia','Bethesda','Annapolis','Jackson','Concord','Portsmouth','Hanover','Nashua','Morgantown','Charleston','Cheyenne','Laramie','Nashville','Memphis','Knoxville','Portland','Augusta'}
FILES = {}
for folder in (ROOT/'public/data').iterdir():
 if not folder.is_dir() or not (folder/'seed.json.gz').exists(): continue
 name = json.loads(gzip.decompress((folder/'seed.json.gz').read_bytes())).get('geography_source',{})
 # Match simulator via country filename instead of importing its random globals.
 for f in (ROOT/'public/sim').glob('*Simulator*.py'):
  if f.name.startswith('NorCal'): continue
  s=f.read_text()
  if f'"{folder.name.replace("-", " ").title().replace(" ", "")}.json"' in s or f'"{folder.name.title().replace("-", "")}.json"' in s: FILES[folder.name]=f
# Explicit original spelling.
for id,file in [('indiana','Indiana_Simulator.py'),('texas','Texas_Simulator_Full.py'),('central-california','CentralCalifornia_Simulator.py'),('north-dakota','NorthDakota_Simulator.py'),('south-carolina','SouthCarolina_Simulator.py'),('west-virginia','WestVirginia_Simulator.py'),('new-jersey','NewJersey_Simulator.py'),('southern-california','SouthernCalifornia_Simulator.py'),('new-hampshire','NewHampshire_Simulator.py')]: FILES[id]=ROOT/'public/sim'/file
output={}
for id,f in FILES.items():
 s=f.read_text(); nodes=ast.parse(s).body
 node=next(n for n in nodes if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='CITY_PVI_REFERENCE' for t in n.targets))
 current=ast.literal_eval(node.value)
 try:
  old=subprocess.check_output(['git','show',f'{HISTORICAL}:public/sim/{f.name}'],stderr=subprocess.DEVNULL,text=True)
  original=next(ast.literal_eval(n.value) for n in ast.parse(old).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='CITY_PVI_REFERENCE' for t in n.targets))
  values={c:original.get(c,v) for c,v in current.items()}; mode='Restored pre-reference game baseline'
 except subprocess.CalledProcessError:
  values={c: (32 if c in URBAN else 56)+(int.from_bytes(hashlib.sha256((id+':'+c).encode()).digest()[:2],'big')%17-8) for c in current}; mode='Fictional urban / small-town place-type pattern'
 if id=='north-dakota' and 'Trenton' in values: values['Trenton']=max(68,values['Trenton'])
 lines=s.splitlines();lines[node.lineno-1:node.end_lineno]=['CITY_PVI_REFERENCE = '+repr(values)]; f.write_text('\n'.join(lines)+'\n')
 output[id]={'values':values,'method':mode}
 folder=ROOT/'public/data'/id
 for asset in ['seed','elections','cities']:
  path=folder/(asset+'.json.gz'); d=json.loads(gzip.decompress(path.read_bytes()))
  if asset=='cities':
   for c,row in d.items(): row['pvi']=100-values.get(c,50);row.pop('voting_reference',None)
  else:
   d['city_pvi']=values;d.pop('city_voting_references',None)
   if 'geography_source' in d: d['geography_source'].update(voting_preference_source=mode,registration_source='Fictional affiliation estimates; no real-world election inputs')
  path.write_bytes(gzip.compress(json.dumps(d,separators=(',',':')).encode(),mtime=0))
(ROOT/'public/sim/fictional_patterns.json').write_text(json.dumps(output,separators=(',',':')))
print('Updated',len(output),'worlds; NorCal excluded')
